# WireScreen teardown, with the media arm at the centre

16 December 2026. Public information only: the companies' own pages, Nieman Lab and
Nieman Reports, Wikipedia, CB Insights. Nobody was contacted. Labels: **confirmed**
(in a primary or the company's own public source), **likely**, **unverified**.
Company self-descriptions are confirmed as *claims*, not as facts.

## 1. What it is

- **One company, two units (confirmed).** The Wire Digital Inc., New York, "a news and
  technology company". Its units are **The Wire China**, a paywalled weekly magazine
  on China's economy, and **WireScreen**, a corporate-intelligence platform on Chinese
  companies and their owners. (Wire Digital conflict-of-interest statement, 10 June
  2024; The Wire China About page.)
- **Founders (confirmed).** David Barboza, former New York Times Shanghai bureau
  chief, two Pulitzer Prizes, began the database idea as a Nieman fellow in 2016 and
  left the Times in 2019. Lynn Zhang, co-founder and COO, a former private-equity
  financier. WireScreen says it was founded in 2019; the magazine launched April 2020.
- **Money (partly confirmed).** Started with angel investors and Barboza's own savings
  (Nieman Reports, Sept 2020). WireScreen's site shows Sequoia Capital and Harpoon
  Ventures as backers; CB Insights lists a Sequoia seed round. Amounts not public.

## 2. What it collects and how it structures it

- **Sources (company claim).** Public primary records in the original language:
  business registrations, shareholder disclosures, exchange filings, government
  procurement notices, patents, court filings, regulatory penalties and sanctions.
  "More than a million companies" by April 2020 (Nieman Lab).
- **Structure (company claim).** One profile per company and person; an ownership and
  control graph; a proprietary "Controlled Capital" measure of how much capital a
  person or entity really controls; network maps of co-investors; risk flags that
  travel along ownership links; saved lists and alerts; bulk screening by CSV upload.
- **Provenance (company claim).** "Every connection in WireScreen is traceable to the
  document it came from, not to a model's confidence score." Its own investigative
  playbook adds: "Data platforms point you to connections; original documents prove
  them."

## 3. The media arm: The Wire China

This is the part worth studying.

**What it publishes (confirmed).** 45 issues a year, each with a 3,000 to 5,000 word
cover story, a news analysis, a long Q&A, opinion, and **"The Big Picture"**, a
one-page data graphic. A free Sunday newsletter summarises the issue; the paid tier
adds a Friday reading list and a daily news feed. Staff: two editors from the FT and
WSJ, a graphics editor, four staff writers, and in 2020 about twenty contributors.

**What it costs (confirmed).** $25 a month or $249 a year now ($19 and $199 at launch
in 2020); group, university and student rates.

**Track record (confirmed, Wikipedia).** Early cover stories on the Luckin Coffee
fraud, GSK China whistleblowers and Chinese state purchases of US firms; first to
report a censored statement by Xiao Jianhua's Tomorrow Group (July 2020); a
whistleblower report on CLSA and CEFC (2021); coverage of Chinese billionaires using
South Dakota trusts, cited by a Hudson Institute report on kleptocracy (2021); the
China Books Review with Asia Society (2023); SOPA awards and finalists.

**How the two units relate.**

- *The founding idea (confirmed, Barboza's own words).* "Traditionally, journalists
  are on one side and they do their research, and then they throw it away and don't
  give it to anyone else." The plan was to keep reporters' documents, records and
  research, turn them into a database, and sell access to journalists, policymakers,
  scholars and business. "Many great stories are sitting out there in the data." The
  database "might not just help produce deeper news stories but also, eventually,
  finance them."
- *The wall (confirmed, company statement).* Since at least 2024 the two units have
  "separate employees and management"; WireScreen staff "have no influence over news
  coverage"; reporters "have no knowledge of WireScreen customers". The magazine may
  cover any company "regardless of whether or not there may be a corporate
  relationship with WireScreen".
- *What the magazine does for the data business (likely, my reading).*
  1. **Credibility.** A Pulitzer-winning newsroom with a record of exposés is the
     strongest possible proof that the data finds real things. WireScreen's own
     marketing leads with Barboza's reporting history.
  2. **Distribution and audience.** The readers it attracts (China desks at banks,
     law firms, think tanks, government, universities) are the same people who buy
     corporate due diligence. The magazine is a top-of-funnel that pays for itself.
  3. **A showroom.** "The Big Picture" graphics regularly draw on WireScreen data
     (Wikipedia says so), so every issue demonstrates what the database can show.
  4. **A research engine.** Reporting builds and checks the dataset; the dataset
     shortens the next story.
- *Which outlets cite WireScreen (partly confirmed).* WireScreen's own playbook says
  Dutch broadcaster Nieuwsuur consulted it for an ASML story (December 2024). It does
  not claim the New York Times used it for the case it lists alongside. I found no
  public Economist citation in a quick search (**unverified**; Vaish heard this in
  conversation with WireScreen, so it may be private or recent).

## 4. Who buys the data, and how it makes money

- **Customers (company claim).** "Multinational corporations, government agencies,
  universities, and law and consulting firms"; national-security professionals,
  defence contractors screening supply chains, and companies handling export
  controls and sanctions. A search result shows a Harvard Business School library page
  listing it as a database (not opened; likely).
- **Defense Department (confirmed as a marketplace listing, not a contract).** On 23
  April 2026 WireScreen announced it was "Awardable" on the Tradewinds Solutions
  Marketplace run by the Pentagon's Chief Digital and AI Office. That means it passed
  an evaluation and can be bought quickly; it is not itself a contract. No value is
  public.
- **FBI (company claim, unverified).** WireScreen's site headlines a position on the
  FBI's Specialized Open-Source Intelligence Tools contract (an IDIQ: a pre-approved
  vendor list, not guaranteed spending).
- **The Economist (unverified).** No public source found.
- **Revenue mix (likely).** Enterprise and government subscriptions to WireScreen
  carry the company; magazine subscriptions are a smaller, steadier line and a
  marketing channel.

## 5. What to take from it, and what not to

Take:

1. **Reporting and dataset as one loop.** Every story leaves a durable, reusable
   dataset behind, and the dataset suggests the next story.
2. **A regular data page.** "The Big Picture" is a fixed slot that shows the data
   off every week. Cheap, repeatable, shareable.
3. **Provenance as the product.** Every fact traces to a document. For conflict data,
   where trust is the scarce thing, this matters even more.
4. **Profiles, graphs, flags, watchlists, alerts.** Already carried into the gap
   monitor (`gapwatch/`): an area profile, flags with written reasons, provenance on
   every number, a watchlist, changes since the last run.
5. **Credibility from a named, accountable author.**

Do not take:

1. **Selling to defence and intelligence buyers.** WireScreen's customers include the
   Pentagon and (by its own claim) the FBI. That is a reasonable business for them,
   and the wrong one here: this work is about civilians in war zones, is kept separate
   from Vaish's defence work by rule, and must not produce anything that helps an
   attacker. Free, public, aggregate data only.
2. **Per-entity dossiers.** WireScreen profiles people. Here the unit is a country or
   a city, never a village, a camp or a person.
3. **Paywalled data.** The point of the radar story is that free data matters. A
   paywall on the dataset would undercut it.

## 6. Mapping the model onto this work

| WireScreen / The Wire China | Here |
|---|---|
| Magazine (paid weekly) | Substack "Field Test" posts (free), each tied to a finding |
| "The Big Picture" data page | A fixed monthly chart: the satellite coverage map of crisis areas from `gapwatch` |
| WireScreen database | A public, versioned dataset in the repo: coverage per crisis area per month, by satellite, with provenance |
| Provenance to the filing | Every number names its archive, query and date; reruns are one command |
| Watchlists and alerts | `gapwatch` watchlist (INFORM Severity High and Very High), with changes since the last run |
| Customers: firms and agencies | Users: newsrooms, humanitarian mappers (UNOSAT, REACH, CEOBS), researchers, and the satellite agencies themselves |
| Revenue: subscriptions | None planned. If ever: grants for public-interest data, not sales |

### The dataset worth building: a coverage ledger

A monthly, public table: for every country on the watchlist, how much of it each free
satellite saw, against the same months in earlier years, with flags and provenance.
Nobody publishes this today (likely; I found no equivalent). It would have shown
Sudan's radar blind spot in 2022, a year before the war, and it would show the next
one as it opens.

Who would use it, and why (likely):

- **Open-source investigators and newsrooms** deciding what free imagery exists
  before they plan a story.
- **Humanitarian mapping teams** deciding where to ask for commercial tasking.
- **ESA and Copernicus** as an outside check on where their plans leave gaps. This is
  the audience that could actually fix a gap.
- **Researchers** who need to know whether a missing signal is absence or blindness.

What it would take for them to use it (honest):

1. **Monthly runs that never miss**, published at a fixed address with a changelog.
2. **Ground truth for the method**: the coverage counts must match the archives when
   anyone checks. The retrospective found that archive copies disagree slightly; the
   dataset must name its archive per number.
3. **One finding a quarter** that shows it working (the Sudan gap is the first).
4. **A named, accountable author** and a corrections page. The retrospective is the
   start of that page.
5. **Reach**: posts that cite it, and being cited once by someone with an audience.
   That is the step that cannot be built in code.

Critique of the plan:

- A coverage ledger tells you where the satellites did not look. It does not tell you
  what happened there. Its value is as a warning and a context layer, not as evidence
  of harm.
- Monthly counts for 36 countries take about two hours of catalogue queries; fine for
  a scheduled job, slow for exploring.
- The ledger depends on one catalogue (Planetary Computer). If Microsoft changes or
  drops a collection, the series breaks; a second source (ASF) should be added for
  radar before anyone relies on the series.
- Sentinel-1 coverage is mostly planned in advance and public. Once the Sudan gap is
  known, the next one may be predictable from ESA's published plans rather than
  counted after the fact. That would be a better tool, and it is worth checking.
