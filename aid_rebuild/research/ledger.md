# What ForeignAssistance.gov's own data says about the 2025 cuts in the Asia-Pacific

19 December 2026, revised in round 3. Numbers come from `../fa_ledger/summary.md`, built
from two ForeignAssistance.gov downloads (provenance in `../fa_ledger/provenance.json`
and `../fa_ledger/complete_provenance.json`): the USG sector summary and the 3.7 GB
activity file, which carries the managing agency and the implementing-partner type. The
two downloads agree to the dollar for every tracked country, category and year (a test
checks this). Amounts are constant dollars; the baseline is the mean of FY2023 and
FY2024; FY2026 is a partial year.

## Correction to round 2

Round 2 counted all new obligations, including the Millennium Challenge Corporation's.
MCC obligates a whole five-year compact in the year it is signed or enters into force:
$644M for Indonesia in FY2024 and $484M for Nepal in FY2023. Against a FY2023-FY2024
baseline that made two continuing compacts look like cuts. MCC is now measured apart, on
disbursements, and both compacts are spending more, not less (Nepal $21M in FY2024 to $75M
in FY2025; Indonesia $14M to $19M). This changes three round-2 statements:

- Indonesia's fall is 44%, not 79%; Nepal's is 76%, not 88%.
- The tracked total fell 40% (54% without the Compact states), not 49% (62%).
- Nepal's $48M of FY2026 obligations was the MCC compact, not a restart of other aid.
  Without MCC, about $71M was newly obligated to all 25 countries in FY2026 to about
  August ($49M of it in the measured channels). The largest items are economic
  development in the Philippines ($21M), Indonesia ($10M) and peace and security in
  Tuvalu ($10M).

## Findings

1. **New US obligations (all agencies but MCC) to 25 Asia-Pacific countries fell 40% in
   FY2025**, from $3.28B to $1.98B. Without the three Compact states (Micronesia, the
   Marshall Islands, Palau), whose Interior Department assistance rose, the fall is 54%
   ($2.63B to $1.22B). Southeast Asia alone fell 52%.
2. **Among countries with a baseline of $50M or more:** deepest falls in Sri Lanka -82%,
   Nepal -76%, the Philippines -74%, Myanmar -69% and Papua New Guinea -66%; smallest in
   Vietnam -12%, Laos -34%, Bangladesh -42%, Cambodia -43% and Indonesia -44%. Several
   small Pacific programs (Vanuatu, Kiribati, Tuvalu) fell 97-100%, and Maldives 94%.
3. **By sector:** health held up best (-15%); governance (-81%), education (-78%),
   peace and security (-71%) and humanitarian (-60%) fell furthest.
4. **By implementing partner (no MCC or Interior):** UN agencies lost least (-18%) and
   foreign companies -20%. US NGOs fell 70%, US government implementers 69%, local
   (non-US) NGOs 56%, international NGOs 44%, and universities 84% (US) and 98% (non-US).
   Small direct grants to host governments ($29M a year before) went net negative. Money
   that survived moved toward the UN, consistent with the $2B OCHA pledge (claim
   a-ocha-2b) and the bilateral health agreements.
5. **MCC kept spending in every tracked country** (Indonesia, Nepal, Mongolia,
   Timor-Leste, Kiribati, Solomon Islands). Of all US channels in the region, MCC compacts
   are the ones the 2025 freeze paused but did not end (see case `case:nepal-mcc-2025`).

## Which programs were still running (round 4)

`../fa_ledger/activities.csv` counts the distinct activities that received any money each
year (names and ids are not kept). Two readings:

- **FY2025 hides the cut.** Activities with a disbursement barely moved in FY2025 (the
  Philippines 291 to 293, Bangladesh 290 to 280), while activities with a new obligation
  fell by about half (the Philippines 222 to 155, Bangladesh 233 to 106). Terminated
  awards keep receiving close-out payments, so disbursement counts lag the decision.
- **FY2026 shows it.** In the six largest cuts (the Philippines, Bangladesh, Nepal,
  Myanmar, Sri Lanka, Indonesia), USAID-managed activities with any disbursement went
  from 1,015 in FY2024 to 907 in FY2025 and 85 in FY2026 to about August. State's held
  up (255, 315, 185), as did MCC's (40, 46, 38) and the Peace Corps' (43, 49, 42).
  FY2026 is partial and reporting lags, so these are floors. State's count fell far less
  over the same partial year, so reporting lag alone does not explain USAID's drop.

For a rebuild this means the State-managed, MCC and Peace Corps activities still running
in each country are the live channels to build on; `summary.md` lists the counts by
country. One caution: from July 2025 State took over about 1,500 USAID programs (claims
a-oig-1504, b-022), and some activities are reported under State after that. Part of
State's steadiness is relabelling, not new programming.

## Live channels per country

`../fa_ledger/live_channels.csv` lists, for each tracked country, every agency, US
category and partner type with at least one activity that received money in FY2026, and
`python -m hontology query rebuild PHL` shows them under `still_funded_fy2026`. Operating
costs ("Program Support") are kept in the file but marked non-programmatic and left out of
the dossier, because they keep offices running rather than deliver aid; they are a large
share of what is still being paid.

What the programmatic list shows (activity counts, FY2026 to about August):
- **The Philippines (47), Nepal (44), Vietnam (40), Indonesia (34) and Bangladesh (33)**
  have the most live programs. In Bangladesh most are State-managed health and
  humanitarian grants (19 of 33); in the Philippines State is the largest share (19 of
  47) with the Peace Corps next (12). In Nepal the Peace Corps (18) and the MCC compact
  (10) lead; in Indonesia the MCC compact (12) and State (10).
- **The Peace Corps is the live channel in the small Pacific states** (Samoa and Tonga
  12 each), and in Mongolia and Sri Lanka alongside Treasury technical assistance.
- **Myanmar's live programs are almost all State humanitarian and health grants through
  NGOs and the UN** (19 of 23), the NGO channel the case history says carries a return.

## The crosswalk

`../fa_ledger/crosswalk.csv` links each US category and sector to the OECD DAC sector and
purpose codes that the same activities carry, weighted by FY2022-FY2025 obligations, for
all countries. It is the dated crosswalk the roadmap asked for. Two things it shows:

- Most categories map cleanly (governance 99% to DAC "government and civil society",
  humanitarian 95% to "emergency response", peace and security 98% to "conflict, peace and
  security").
- "Economic development" does not: 65% of it maps to DAC "government and civil society",
  not to agriculture or infrastructure. Comparisons of US economic aid with other donors'
  should use the DAC codes, not the US category name.

## Where the measures disagree

CGD estimated award cancellations cut 95% of the Philippines program, 98% of Indonesia's
and 100% of Nepal's (claims a-cgd-*). The ledger shows FY2025 new obligations down 74%,
44% and 76%. CGD counts cancelled USAID awards; the ledger counts all new obligations by
every US agency but MCC, including State's security aid and the bilateral health
agreements. Use the ledger for "how much new US money went in", and CGD for "how much of
USAID's program was cancelled".

Lowy estimated US assistance to Southeast Asia fell 76% in 2025 (claim d-013); the ledger
shows 52% in new obligations. Lowy measures disbursed development finance by calendar
year, so the two are not expected to match.

## How the channels use this

Each tracked country and US category with a baseline of at least $1M is a measured
channel (`<iso3>:fa:<category>`), and each MCC country program is one (`<iso3>:mcc`),
with numbers and a status by the fixed rule in `../fa_ledger/measure.py`.
`python -m hontology query rebuild PHL` shows them next to the hand-built channels, the
cases and the claims.
