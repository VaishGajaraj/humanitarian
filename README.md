# humanitarian

Open-data work on what the open instruments of intelligence can and cannot see: free and commercial satellites, and open flight tracking. It counts where they went dark, finds out who decided, and tests them against harm that others have already confirmed. Read [`MANIFESTO.md`](MANIFESTO.md) for the purpose, the thesis and the standard of evidence.

- [`MANIFESTO.md`](MANIFESTO.md) — why this exists, what it will and won't do, and the evidence it holds itself to.
- [`research/`](research/) — notes and novelty checks before a project starts, including how other groups state their purpose and the ranked next directions.
- [`access_ledger/`](access_ledger/) — who decided what Earth observation could see: 37 dated, sourced restrictions and reprioritisations (entries 1 to 30 with sub-entries), and what the free archives still saw.
- [`adsb_ledger/`](adsb_ledger/) — where open flight tracking cannot hear aircraft well enough to judge GPS jamming, per country per quarter, 2024 to 2026.
- [`sudan_radar/`](sudan_radar/) — can free radar see a burned village in rural Sudan? A validation study against burnings that established monitors have already published.
- [`planted_area/`](planted_area/) — can free radar tell whether rain-fed fields were planted, as an early famine signal? First real test done: the signal tracked the season's weather, not sowing.
- [`gapwatch/`](gapwatch/) — which crisis countries have free satellites stopped looking at? Monthly coverage counts for 36 countries, with flags, a severity ranking and what can still be used.
- [`gapwatch/ledger/`](gapwatch/ledger/) — the coverage ledger: free radar passes per country and quarter since 2019. Sudan, Chad, Libya and South Sudan went dark from 2022 to 2025; so did eastern Colombia.
- [`gapwatch/ledger/world/`](gapwatch/ledger/world/) — the same ledger for the rest of the world: nearly a quarter of the world's land outside Antarctica went dark from 2022 to early 2025, from Angola to Russia to Paraguay.
- [`gapwatch/ledger/blind/`](gapwatch/ledger/blind/) — where neither free radar nor clear optical looked, 2022 to 2024: the deserts stayed seen; up to 56% of Guyana and 42% of Venezuela did not.
- [`geolocate/`](geolocate/) — where in a city could this footage have been shot? A clue search over open Overture Maps data, tested on 527 pieces of footage that Bellingcat and CIR geolocated: even perfect clue-reading left ten or fewer candidate sites for only a fifth to seven in ten of them, and the map is far thinner in Sudan.
- [`climate_extremism/`](climate_extremism/) — after armed groups take hold, do the open satellite rainfall records that climate-conflict studies rely on drift apart? Pre-registered first run over five areas, 1998 to 2025: they did not, though open rain-gauge records in central Mali and along the Euphrates nearly stopped. With UCDP conflict events added, the record chosen changed what a simple study finds, but no rain-fighting link survived checks fixed in advance: the last one, along the Euphrates and Tigris, came from slow cell-by-cell rainfall trends and was retired on Dec 17.
- [`site/`](site/) — one front end for every tool: a static site built from the committed results, with each finding's label, its limits, charts, tables, downloads and file history on one page. How a tool joins: [`site/README.md`](site/README.md); why it looks this way: [`site/DESIGN.md`](site/DESIGN.md).
- [`ontology/`](ontology/) — the findings, sources, datasets, checks and corrections as one typed graph, with checked actions for agents and the rule that no finding goes into a post without a current check by name. Design and open questions: [`ontology/DESIGN.md`](ontology/DESIGN.md).
- [`aid_rebuild/`](aid_rebuild/) — where US aid was cut in 2025, what was lost, who stepped into the gap, and lessons from past returns, doctrine and inspector-general reports, as 175 sourced claims organised by aid channel in the same ontology. `python -m hontology query rebuild PHL`.
- [`common/`](common/) — shared parts every project can import: periods and seasons, grid cells, outlines, open-data downloads, gridded file reading, ledgers, safety checks and statistics.
- [`studio/`](studio/) — turns a merged finding into a draft reel (voiced with an open model, captioned), a thread and a newsletter section, each checked against the finding's own figures. Free tools only; it never posts. The first draft reel is in [`posts/drafts/auto/`](posts/drafts/auto/).
- [`RETRO.md`](RETRO.md) — every headline claim re-checked, and what was wrong.
- [`ROADMAP.md`](ROADMAP.md) and [`EDITORIAL.md`](EDITORIAL.md) — what comes next, and how it becomes posts.

Every project here keeps precise locations of people and villages out of the repository, and labels each claim confirmed, likely or unverified.
