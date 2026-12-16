<!--
Draft only, not published. Every claim carries a label (confirmed, likely,
unverified) and a footnote. Archive counts were taken on 16 December 2026 and can be
rerun with sudan_radar/scripts/archive_gap.py and the ASF search API. City-level
counts only; no village, camp or person is located anywhere in this post.
-->

# The war nobody could see on radar

*Field Test, no. 2. Draft, December 2026.*

In 2023 and 2024, Europe's free radar satellites took 243 images of Kyiv and 182 of
Gaza. Of Khartoum, they took none [confirmed].[^1]

Not a few. None. The same is true of Wad Madani, El Obeid and El Fasher, a city
that spent most of 2024 under siege and was imaged once, on 5 October [confirmed].[^1]
The war in Sudan began on 15 April 2023. The first free radar image of Khartoum
after that was taken on 18 April 2025, three days after the war's second
anniversary, by a satellite that had been in orbit for less than five months
[confirmed].[^1][^2]

I found this by accident. I was testing whether free radar could confirm the burning
of villages in Darfur that Yale's Humanitarian Research Lab had already documented,
and I kept running out of images. So I stopped testing the villages and counted the
archive.

## What radar is for

Most of what we see of wars from space is optical: photographs, taken by satellites
that need daylight and clear skies. Radar is different. It sends its own signal and
reads the echo, so it works at night and through cloud and smoke. Europe's two
Sentinel-1 satellites did this for the whole planet, every six to twelve days, and
gave the data away. For researchers and small newsrooms that cannot buy commercial
imagery, they were the all-weather record of what changed on the ground. The
building-damage estimates for Gaza that newsrooms relied on were built on them
[confirmed].[^8]

## What happened

In December 2021, one of the two satellites, Sentinel-1B, failed and could not be
recovered [confirmed].[^2] With one satellite left, ESA kept Europe's coverage whole
and adjusted the rest of the world around priorities such as earthquake zones and
volcanoes [confirmed].[^2] Sudan is not mentioned in anything I read.

The archive shows what that meant. Across a grid laid over the country, two thirds of
Sudan had no radar image at all in 2023, and three quarters of Darfur [confirmed].[^1]
The western and eastern edges kept their passes, around El Geneina, Nyala and Port
Sudan. The middle, where the war began, went dark.

It was not the Sahel in general. Over the same years Mali, Burkina Faso and Niger
kept 25 to 30 passes a year. So did Tigray and eastern Congo. Chad and South Sudan
lost about a third of their area, on the side nearest Sudan [confirmed].[^1] The dark
band sat over Sudan's middle.

I don't think anyone chose this. The gap began more than a year before the war, and
a band of tracks dropped from a plan for any reason would look exactly like this
[likely]. But nobody put it back once the war started, and the war happened inside
it.

## What it cost

The people who rely on free radar noticed. The Conflict and Environment Observatory
wrote in May 2025 that its radar assessment of Sudan was held back because "a failure
of the ESA's Sentinel-1 satellite meant that the data required for Sudan was
unavailable" [confirmed].[^3] A geographer who maps conflict damage told an interviewer
there were "very clear gaps over a stretch of Africa, which included Sudan"
[confirmed].[^4] Those are the only public mentions I found. Nobody, as far as I can
tell, had counted it [likely].

What filled the hole was money. The UN's comprehensive damage assessment of Sudan
lists only commercial optical imagery [confirmed].[^5] A commercial radar company
imaged Khartoum's airport for its customers from April 2023 [confirmed].[^6] That is
good work. It is also work that depends on who can pay, or who can persuade a company
to point a satellite. For two years, what the rest of us could check for ourselves
stopped at Sudan's edges.

## What it means for my own test

It explains some of what went wrong with mine. My village test ran on the one part of
Darfur that kept a thin line of passes, and I could not run its dry-season version at
all, because the villages had no images [confirmed].[^7] The test failed twice anyway,
for reasons I will write about separately. But it would have been a fairer test with
the images that Ukraine got.

Coverage came back in 2025, with more passes than before the war [confirmed].[^1]
Anything burned, flooded or levelled in central Sudan in 2023 and 2024 has no free
radar "before and after", and never will.

## Limits

These are counts of archive entries, from two independent copies of the archive,
Microsoft's and NASA's. I could not reach ESA's own catalogue. Commercial and national
radar satellites may have covered more of Sudan than I found; I only know of the
case above. And I have not asked ESA why central Sudan dropped out of the plan. If
anyone knows, I would like to correct this.

The counts, the code and the method are in the repository linked below, so you can
check every number yourself.

V.

[^1]: Archive counts from Microsoft Planetary Computer (Sentinel-1 GRD) and NASA's
    Alaska Satellite Facility search API, 16 December 2026. Method and tables:
    `sudan_radar/docs/radar_blind_spot.md`.
[^2]: ESA, Sentinel-1B anomaly and single-satellite observation plan, Living Planet
    Symposium 2022; Sentinel-1C user data release, 26 March 2025.
[^3]: CEOBS, "The environmental costs of the war in Sudan", 21 May 2025.
[^4]: Jamon Van Den Hoek, interview with MERIP, February 2026.
[^5]: UNOSAT, comprehensive damage assessment of Sudan, product CE20231504SDN,
    December 2025, image credits.
[^6]: Capella Space, "Case Study: Measuring the Impact of the Battle of Khartoum",
    2023.
[^7]: `sudan_radar/docs/critique.md`.
[^8]: Corey Scher and Jamon Van Den Hoek, "Active InSAR monitoring of building
    damage in Gaza during the Israel-Hamas War", arXiv 2506.14730, 2025.
