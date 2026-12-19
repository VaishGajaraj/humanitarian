# Restart brief: Samoa

The US used to pay for aid programs in Samoa. Many were cut in 2025. This page shows what
public records say about restarting them. A program builds it from the data in this repo
(`python -m hontology brief`). It does not give advice. It applies two simple rules, explained below.

Years are US government budget years (2026 means October 2025 to September 2026). The 2026
numbers only go to about August. Dollar amounts from the US spending database are adjusted
to 2025 dollars. Amounts inside quoted sources are as the source gave them.

## How much US aid there was

New money the US agreed to spend each year: $1.2M on average in 2023-24, $1.2M in 2025 (+5%). This counts every agency except MCC (below). Source: ForeignAssistance.gov, `fa_ledger/measured_channels.csv`.

| Area of work | Per year, 2023-24 | 2025 | What happened |
|---|---:|---:|---|
| Education and social services | $1.2M | $1.2M | kept going |

Kept going means at least 75% of the money was left. Cut back means 10-75%. Stopped means under 10%.

## What the US still pays for in 2026

Each row is one type of program. The counts are separate funded programs in the government's data.

| Agency | Area of work | Carried out by | Programs in 2026 | Same type in 2024 |
|---|---|---|---:|---:|
| Peace Corps | Education and social services | the local government | 6 | 6 |
| Peace Corps | Environment | the local government | 6 | 6 |
| USAID | Emergency relief | religious groups | 1 | 0 |

Full table: `fa_ledger/live_channels.csv` (from ForeignAssistance.gov).

## Where a restart could begin

Two rules pick programs from the list above.

Rule 1: health or emergency-relief programs run by charities, the UN or religious groups. Past restarts began this way (lessons `narrow-first-channel`, `ngo-channels-are-the-bridge`).
- USAID: Emergency relief, through religious groups (1 program)

Rule 2: programs of MCC and the Peace Corps (US volunteers). These two kept nearly all their programs through the cuts. The State Department's count held too, but partly because it took over USAID programs under new labels, so State counts only under Rule 1 (`research/ledger.md`, case `nepal-mcc-2025`).
- Peace Corps: Education and social services (6 programs)
- Peace Corps: Environment (6 programs)

## Other countries' aid

Across the region:
- Australia, paid out: Australia disbursed US$1.5 billion to the Pacific in 2024, 37% of all regional ODF; total Pacific ODF was US$4.1B in 2024 and is estimated at US$3.8B in 2025. [d-004, strong]
- China, signed up to: Chinese grant commitments in the Pacific hit a record in 2024 (about twice the pre-pandemic average), while new Chinese loan commitments fell from ~US$360M/yr in the 2010s to ~US$90M/yr since 2020. [d-002, strong]
- China, paid out: Chinese aid spending in the Pacific totalled US$255 million in 2024, above the post-pandemic average of $225M but below the 2010s average of $330M. [d-001, strong]
- China, paid out: Lowy's 2026 Pacific report does not find China filling 2025 US gaps; it assumes Chinese aid stays stable near term and calls new Chinese lending subdued. [d-005, strong]
- China, paid out: China's Pacific aid spending was US$256M in 2022; grants were nearly two-thirds of China's Pacific aid; 2020 was the first year on record with no new Chinese loan deals in the Pacific. [d-009, strong]

## Lessons from past cases

Strong means at least two sources and one claim checked twice. Weaker means less than that.

No lesson is linked to this place yet; all lessons are listed by `python -m hontology query lessons`.

## Similar past cases

- Elsewhere: Fiji: aid frozen after the 2006 coup, certified back in 2014. First step back: Certification after elections; arms-sales ban lifted seven months later.
- Elsewhere: Bolivia: USAID expelled in 2013; diplomatic ties back in 2026. First step back: Ambassadors and drug-enforcement coordination (February 2026).
- Elsewhere: Burma: aid halted in 1988, mission re-established in 2012. First step back: Limited health programs through NGOs, run from the Bangkok regional mission from 2003.
- Elsewhere: Cambodia: aid suspended after the 1997 coup, government aid barred 1998-2007, curtailed again in 2018. First step back: Humanitarian aid within about a month; health, HIV and education through NGOs throughout the bar.
- Elsewhere: Cambodia: demining frozen, waived and refunded in 2025; China pledged in the gap. First step back: Waiver for scheduled demining money, then a small new grant.

## Not settled

5 claims about this place or its region rest on one source or are disputed. The first few:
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
- d-009: China's Pacific aid: rebounding and recalibrated (Lowy Institute, The Interpreter). https://lowyinstitute.org/the-interpreter/china-s-pacific-aid-rebounding-recalibrated

