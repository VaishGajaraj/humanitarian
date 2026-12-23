# Nightjar

This repository uses open public data to check what free satellites, open flight tracking and open maps can and cannot see in wars and crises. People often treat an empty satellite archive or a blank map as proof that nothing happened. Often it only means nobody was looking. So the work here counts where these open sources went dark, finds out who decided, and tests the sources against harm that others have already confirmed. Read [`MANIFESTO.md`](MANIFESTO.md) for the purpose, the main argument and the standard of evidence.

What is in each folder:

- [`MANIFESTO.md`](MANIFESTO.md): why this exists, what it will and won't do, and the evidence rules it follows.
- [`research/`](research/): notes written before a project starts, including checks on whether anyone has already done it, including how other groups state their purpose and the ranked next directions.
- [`access_ledger/`](access_ledger/): who decided what Earth-watching satellites could show. 37 dated, sourced limits and changes in priority (entries 1 to 30 with sub-entries), and what the free archives still saw.
- [`adsb_ledger/`](adsb_ledger/): where open flight tracking cannot hear aircraft well enough to judge GPS jamming, per country per quarter, 2024 to 2026.
- [`sudan_radar/`](sudan_radar/): can free radar see a burned village in rural Sudan? A test against burnings that established monitors have already published.
- [`planted_area/`](planted_area/): can free radar tell whether rain-fed fields were planted, as an early famine warning? First real test done: the signal followed the season's weather, not the sowing.
- [`gapwatch/`](gapwatch/): which crisis countries have free satellites stopped looking at? Monthly coverage counts for 36 countries, with flags, a severity ranking and what can still be used.
- [`gapwatch/ledger/`](gapwatch/ledger/): the coverage record, called a ledger: free radar passes per country and quarter since 2019. Sudan, Chad, Libya and South Sudan went dark from 2022 to 2025; so did eastern Colombia.
- [`gapwatch/ledger/world/`](gapwatch/ledger/world/): the same ledger for the rest of the world. Nearly a quarter of the world's land outside Antarctica went dark from 2022 to early 2025, from Angola to Russia to Paraguay.
- [`gapwatch/ledger/blind/`](gapwatch/ledger/blind/): where neither free radar nor clear (cloud-free) optical images looked, 2022 to 2024. The deserts stayed seen; up to 56% of Guyana and 42% of Venezuela did not.
- [`geolocate/`](geolocate/): where in a city could this footage have been shot? A clue search over open Overture Maps data, tested on 527 pieces of footage that Bellingcat and the Centre for Information Resilience (CIR) had already placed. Even perfect clue-reading left ten or fewer possible sites for only a fifth to seven in ten of them, and the map is far thinner in Sudan.
- [`climate_extremism/`](climate_extremism/): after armed groups take hold of an area, do the open satellite rainfall records that climate-conflict studies rely on start to disagree? First run, with the tests written down in advance, over five areas, 1998 to 2025: they did not, though open rain-gauge records in central Mali and along the Euphrates nearly stopped. With conflict events from the Uppsala Conflict Data Program (UCDP) added, the choice of rainfall record changed what a simple study finds, but no link between rain and fighting survived checks fixed in advance. The last one, along the Euphrates and Tigris, came from slow cell-by-cell rainfall trends and was retired on Dec 17.
- [`site/`](site/): one website for every tool. A static site built from the saved results, with each finding's label, its limits, charts, tables, downloads and file history on one page. How a tool joins: [`site/README.md`](site/README.md); why it looks this way: [`site/DESIGN.md`](site/DESIGN.md).
- [`ontology/`](ontology/): the findings, sources, datasets, checks and corrections stored as one connected database (a typed graph), with checked actions that software agents can run, and the rule that no finding goes into a post without a current check by name. Design and open questions: [`ontology/DESIGN.md`](ontology/DESIGN.md).
- [`aid_rebuild/`](aid_rebuild/): where US aid was cut in 2025, what was lost, who stepped into the gap, and lessons from past restarts, official doctrine and inspector-general reports. 278 sourced claims sorted by the route the aid took, in the same ontology, and a one-page brief for each of 14 Asia-Pacific countries (`aid_rebuild/briefs/`). `python -m hontology brief PHL`.
- [`common/`](common/): shared code every project can use: time periods and seasons, grid cells, country outlines, open-data downloads, reading gridded files, ledgers, safety checks and statistics.
- [`studio/`](studio/): turns a merged finding into a draft short video (voiced with an open model, with captions), a thread and a newsletter section, each checked against the finding's own figures. Free tools only; it never posts. The first draft video is in [`posts/drafts/auto/`](posts/drafts/auto/).
- [`RETRO.md`](RETRO.md): every headline claim checked again, and what was wrong.
- [`ROADMAP.md`](ROADMAP.md) and [`EDITORIAL.md`](EDITORIAL.md): what comes next, and how it becomes posts.

Every project here keeps precise locations of people and villages out of the repository, and labels each claim confirmed, likely or unverified.
