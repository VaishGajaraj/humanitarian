# How this could earn money one day

This page lists ways the project's tools could one day bring in money to keep the work going. These are proposals only. Nothing here has been bought, signed up for or offered to anyone.

The free core stays free: the public site, the checked findings and the coverage lookup
at country and quarter level. Anything sold sits on top of that, and nothing sold ever
includes the position of a person, village, camp or facility.

## What the toolkit is

It answers two questions before someone relies on a satellite claim about a crisis
country. First, has this finding been checked (a passing rerun and a cited source)?
Second, could free satellite radar see that country in that quarter at all? Exports come
as CSV, JSON and GeoJSON files at country and quarter level (`python -m hontology export`,
and `api/` on the site).

## Paths, with who pays and what must be true first

| Path | Who pays | What must be true first |
|---|---|---|
| **Grants** for open verification infrastructure | Space-agency applied-science programmes, foundations that fund open-source investigation and journalism, and US or allied research funders interested in imagery coverage | A public track record (the site live, findings dated and checked), a named fiscal home or company to receive money, and a one-page plan. Cheapest to try and fits what exists today. |
| **Coverage-gap alerts**: tell me when a watched country goes dark or comes back | Newsroom open-source desks, NGO security and analysis teams, risk consultancies | The ledger refreshes on a schedule without a person (monthly rather than quarterly), it covers more countries (including US allies and the Asia-Pacific), and alerts have run reliably for a few months for free first. |
| **Verified-findings dataset and API** with history, bulk access and a service promise | Satellite-analytics firms, insurers and political-risk firms, researchers who need a citable, versioned source | A licence chosen for the repository (it has none yet), each upstream source's terms checked for resale (Copernicus, UCDP, ASF and Natural Earth differ), and enough findings past the gate to be worth paying for. |
| **Custom coverage audits**: for this region and window, which instruments could have seen what, and which claims hold up | NGOs, accountability lawyers, US and allied government analysts | A few public case studies as samples, a clear conflict-of-interest and prepublication-review policy given the owner's background, and, for US government work, registration in SAM.gov (the owner's own step). |
| **Referrals to commercial imagery** where free radar was dark | Commercial radar and optical providers, as referral or partner fees | Their catalogues can be queried openly, users are told about the referral, and the lookup's answer never changes because of it. |

In the table: NGO means non-governmental organisation (a charity or aid group); API means
an application programming interface, a way for other software to pull the data; UCDP is
the Uppsala Conflict Data Program; ASF is NASA's Alaska Satellite Facility; SAM.gov is the
US government's register of companies it can pay.

## Suggested order

1. Keep the site live and growing, and apply for one or two grants on the strength of it.
2. Run free alerts for a handful of users to learn whether anyone would pay.
3. Only then choose between the dataset and the audit service. They pull in different
   directions (a product versus consulting).

## What would stop a path

- Any request to sell or reveal positions, private individuals or restricted material.
- Upstream terms that forbid resale of data built from theirs.
- Work about China, Israel or Gaza, which stays out until the owner says otherwise
  (`ontology/public.json`).
