# Research-interest queries (`search_sponsors`)

How `interests`, `advanced_interests`, and `sort_field` work on `search_sponsors`.

## 1. `interests` vs `advanced_interests`

| Parameter | Format | Matching rule |
|---|---|---|
| `interests` | `list[str]` (lowercase) | Exact match against a sponsor's research interests; any one in the list matches (OR). |
| `advanced_interests` | `Keywords` (`all`/`any`/`none`) or `KeywordsQuery` (`root_group`) | Same schema as `search_grants` `topic`, but matched against the sponsor's **research interests**, not grant text. |

Key matching rules for `advanced_interests`:

- **Multi-word term**: must equal one interest **exactly** (e.g. `"cancer research"` matches only
  the interest `"cancer research"`, not `"breast cancer research"`).
- **Single-word term**: matches every interest that **contains** that word (e.g. `"cancer"`
  matches `"cancer"`, `"cancer research"`, `"breast cancer"`).
- Use short, common research-interest terms — never sponsor names.
- `*` and `?` are plain characters, not wildcards.

### Simple form (`Keywords`)

```json
{
  "all": ["climate"],
  "any": ["energy", "agriculture"],
  "none": ["military"]
}
```

### Nested form (`KeywordsQuery`)

```json
{
  "root_group": {
    "operator": "AND",
    "terms": [{"value": "oncology", "required": true}],
    "groups": [
      {
        "operator": "OR",
        "terms": [{"value": "pediatric"}, {"value": "immunotherapy"}]
      }
    ]
  }
}
```

## 2. Reading returned `interests`

When `interests` or `advanced_interests` is used, each returned `Sponsor` includes up to **20** of
its research interests (`{keyword, count}`):

- The **matched** interests appear first, followed by other top interests of that sponsor that did
  not match the query.
- Unrelated interests later in the list are expected — the filter itself already determined which
  sponsors were returned.

## 3. Sorting and limits

- Default sort: relevance to `query`, then `name` (`asc`).
- `sort_field: "grant_count"` (`sort_direction` defaults to `desc`, most grants first):
  - Slowest query in `search_sponsors` — use only for **one page** (`offset: 0`, `limit: 10–20`)
    to pick the main agency among similar names or rank top funders. Do not paginate deeply.
  - Ranks at most the first 100,000 matching sponsors.
  - Grant counts are refreshed every 2 minutes, so newly added grants may lag slightly.
- Paging limits: `limit <= 20`, `offset + limit <= 100000` (rejected, not truncated).
