# Findings: where open flight tracking cannot judge GPS interference

Sample: the 15th of every month, January 2024 to November 2026 (35 days, 2026 Q4 has
two). Rules were fixed and pushed before counting (commit ea1f4b0, kept on the
`adsb-ledger` branch). Numbers come from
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
Somalia and South Sudan had none of their flown land measurable, and neither did Ecuador,
Guatemala, the Central African Republic, Mali, Eritrea, Djibouti, Mozambique, Malawi or
Chad. Iraq had 4%, Iran 5%, Myanmar 11%, Libya 12%, Colombia 15%, Syria 60%. Lebanon and
the Palestinian territories show as fully measurable, but only because they share their
1 degree squares with Israel and Cyprus. At this grid the ledger cannot speak for them
separately. (Haiti shares squares with the Dominican Republic too, and still had none.)

What it means (likely): a GPS-interference map built from this open archive can say
nothing about most of the countries where conflict is worst. Blank on such a map means
"not judged": no receiver, or interference strong enough to remove positions. It does not
mean "no interference".

## L. Europe's thin spot is the Arctic, which EASA names as a jamming area (confirmed)

Pre-registered test H2 (every Copernicus country-quarter at 0.90 or more) failed: 66 of
345 country-quarters fell short. Finland and Sweden were short in all 12 quarters, Norway
and Iceland in 9 (Norway's land here includes Svalbard), Greece and Latvia in 5, the
rest in fewer. Malta was 0% in 2024 Q1 and fully measurable by late
2025, because adsb.lol's network grew.

## M. Where it can hear, the low-integrity signal points where EASA says (exploratory)

Not pre-registered. Ranking countries by the share of airborne ADS-B positions reporting
low GPS integrity (NIC below 7), in measurable squares only: 12 of the top 15 in 2024, 10
of 15 in 2025 and 8 of 15 in 2026 sit in the regions EASA's bulletin of 3 July 2026 names
(south and eastern Mediterranean, Black Sea, Middle East, Baltic Sea, Arctic), against
about a third of all ranked countries. Recounted on 17 December 2026 with ground positions
left out and Northern Cyprus added to the Mediterranean list; the first count gave 13, 8
and 8. High scorers outside the named regions are Belarus and Myanmar in every year,
Nepal, Pakistan and Azerbaijan in 2026, and Switzerland, the Netherlands and Czechia in
some years; none is checked against any source here. Liechtenstein's figure is its
neighbours' (finding K's grid limit). A low NIC can also come from old or faulty
equipment, which may explain the busy Western European airspaces.

## N. Four crisis countries were dark to both free radar and open flight tracking (confirmed for these archives)

Descriptive, not pre-registered (`overlap_radar.md`). Joining this ledger with gapwatch's
radar ledger for 2024 Q1 to 2026 Q3, with the same yardstick on both sides (25% or more
of the country below each system's minimum), Sudan, Chad, Libya and South Sudan were dark
to both in every quarter from 2024 Q1 to 2025 Q1, and Colombia in 2024 Q1 and Q2. All 22
radar-dark country-quarters were also dark to flight tracking; but flight tracking alone
was dark in 370 of the 396 crisis country-quarters, so the overlap itself is expected.
What it adds is the list: for five quarters, the two largest open, free views of Sudan,
Chad, Libya and South Sudan from above were both missing at once. Paid views existed.

## Limits

- This measures adsb.lol, the one network whose full history is open. Other trackers have
  more receivers and keep their archives private; this ledger says nothing about them.
- Flights never heard at all leave no trace, so "flown" and "unheard" are floors. As the
  network grows it hears more flights on both sides of a gap, so flown land grows too;
  compare quarters with care.
- Squares are 1 degree. A small country shares its square's status with its neighbours
  (Liechtenstein inherits from Switzerland and Austria; Lebanon and the Palestinian
  territories from Israel and Cyprus).
- Unheard is not only unheard. An aircraft that loses GPS stops reporting a usable
  position, so heavy jamming can itself make a square look unmeasurable. Low measurability
  near known jamming areas may be partly interference, not missing receivers.
- Country outlines are Natural Earth's: Somalia excludes Somaliland, France includes French
  Guiana, Norway includes Svalbard, and Northern Cyprus is its own unit.
