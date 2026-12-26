# Restart brief: Solomon Islands

The US used to pay for aid programs in Solomon Islands. Many were cut in 2025. This page shows what
public records say about restarting them. A program builds it from the data in this repo
(`python -m hontology brief`). It does not give advice. It applies two simple rules, explained below.

Years are US government budget years (2026 means October 2025 to September 2026). The 2026
numbers go to June at the latest, and less for some agencies. Dollar amounts from the US
spending database are adjusted to 2025 dollars. Amounts inside quoted sources are as the source gave them.

## How much US aid there was

New money the US agreed to spend each year: $3.1M on average in 2023-24, $2.8M in 2025 (-11%). This counts every agency except MCC (below). Source: ForeignAssistance.gov, `fa_ledger/obligations.csv`.

| Area of work | Per year, 2023-24 | 2025 | What happened |
|---|---:|---:|---|
| Peace and security | $1.9M | $2.5M | kept going |
| Humanitarian | $1.0M | $0.0M | stopped |
| Everything else (under $1M a year in 2023-24) | $0.2M | $0.3M | not rated |

Kept going means at least 75% of the money was left. Cut back means 10-75%. Stopped means under 10%.

MCC (the Millennium Challenge Corporation) signs large deals that run for years, so it is counted by money actually spent: $3.1M in 2024, $2.8M in 2025 (kept going).

## What the US still pays for in 2026

Each row is one type of program. A program that does several kinds of work is counted in each of its
rows, so the rows can't be added up.

| Agency | Area of work | Carried out by | Programs in 2026 | Same type in 2024 |
|---|---|---|---:|---:|
| Millennium Challenge Corporation | Economic Development | the US government itself | 2 | 2 |
| State Department | Peace and Security | charities (NGOs) | 1 | 1 |

Full table: `fa_ledger/live_channels.csv` (from ForeignAssistance.gov).

## Where a restart could begin

Two rules pick programs from the list above.

Rule 1: health or emergency-relief programs run by charities, the UN or religious groups. Past restarts began this way (lessons `narrow-first-channel`, `ngo-channels-are-the-bridge`).
- None found here.

Rule 2: programs of MCC and the Peace Corps (US volunteers). Across the Asia-Pacific these two paid out more in 2025 than in 2024. The State Department's number of programs held up too, but partly because it took over USAID programs under new labels, so State counts only under Rule 1 (`research/ledger.md`, case `nepal-mcc-2025`).
- Millennium Challenge Corporation: Economic Development (2 programs)

## Timeline

- 2000 (month not known): Peace Corps volunteers, Solomon Islands (education): removed (Peace Corps). Suspended because of political unrest. [f-009]
- 2019-02: Peace Corps volunteers, Solomon Islands (education): agreement (Solomon Islands). Formal invitation; a Peace Corps assessment found strong government support. [f-008]
- 2019-10-18: Peace Corps volunteers, Solomon Islands (education): agreement (Peace Corps). Return announced, first volunteers planned for mid-2021. [f-006]
- 2023-12: Peace Corps volunteers, Solomon Islands (education): not sent (Solomon Islands and United States). No volunteers yet; only $500 set aside for FY2024. A former US official blamed Chinese influence; not confirmed. [f-007]
- 2026-07: Peace Corps volunteers, Solomon Islands (education): agreement (United States and Solomon Islands). Letter of intent signed; no arrival date yet. [f-009]

## Other countries' aid

Here:
- Australia, paid out: Solomon Islands received US$5.9B ODF spent (US$6.9B committed) per the Pacific Aid Map headline (period not stated); Australia provided 58% of 2008-2024 ODF; China has been the second-largest aid partner since 2021; no China or US totals are given. [d-008, strong]

Across the region:
- Australia, paid out: Australia disbursed US$1.5 billion to the Pacific in 2024, 37% of all regional ODF; total Pacific ODF was US$4.1B in 2024 and is estimated at US$3.8B in 2025. [d-004, strong]
- China, signed up to: Chinese grant commitments in the Pacific hit a record in 2024 (about twice the pre-pandemic average), while new Chinese loan commitments fell from ~US$360M/yr in the 2010s to ~US$90M/yr since 2020. [d-002, strong]
- China, paid out: Chinese aid spending in the Pacific totalled US$255 million in 2024, above the post-pandemic average of $225M but below the 2010s average of $330M. [d-001, strong]
- China, paid out: Lowy's 2026 Pacific report does not find China filling 2025 US gaps; it assumes Chinese aid stays stable near term and calls new Chinese lending subdued. [d-005, strong]
- China, paid out: China's Pacific aid spending was US$256M in 2022; grants were nearly two-thirds of China's Pacific aid; 2020 was the first year on record with no new Chinese loan deals in the Pacific. [d-009, strong]

## Lessons from past cases

Strong means at least two sources and one claim checked twice. Weaker means less than that.

- **appropriations-not-the-limit** (strong, 4 sources): After 2025 Congress kept foreign-aid money near prior levels under new accounts, but obligations and disbursements collapsed; delivery capacity, not legal authority, is the binding limit.
- **certification-after-election** (strong, 4 sources): After the coups in Thailand (2006, 2014) and Fiji (2006), military aid came back when the State Department certified an elected government, five weeks to four months after the vote. In Thailand in 2008 the first restored amounts were below the pre-cut level. Know the certification route before a restart is needed.
- **gains-need-presence** (strong, 3 sources): Stabilization gains rarely outlasted the physical presence of US personnel; build with local authorities that will stay.
- **narrow-first-channel** (strong, 5 sources): The long absences studied (Burma, Vietnam, Ecuador) each ended with one narrow, politically safe program first (health, prosthetics or migrant relief), tied to a diplomatic step, before a full mission came back.
- **political-foundation-first** (strong, 2 sources): Put a political strategy and local governance in place before high-cost sector programs; aid conditioned on results, shared with other donors.
- **restorations-reverse** (strong, 4 sources): Restored aid is often cut again (Cambodia 2018, Burma 2021, Pakistan 2018). A rebuild plan needs a fallback channel that survives the next break.
- **rivals-pledge-fast-deliver-less** (strong, 13 sources; disputed by a-aus-119m, d-002, d-007): We found no sign that China filled the 2025 US gap in the Asia-Pacific. It pledged fast and visibly after disasters and gave a few small grants (Cambodian demining, Rohingya cooking gas). How much of its 2025 pledges it has paid is not known. Lowy, CGD and the experts Devex asked all say it has not replaced the US work.
- **surge-corps-never-funded** (strong, 7 sources): Staff, not money, binds a rebuild. The standing civilian surge forces set up after 2004 were never fully staffed or funded, and rotations erased memory.
- **us-edge-is-grants** (strong, 5 sources; disputed by d-017): Where China is the larger financier, its money is mostly non-concessional loans and much of it was never spent; the US was the region's largest grant donor. A rebuild competes best on grants in health, governance and civil society, not on infrastructure lending.
- **waivers-saved-ally-work** (strong, 4 sources): Ally-relevant war-legacy work (demining, dioxin, Rohingya food) survived through waivers and quick restarts; these are the cheapest footholds for a wider return.
- **where-aid-sits-is-contested** (strong, 6 sources): Whether rebuilt aid should sit inside State or in its own agency is contested. Analysts who weigh the merger route warn it lasts only with a statute and protected specialist staff; the 1999 USIA merger is the cautionary case.

## Similar past cases

- Here: Solomon Islands: Peace Corps left in 2000; a 2019 promise to return stalled; letter of intent in 2026. First step back: Volunteer teachers, invited by the government in 2019; not yet arrived.
- In the region: Fiji: aid frozen after the 2006 coup, certified back in 2014. First step back: Certification after elections; arms-sales ban lifted seven months later.
- In the region: Fiji, Samoa and Tonga: all Peace Corps volunteers left in 2020 and came back in 2022-23. First step back: Volunteers back at each government's invitation, after the US promised their return at the Pacific Islands Forum in July 2022.
- Elsewhere: Bolivia: USAID expelled in 2013; diplomatic ties back in 2026. First step back: Ambassadors and drug-enforcement coordination (February 2026).
- Elsewhere: Burma: aid halted in 1988, mission re-established in 2012. First step back: Limited health programs through NGOs, run from the Bangkok regional mission from 2003.
- Elsewhere: Cambodia: aid suspended after the 1997 coup, government aid barred 1998-2007, curtailed again in 2018. First step back: Humanitarian aid within about a month; health, HIV and education through NGOs throughout the bar.

## Not settled

9 claims about this place or its region rest on one source or are disputed. The first few:
- Australia's March 2025 budget shifted A$119M toward the Pacific and Southeast Asia, explicitly to fill US gaps, including A$5M to sustain HIV programs in PNG, Fiji and the Philippines; the money was reallocated from multilateral funds, not new. [a-aus-119m, one source, not yet confirmed]
- CGD estimated 100% cuts to small USAID programs in Palau ($2M), Vanuatu ($2M), Solomon Islands ($1M) and Fiji ($1M). [a-cgd-pacific, disputed by a-lowy-pacific]
- Lowy reports China had 'so far' not rushed to fill the Pacific gap; China, New Zealand and Japan each contribute roughly $250M a year (no trend given). [a-lowy-nofill, one source, not yet confirmed]
- Lowy notes about 80% of US aid to the Pacific flows to FSM, Palau and Marshall Islands under Compacts managed by Interior, largely insulated from USAID cuts; excluding them the US was ninth donor (~1.4%, ~$42M/yr). [a-lowy-pacific, disputed by a-cgd-pacific]
- US aid to the Pacific excluding COFA states is about US$42 million a year (1.4% of regional assistance); the authors say China has not filled the gap so far, though Chinese aid is expanding into humanitarian relief and education. [d-006, one source, not yet confirmed]

## Sources

- a-aus-119m: Australia redirects foreign aid to Pacific and Southeast Asia after US cuts (SBS News). https://www.sbs.com.au/news/article/budget-redirects-foreign-aid-to-pacific-islands-and-southeast-asia-after-trump-aid-cuts/nneoqzs8t
- a-cgd-pacific: USAID Cuts: New Estimates at the Country Level (Center for Global Development (Sandefur, Kenny)). https://www.cgdev.org/blog/usaid-cuts-new-estimates-country-level
- a-lowy-nofill: The Pacific will endure US aid cuts but China wins narrative advantage (Lowy Institute (Dayant, Duke)). https://www.lowyinstitute.org/publications/pacific-will-endure-us-aid-cuts-china-wins-narrative-advantage
- a-lowy-pacific: The Pacific will endure US aid cuts but China wins narrative advantage (Lowy Institute (Dayant, Duke)). https://www.lowyinstitute.org/publications/pacific-will-endure-us-aid-cuts-china-wins-narrative-advantage
- d-001: China now favours frequent small grants as big project lending subsides (2026 Pacific Aid Map Report) (Lowy Institute). https://www.lowyinstitute.org/publications/2026-pacific-aid-map-report/china-now-favours-frequent-small-grants-as-big-project-lending-subsides
- d-002: 2026 Pacific Aid Map: Australia expands Pacific aid lead as China shifts strategy (Lowy Institute). https://www.lowyinstitute.org/newsroom/2026-pacific-aid-map-australia-expands-pacific-aid-lead-as-china-shifts-strategy
- d-004: 2026 Pacific Aid Map: Australia expands Pacific aid lead as China shifts strategy (Lowy Institute). https://www.lowyinstitute.org/newsroom/2026-pacific-aid-map-australia-expands-pacific-aid-lead-as-china-shifts-strategy
- d-005: Lowy Institute Pacific Aid Map Key Findings Report 2026 (Lowy Institute). https://pacificaidmap.lowyinstitute.org/downloads/Lowy-Institute-Pacific-Aid-Map-Key-Findings-Report-2026.pdf
- d-006: The Pacific will endure US aid cuts but China wins narrative advantage (Lowy Institute (Dayant, Duke)). https://www.lowyinstitute.org/publications/pacific-will-endure-us-aid-cuts-china-wins-narrative-advantage
- d-007: China now favours frequent small grants as big project lending subsides (2026 Pacific Aid Map Report) (Lowy Institute). https://www.lowyinstitute.org/publications/2026-pacific-aid-map-report/china-now-favours-frequent-small-grants-as-big-project-lending-subsides
- d-008: Pacific Aid Map: Solomon Islands (Lowy Institute). https://pacificaidmap.lowyinstitute.org/country/solomon-islands/
- d-009: China's Pacific aid: rebounding and recalibrated (Lowy Institute, The Interpreter). https://lowyinstitute.org/the-interpreter/china-s-pacific-aid-rebounding-recalibrated
- d-017: Lowy Institute Southeast Asia Aid Map 2025 Key Findings Report (Lowy Institute). https://seamap.lowyinstitute.org/assets/downloads/Lowy%20Institute%20Southeast%20Asia%20Aid%20Map%20-%202025%20Key%20Findings%20Report.pdf
- f-006: Peace Corps re-establishes program in Solomon Islands (Peace Corps). https://www.peacecorps.gov/about-the-agency/media-center/news/peace-corps-re-establishes-program-in-solomon-islands/
- f-007: In the Solomon Islands, a US agency's struggles hint at China's influence (Al Jazeera). https://www.aljazeera.com/economy/2023/12/5/in-the-solomon-islands-a-us-agencys-struggles-hint-at-chinas-influence
- f-008: 'We need you': Solomon Islands' support for US agency's return revealed (Al Jazeera). https://www.aljazeera.com/economy/2024/4/24/we-need-you-solomon-islands-support-for-us-agencys-return-revealed
- f-009: Pacific News Minute: U.S. to return Peace Corps to Solomon Islands after 26 years (Hawai'i Public Radio). https://www.hawaiipublicradio.org/text/pacific-news-minute/2026-08-05/pacific-news-minute-u-s-to-return-peace-corps-to-solomon-islands-after-26-years

