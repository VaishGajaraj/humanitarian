"""MADE-UP DATA FOR TESTING THE CODE ONLY. Never a source for any result, ledger or post.

A full run on simulated radar files, through the same path a real run takes.

fake_plumbing_check.py feeds arrays straight into the scoring code. This script goes
further: it writes simulated scenes to disk as GeoTIFF (Sentinel-1-like backscatter)
and HDF5 (NISAR-GSLC-like complex images), writes a private footprint file and a
manifest, and then calls score_run.py exactly as a real run would. So it exercises
the loaders, the grids, the masks, the coherence estimator and the public summary
together.

What is simulated, and why:

* A settlement is a patch of brighter pixels on darker bare ground. How much
  brighter varies by site: brick and tin roofs give strong double-bounce returns,
  thatched huts (tukuls) with grass fences give little more than the ground does.
  Building density varies too.
* Burning flattens part of it: between 10% and 100% of the footprint drops to ground
  level, since villages are rarely destroyed end to end.
* Some control villages change for ordinary reasons (new building, clearing a field
  inside the village), so a control can score high without any attack.
* Rain is the confound this study cares about. In rainy-season events, wet soil
  raises ground backscatter after the event for burned and control sites alike, and
  growing vegetation lowers coherence across the whole scene. So controls also show
  change, and the rainy season should score worse than the dry season.

Each signal is scored twice: with the pre-registered footprint score, and with the
exploratory ring correction (amendment 1), which subtracts the change in the land
around the village.

What was simulated at each site (share changed, building brightness, season) goes
to a private truth.json in the workdir, so misses can be traced to their cause.

Footprints are made-up squares in open ocean. The numbers this prints say nothing
about Sudan; they show the path works and roughly how the confound bites.

    python sudan_radar/tests/fixtures/fake_village_run.py --workdir sudan_radar/local/sim
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from sudan_radar.loaders import Grid, footprint_mask, grid_for  # noqa: E402

HERE = Path(__file__).resolve().parent
HEADER = "event_id,kind,source_org,source_url,state,locality,window_start,window_end,label\n"
DRY_WINDOW = ("2026-01-05", "2026-01-20")
RAINY_WINDOW = ("2026-07-05", "2026-07-20")
GSLC_PIXEL = 5.0
GSLC_MARGIN = 200.0
THRESHOLDS = {"backscatter": 3.0, "coherence": 0.30}  # as in docs/preregistration.md
GROUND = 0.05  # linear backscatter of bare ground
BUILT_RANGE = (0.07, 0.20)  # thatch and grass to brick and tin
DENSITY_RANGE = (0.3, 0.8)  # share of footprint pixels with buildings
BURNED_SHARE_RANGE = (0.1, 1.0)
CONTROL_CHANGE_RATE = 0.15  # share of controls with ordinary change inside the village
CONTROL_CHANGE_SHARE = (0.1, 0.3)


def square(lon: float, lat: float, half: float = 0.001) -> dict:
    ring = [[lon - half, lat - half], [lon + half, lat - half], [lon + half, lat + half], [lon - half, lat + half]]
    return {"type": "Polygon", "coordinates": [ring + [ring[0]]]}


def simulate_site(
    index: int, burned: bool, rainy: bool, rng: np.random.Generator, scenes: Path
) -> tuple[dict, dict, dict, dict]:
    """Write one site's scenes; return its footprint, its two manifest entries and its truth."""

    geometry = square(-33.0 + 0.01 * index, -1.0)
    grid = grid_for(geometry)
    footprint = footprint_mask(geometry, grid)
    if burned:
        share = rng.uniform(*BURNED_SHARE_RANGE)
    elif rng.random() < CONTROL_CHANGE_RATE:
        share = rng.uniform(*CONTROL_CHANGE_SHARE)
    else:
        share = 0.0
    damaged = footprint & (rng.random(grid.shape) < share)
    name = f"site{index:03d}"

    # Backscatter: 4 scenes before, 3 after, on the 10 m grid.
    built = footprint & (rng.random(grid.shape) < rng.uniform(*DENSITY_RANGE))
    brightness = rng.uniform(*BUILT_RANGE)
    backscatter = {"pre": [], "post": []}
    for phase, count in (("pre", 4), ("post", 3)):
        for scene in range(count):
            mean = np.where(built, brightness, GROUND)
            if phase == "post":
                mean = np.where(damaged, GROUND, mean)
                if rainy:
                    mean = np.where(built & ~damaged, mean, mean * 1.6)  # wet soil, about +2 dB
            data = rng.gamma(6.0, mean / 6.0)
            path = scenes / f"{name}_s1_{phase}{scene}.tif"
            _write_geotiff(path, grid, data)
            backscatter[phase].append(str(path))

    # Coherence: 5 GSLC-like granules at 5 m; pairs 0-1 and 1-2 before, 2-3 and 3-4 after.
    shape = (
        int(round((grid.shape[0] * grid.pixel_size + 2 * GSLC_MARGIN) / GSLC_PIXEL)),
        int(round((grid.shape[1] * grid.pixel_size + 2 * GSLC_MARGIN) / GSLC_PIXEL)),
    )
    damaged_fine = _upsample(damaged, shape, grid)
    ground = _speckle(rng, shape)
    granules = []
    rainy_noise = rng.uniform(0.5, 0.85)
    for step in range(5):
        after = step >= 3
        noise_share = rainy_noise if (after and rainy) else 0.3  # vegetation decorrelates the scene
        data = np.sqrt(1 - noise_share**2) * ground + noise_share * _speckle(rng, shape)
        if after:
            data = np.where(damaged_fine, _speckle(rng, shape), data)
        path = scenes / f"{name}_gslc{step}.h5"
        _write_gslc(path, grid, data)
        granules.append(str(path))
    g = granules
    coherence = {"pre": [[g[0], g[1]], [g[1], g[2]]], "post": [[g[2], g[3]], [g[3], g[4]]]}
    truth = {"changed_share": round(float(share), 3), "built_brightness": round(float(brightness), 3), "rainy": rainy}
    return geometry, backscatter, coherence, truth


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--workdir", type=Path, required=True, help="a folder under local/")
    parser.add_argument("--sites-per-class", type=int, default=20)
    parser.add_argument("--seed", type=int, default=2026)
    args = parser.parse_args(argv)

    workdir = args.workdir.resolve()
    if "local" not in workdir.parts:
        parser.error("--workdir must be under a local/ folder")
    scenes = workdir / "scenes"
    scenes.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(args.seed)
    rows, features, truths = [], [], {}
    manifests: dict[str, dict] = {"backscatter": {}, "coherence": {}}
    for index in range(2 * args.sites_per_class):
        burned = index % 2 == 0
        rainy = index % 4 in (2, 3)
        event_id = f"sim-{index:03d}"
        start, end = RAINY_WINDOW if rainy else DRY_WINDOW
        rows.append(
            f"{event_id},{'burned' if burned else 'control'},Simulation,https://example.org/simulation,"
            f"Simulated,Simulated,{start},{end},unverified\n"
        )
        geometry, backscatter, coherence, truths[event_id] = simulate_site(index, burned, rainy, rng, scenes)
        features.append({"properties": {"event_id": event_id}, "geometry": geometry})
        manifests["backscatter"][event_id] = backscatter
        manifests["coherence"][event_id] = coherence

    events = workdir / "events.csv"
    events.write_text(HEADER + "".join(rows), encoding="utf-8")
    aois = workdir / "aois.geojson"
    aois.write_text(json.dumps({"type": "FeatureCollection", "features": features}), encoding="utf-8")

    (workdir / "truth.json").write_text(json.dumps(truths, indent=2), encoding="utf-8")

    score_run = _load_score_run()
    summaries = {}
    for signal, reader, sensor in (
        ("backscatter", "geotiff", "simulated C-band"),
        ("coherence", "nisar_gslc_pair", "simulated L-band"),
    ):
        manifest = workdir / f"manifest_{signal}.json"
        manifest.write_text(json.dumps(manifests[signal]), encoding="utf-8")
        for background in ("none", "ring"):
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                score_run.main([
                    "--events", str(events), "--aois", str(aois), "--manifest", str(manifest),
                    "--signal", signal, "--reader", reader, "--sensor", sensor,
                    "--threshold", str(THRESHOLDS[signal]), "--background", background,
                    "--out", str(workdir / "results" / f"scores_{signal}_{background}.json"),
                ])
            summaries[f"{signal}, background {background}"] = json.loads(printed.getvalue())

    print(json.dumps(summaries, indent=2))
    return 0


def _load_score_run():
    spec = importlib.util.spec_from_file_location("score_run", HERE.parents[1] / "scripts" / "score_run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _speckle(rng: np.random.Generator, shape: tuple[int, int]) -> np.ndarray:
    return (rng.normal(size=shape) + 1j * rng.normal(size=shape)) / np.sqrt(2)


def _upsample(mask: np.ndarray, shape: tuple[int, int], grid: Grid) -> np.ndarray:
    """Place a 10 m mask onto the finer GSLC grid, which extends GSLC_MARGIN past it."""

    factor = int(round(grid.pixel_size / GSLC_PIXEL))
    offset = int(round(GSLC_MARGIN / GSLC_PIXEL))
    fine = np.zeros(shape, dtype=bool)
    block = np.kron(mask, np.ones((factor, factor), dtype=bool))
    fine[offset : offset + block.shape[0], offset : offset + block.shape[1]] = block
    return fine


def _write_geotiff(path: Path, grid: Grid, data: np.ndarray) -> None:
    import rasterio
    from affine import Affine

    with rasterio.open(
        path, "w", driver="GTiff", height=grid.shape[0], width=grid.shape[1], count=1, dtype="float32",
        crs=grid.crs, transform=Affine(*grid.transform), nodata=float("nan"),
    ) as dst:
        dst.write(data.astype("float32"), 1)


def _write_gslc(path: Path, grid: Grid, data: np.ndarray) -> None:
    import h5py

    _, _, left, _, _, top = grid.transform
    x = left - GSLC_MARGIN + GSLC_PIXEL / 2 + GSLC_PIXEL * np.arange(data.shape[1])
    y = top + GSLC_MARGIN - GSLC_PIXEL / 2 - GSLC_PIXEL * np.arange(data.shape[0])
    with h5py.File(path, "w") as handle:
        freq = handle.create_group("science/LSAR/GSLC/grids/frequencyA")
        freq["HH"] = data.astype("complex64")
        freq["xCoordinates"] = x
        freq["yCoordinates"] = y
        freq["projection"] = np.int32(0)
        freq["projection"].attrs["epsg_code"] = int(grid.crs.split(":")[1])


if __name__ == "__main__":
    raise SystemExit(main())
