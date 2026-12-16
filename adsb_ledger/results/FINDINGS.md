# Findings: where open flight tracking cannot judge GPS interference

Sample: the 15th of every month, January 2024 to November 2026 (35 days, 2026 Q4 has
two). Rules were fixed and pushed before counting (commit ea1f4b0). Numbers come from
`ledger.csv`; `tests.md` and `jamming_check.md` are generated from it.

Labels: **confirmed** means computed directly from the archive as described in the
README; **likely** means an interpretation that the numbers support but do not prove.

## K. Crisis countries are almost never measurable (confirmed)

Across the 36 INFORM High and Very High countries, between 7% and 15% of the land that
aircraft were seen or inferred to fly over was measurable in each quarter (area-weighted),
against 84% to 93% in the Copernicus countries (EU 27, Norway, Iceland). The median crisis
country-quarter had 2% of its flown land measurable, and 282 of 323 were below half.
Pre-registered test H1: supported.

In 2026 Q3, the latest full quarter, Sudan, Ethiopia, Afghanistan, Haiti, Nigeria, Niger,
Somalia and South Sudan had none of their flown land measurable. Iraq had 4%, Iran 5%,
Myanmar 11%, Libya 12%, Colombia 15%. Lebanon and the Palestinian territories were fully
measurable, Syria 60%.

What it means (likely): a GPS-interference map built from this open archive can say
nothing about most of the countries where conflict is worst. Blank on such a map means
"not heard", not "no interference".

## L. Europe's thin spot is the Arctic, which EASA names as a jamming area (confirmed)

Pre-registered test H2 (every Copernicus country-quarter at 0.90 or more) failed: 66 of
345 country-quarters fell short. Finland and Sweden were short in all 12 quarters, Norway
and Iceland in 9, the rest rarely. Malta was 0% in 2024 Q1 and fully measurable by late
2025, because adsb.lol's network grew.

## M. Where it can hear, the low-integrity signal points where EASA says (exploratory)

Not pre-registered. Ranking countries by the share of ADS-B positions reporting low GPS
integrity (NIC below 7), in measurable squares only: 13 of the top 15 in 2024, and 8 of
15 in 2025 and in 2026, sit in the regions EASA's bulletin of 3 July 2026 names (south and
eastern Mediterranean, Black Sea, Middle East, Baltic Sea, Arctic). About a quarter of all
ranked countries sit in those regions. Some high scorers outside them (Nepal, Pakistan,
Belarus, Azerbaijan) are not checked against any source; a low NIC can also come from old
or faulty equipment.

## Limits

- This measures adsb.lol, the one network whose full history is open. Other trackers have
  more receivers and keep their archives private; this ledger says nothing about them.
- Flights never heard at all leave no trace, so "flown" and "unheard" are floors. As the
  network grows it hears more flights on both sides of a gap, so flown land grows too;
  compare quarters with care.
- Squares are 1 degree. A small country shares its square's status with its neighbours
  (Liechtenstein inherits from Switzerland and Austria).
