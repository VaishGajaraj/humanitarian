# Restart briefs

One page per place, generated from the graph by `python -m hontology briefs aid_rebuild/briefs`
(or `python -m hontology brief PHL` for any place with aid channels). They are written for allied
and partner policy staff who want to know, for one country: how much US aid there was before the
2025 cuts, what is still paid for in FY2026, which channels two fixed rules point to as starting
points, what happened in order, what other donors did, the lessons that bear on it, the closest
past cases, and what is not settled.

The briefs recommend nothing on their own authority. The two rules are written out in
`ontology/src/hontology/aidbrief.py` with the lessons and ledger finding they come from, and
every figure and claim carries its id back to `aid_rebuild/data` or `aid_rebuild/fa_ledger`.
A test fails if a committed brief no longer matches what the generator writes, so rerun the
command after any data change.

Places: the six largest cuts (Philippines, Bangladesh, Nepal, Burma, Sri Lanka, Indonesia),
Vietnam and Cambodia, and Samoa and Tonga, where the Peace Corps is the live US channel.
