# Restart briefs

In 2025 the US cut most of its foreign aid. Each file here is one page about one country:
how much US aid it got before and after the cuts, which US programs are still paid for,
which of those could be a starting point if the US wanted to rebuild, what happened in
order, what other countries gave, lessons from past cases, and what is still unsure.

A program builds every page from the data in `aid_rebuild/`. It adds no numbers of its own.
The pages give no advice. They pick starting points with two fixed rules, written out in
`ontology/src/hontology/aidbrief.py`. Every claim has an id that leads to its source.

Countries: the six with the biggest cuts (Philippines, Bangladesh, Nepal, Burma, Sri Lanka,
Indonesia), plus Vietnam and Cambodia (war clean-up programs and past restarts), plus Samoa
and Tonga (the Peace Corps is the main US program still running there), plus Fiji
(the Peace Corps came back in 2022), plus Solomon Islands (a promised Peace Corps return stalled for years while its ties with China grew).

To rebuild the pages after the data changes: `python -m hontology briefs aid_rebuild/briefs`.
A test fails if a page is out of date. For any other country: `python -m hontology brief PHL`.
