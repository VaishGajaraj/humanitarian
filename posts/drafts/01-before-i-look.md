<!--
Draft only, not published. Every claim below carries a label (confirmed, likely,
unverified) and a footnote. Numbers from the simulation are labelled simulated.
Check every footnote link and access date before publishing.
-->

# Before I look: can free radar see a burned village?

*Field Test, no. 1. Draft, December 2026.*

*Content note: this post discusses the destruction of villages in Darfur. It has no
graphic images.*

Between the end of March and the middle of June 2024, dozens of farming communities
around El Fasher in North Darfur were razed. Yale's Humanitarian Research Lab
documented the destruction of 41 of them in a report published this March, using
fire detections from NASA's satellites and high-resolution optical imagery from
commercial providers and from Europe's Sentinel-2 [confirmed].[^1]

That is how this kind of harm usually gets documented now. A fire shows up as a
hotspot. Someone pulls before and after pictures. Roofs that were there are gone, the
ground is scorched, and an analyst who knows what a Darfur village looks like from
above says so in a report. It works, and it is careful work.

It also has two weak spots. The best pictures cost money. And optical satellites
cannot see through cloud, which matters in a place where the rainy season runs from
June to September, the same months when villages are cut off and news gets thin.

So I want to test something narrower than "what happened". I want to know whether a
free instrument that sees through cloud can confirm what the optical monitors have
already confirmed.

## The instrument

Radar satellites send their own microwave pulse and record the echo, so they work at
night and through cloud. Two of them are free.

Europe's Sentinel-1 has imaged most of the world every week or two since 2014, in
C-band, a wavelength of about 5.5 cm [confirmed].[^2] NASA and ISRO's NISAR satellite
began releasing data to the public on 17 June 2026, in L-band, about 24 cm, which
passes through vegetation and is more sensitive to changes in the ground surface
[confirmed].[^3]

Radar has been used to map war damage before, mostly in cities, where concrete
buildings give a strong echo and their collapse changes it a lot.[^4] In Sudan I
found radar damage work for Khartoum, but nothing testing it on rural villages
[likely; this is a claim about my own search].[^5]

Rural villages are a different target. Many homes in rural Darfur are round huts
with grass roofs and grass or mud fences [likely; from published imagery
analyses, not from my own work]. Grass does not echo the way a brick wall
does. Whether a burned hut looks any different to a radar satellite is an open
question, and that is the question.

## The test

I am comparing radar change at the 41 razed communities with radar change at nearby
villages that no monitor reported as damaged over the same dates. If radar is useful,
burned places should look more changed than the controls. The standard measure of how
well a score separates two groups is the AUC: 0.5 is a coin flip, 1.0 is perfect.

I wrote the rules down before touching any real data.[^6] The main ones:

- Sentinel-1 should separate burned from control villages in the dry season with an
  AUC of at least 0.70. Below that, I will say it failed.
- It should do worse in the rainy season, when wet soil and growing plants change the
  whole scene.
- For events after NISAR's data began, L-band coherence (a measure of whether the
  ground stayed physically the same between two passes) should beat Sentinel-1 in the
  rainy season.

The thresholds, the grid, how many images count as enough: all of it is fixed in a
file in the repository, and a test fails if the code drifts from it. If I change
anything, the change goes in as a dated amendment with the reason, and the original
stays.

## What a simulation says, and why it does not count

Before any real image, I ran the whole pipeline on simulated villages [simulated].
Some had brick-like buildings that echo strongly; others were thatch, barely
brighter than the ground around them. Burns covered anywhere from a tenth of a
village to all of it. A few control villages changed for ordinary reasons, like new
building. And in half the events, I simulated rain.

Three things came out of it.

First, rain broke the coherence threshold I had pre-registered. In simulated rainy
seasons, 60% of untouched control villages crossed it, because rain changes
everything, not only burned places [simulated]. A reporter working from that
threshold would have flagged most of the healthy villages too. I added a second,
clearly labelled score that subtracts the change in the land around each village,
and in the simulation it cut false alarms to 5% [simulated]. That correction is
exploratory and does not replace the rules above.[^7]

Second, the villages C-band missed were the dim ones. Burned villages with thatch-like
buildings scored much lower than those with bright ones [simulated]. If real Darfur
villages behave like that, it is an argument for L-band.

Third, and most important: simulations are kind. Mine has no hills casting radar
shadows, no images slightly misaligned, no grazing herds, no seasonal grass fires.
The rain in it falls evenly, which is exactly what my correction assumes. Real
results will be worse, and I will publish them anyway.

## What I will publish, and what I will not

I will publish the aggregate result: how many villages, the AUC, the detection and
false alarm rates, by season. If a group is smaller than five, the code withholds it.

I will not publish the location of any village, any map, or any per-village score. If
radar flags a place that no monitor has reported, I will not announce it. A free
detector that finds villages is also a detector that finds people, and this work is
meant to help the people documenting harm, not anyone looking for targets.

The code, the rules and a running critique of my own work are public.[^8] If you
work on this and see a mistake, I would like to hear it.

The real data comes next.

V.

[^1]: Yale Humanitarian Research Lab, "The Impact of Systematic Razing of Agricultural
    Communities around El-Fasher", 10 March 2026, covering 31 March to 12 June 2024.
    Sensors listed in the report: NASA FIRMS (VIIRS and MODIS), Planet, Airbus, Vantor
    and Sentinel-2. https://ysph.yale.edu/download-file/f2198498-1b4e-4e83-8abb-56055b36b73e/
[^2]: European Space Agency, Sentinel-1 mission overview. Link to add before publishing.
[^3]: NASA and ASF NISAR data release notes. Link to add before publishing.
[^4]: For example, the open Pixel-Wise T-Test method for building damage (Ballinger,
    2024), validated in cities. Link to add before publishing.
[^5]: The novelty check behind this claim, with the sources searched:
    `research/` in https://github.com/VaishGajaraj/humanitarian
[^6]: Pre-registration, written 15 December 2026:
    `sudan_radar/docs/preregistration.md`.
[^7]: Amendment 1, 16 December 2026, in the same file. The simulation and its numbers:
    `sudan_radar/scripts/simulate_village_run.py` and `sudan_radar/docs/critique.md`.
[^8]: https://github.com/VaishGajaraj/humanitarian
