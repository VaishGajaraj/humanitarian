# site roadmap

## Where it stands (17 December 2026)

Ten pages built from committed results: five on satellite coverage, one on flight
tracking, two tests against confirmed harm, one verification tool and one on climate and
conflict. Every page builds from real files; the builder refuses positions, made-up data,
unlabelled findings and numbers that are not in the cited documents.

## Self-critique

- **Checked as images, not in a browser.** Charts were rendered to PNG and read; tooltips,
  sorting, the map slider, keyboard use and dark mode have not been tried in a real
  browser here, because the browser download is blocked in this environment. First job
  when a browser is available: screenshots at phone and desktop width, and an automated
  accessibility check (axe) in CI.
- **The lightest bin is now fairly strong.** To clear 2:1 contrast against white, "under
  5%" is a mid blue. Grids where most cells are near zero look busier than before. Worth
  testing a version where zero itself gets its own outline-only style.
- **The Sudan fire page has no chart.** There is no committed summary table, and
  village-level results are deliberately kept out. A small committed summary (counts by
  locality and month, no positions) would allow one.
- **Downloads repeat a file** when two datasets on a page read the same file.
- **No shareable state.** The map's quarter and a table's sort are not kept in the address.

## Next, in order

1. Browser checks (screenshots, axe) in CI once a browser can be installed.
2. A "superseded" banner on pages whose finding was retired or corrected, driven by the
   validation logs, so a reader of an old link sees the change.
3. Pages for the planted-area test and the access ledger when their results are committed.
4. Quarter and sort kept in the page address.
5. Dedupe downloads by file.
6. A committed, position-free summary for the Sudan fire check, then a chart for it.
