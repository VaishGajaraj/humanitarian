# What ForeignAssistance.gov's own data says about the 2025 cuts in the Asia-Pacific

19 December 2026. Numbers come from `../fa_ledger/summary.md`, built from
ForeignAssistance.gov's USG sector file (provenance in `../fa_ledger/provenance.json`).
They are new **obligations** in constant dollars: the baseline is the mean of FY2023 and
FY2024, and FY2026 is a partial year. Money obligated before 2025 can keep being spent,
so a fall in obligations is not the same as programs stopping on the ground.

## Findings

1. **New US obligations to the 25 tracked Asia-Pacific countries fell 49% in FY2025**,
   from a $3.88B baseline to $1.99B. Without the three Compact states (Micronesia, the
   Marshall Islands and Palau), whose assistance runs through the Interior Department and
   rose, the fall is about 62% ($3.23B to $1.22B).
2. **The deepest falls were in South and Southeast Asian partners**: Nepal -88%, Sri
   Lanka -82%, Indonesia -79%, the Philippines -74%, Myanmar -69%, Papua New Guinea -66%.
   Vietnam fell only 12%, because economic-development obligations rose; Mongolia rose 10%.
3. **Health held up best** (-15% across the region; within 10% of baseline or above it in
   the Philippines, Indonesia, Cambodia, Thailand, Myanmar and Bangladesh). Democracy and
   governance (-81%), education (-78%), economic development (-73%) and peace and
   security (-71%) fell furthest. That matches the stated policy of keeping health aid
   through bilateral agreements (claims a-af-health-mou, b-046).
4. **There is little sign of a restart yet in FY2026**: $115M obligated by about August
   2026 against a $3.88B baseline. The biggest FY2026 amounts are Nepal ($48M, almost all
   economic development, consistent with the resumed MCC compact, claim d-042), the
   Philippines ($28M, mostly economic development) and Fiji ($12M, program support). ForeignAssistance.gov's reporting lags, so this
   undercounts; it is a floor, not a total.

## Where the measures disagree

CGD estimated that award cancellations cut 95% of the Philippines program, 98% of
Indonesia's and 100% of Nepal's (claims a-cgd-*). The ledger shows FY2025 obligations
down 74%, 79% and 88%. These are different measures: CGD counts the value of cancelled
awards against a country's awards, while the ledger counts all new obligations by every
US agency, including the bilateral health agreements and the military and Compact
funding that USAID's awards never covered. Neither number is wrong. Use the ledger for
"how much new US money went in", and CGD's for "how much of USAID's program was cancelled".

Lowy estimated US assistance to Southeast Asia fell 76% in 2025 (claim d-013). The
ledger's Southeast Asia countries fell 60% in obligations ($1.95B to $0.77B; computed from
`measured_channels.csv`). Lowy measures disbursed development finance by calendar year,
the ledger fiscal-year obligations, so they are not expected to match exactly.

## How the channels use this

Each tracked country and US category with a baseline of at least $1M is a **measured
channel** in the ontology (`<iso3>:fa:<category>`), with its numbers and a status by a
fixed rule: operating (FY2025 at 75% or more of baseline), reduced (10-75%) or terminated
(under 10%, or net deobligation). `python -m hontology query rebuild PHL` shows them next
to the hand-built channels and the claims.
