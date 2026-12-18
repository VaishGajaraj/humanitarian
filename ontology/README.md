# ontology: typed objects, links and checked actions over this repository (`hontology`)

The repository's findings, sources, datasets, Sudan event tables, checks, corrections,
pre-registrations and draft posts as one typed graph, built from the committed files.
Agents change it only through named actions, on a branch, and merges into main are
refused when the inputs changed. The design, the sources behind it and the open questions
are in [`DESIGN.md`](DESIGN.md).

```
pip install -e ./common -e "./ontology[test]"
python -m hontology query ready                  # which findings a post may state, and why not
python -m hontology query claim sudan-fire       # everything to read before restating a finding
python -m hontology actions                      # what an agent may change
```

| Path | What it is |
|---|---|
| `src/hontology/schema.py` | Object and link types, checked on every write. |
| `src/hontology/ingest.py` | Builds the base graph from committed files; maps free-text source names to source ids. |
| `src/hontology/actions.py` | The actions, their preconditions and the post guardrail. |
| `src/hontology/policy.py` | Who may run what, where. |
| `src/hontology/store.py` | Main (rebuilt, never stored), branches, merges and conflicts. |
| `src/hontology/queries.py` | The canonical context queries. |
| `schema.pg` | The same schema in Omnigraph's syntax, generated. |
| `log/main.jsonl` | Every merged action, in order. |
| `branches/` | Staged actions waiting for review. |

The graph holds ids, names, dates and wording already in the repository. It refuses any
coordinate or shape.
