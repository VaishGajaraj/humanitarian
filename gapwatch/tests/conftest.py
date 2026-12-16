import json

import pytest

# Two made-up "countries" in the open South Atlantic, far from anyone. Each is a
# 1 x 1 degree square. They exist only to exercise the code.
ATLANTIC = {
    "type": "FeatureCollection",
    "features": [
        {"type": "Feature", "properties": {"ISO_A3": "AAA", "ADM0_A3": "AAA"},
         "geometry": {"type": "Polygon", "coordinates": [[[-20, -40], [-19, -40], [-19, -39], [-20, -39], [-20, -40]]]}},
        {"type": "Feature", "properties": {"ISO_A3": "-99", "ADM0_A3": "BBB"},
         "geometry": {"type": "Polygon", "coordinates": [[[-10, -40], [-9, -40], [-9, -39], [-10, -39], [-10, -40]]]}},
    ],
}


def square(west, south, east, north):
    return {"type": "Polygon", "coordinates": [[[west, south], [east, south], [east, north], [west, north], [west, south]]]}


class FakeCatalogue:
    """Answers STAC searches from a table: (collection, year) -> list of (day, bounds).
    Pages the answer two features at a time so paging is exercised."""

    def __init__(self, table):
        self.table = table
        self.calls = []

    def __call__(self, url, body):
        query = json.loads(body)
        self.calls.append(query)
        collection = query["collections"][0]
        year = int(query["datetime"][:4])
        west, south, east, north = query["bbox"]
        rows = [r for r in self.table.get((collection, year), [])
                if not (r[1][2] < west or r[1][0] > east or r[1][3] < south or r[1][1] > north)]
        offset = query.get("token", 0)
        page = rows[offset:offset + 2]
        features = [{"type": "Feature", "geometry": square(*bounds),
                     "properties": {"datetime": f"{day}T10:00:00Z", "platform": "fake-1",
                                    "sat:relative_orbit": i}}
                    for i, (day, bounds) in enumerate(page, offset)]
        links = [{"rel": "next", "body": {"token": offset + 2}}] if offset + 2 < len(rows) else []
        return json.dumps({"features": features, "links": links}).encode()


@pytest.fixture
def outlines():
    return lambda url: json.dumps(ATLANTIC).encode()
