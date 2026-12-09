# Query and filter reference (`search_grants`)

Detailed contract for `topic` keyword expressions and structured filters in `search_grants`.

## Contents
1. Keyword objects (`topic`): simple form (`Keywords`), nested form (`KeywordsQuery`)
2. Filter specifics: `applicant_types`, `applicant_locations` and `activity_locations`,
   `deadlines` vs `relative_deadline`, `amounts`, limits and sorting

## 1. Keyword objects (`topic`)

Use a keyword object when specific terms or programs must appear, or when you need `sort_field`.
Keywords describe the **topic only** — never put sponsor names, IDs, dates, amounts or places here
(exception: adding a place name as a keyword when you specifically want place-targeted grants
instead of `"Unrestricted"` ones).

- Each term is matched as an **exact phrase** in the grant title and description. Common stopwords
  are ignored.
- Put **one concept per term**; keep a multi-word phrase as a single string without quotes or
  boolean operators (`"machine learning"`, not `'"machine learning" AND health'`).

### Simple form (`Keywords`)

```json
{
  "all": ["single-cell", "transcriptomics"],
  "any": ["neurodegeneration", "alzheimer"],
  "none": ["clinical trial"]
}
```

- `all`: every term must match (core topic).
- `any`: at least one term must match (alternatives / synonyms).
- `none`: excludes grants matching any listed term.
- The three lists are combined with AND.

### Nested form (`KeywordsQuery`)

Use `root_group` when you need nested AND/OR logic (for example, two separate synonym groups ANDed
together):

```json
{
  "root_group": {
    "operator": "AND",
    "terms": [
      {"value": "battery", "required": true},
      {"value": "military", "excluded": true}
    ],
    "groups": [
      {
        "operator": "OR",
        "terms": [
          {"value": "solid-state"},
          {"value": "lithium metal"}
        ]
      }
    ]
  }
}
```

Rules for `KeywordGroup`:

- Mark core terms `"required": true`.
- Put synonyms as plain terms (neither `required` nor `excluded`) inside a nested `"OR"` group.
- Plain terms are optional individually, but at least one plain term in an OR group must match.
- An `"excluded": true` term applies to its whole group; a group itself cannot be negated.

## 2. Filter specifics

### `applicant_types`

There is **no** `exclude` list on `applicant_types`. To exclude a group, include its `"Not for ..."`
value in `include` (for example `"Not for Commercial"`).

Validation rules enforced by the server:

- Never combine a type with its own `"Not for ..."` form (e.g. `"Graduate"` + `"Not for Graduate"`).
- Never combine `"Any Individuals"` with `"Not for ..."` individual roles (`Undergraduate`,
  `Graduate`, `Investigator`, `Early Career`, `Senior`, `Other Individuals`), nor
  `"Not for Any Individuals"` with any of those roles.
- Never combine `"Any Organizations"` with `"Not for ..."` organization roles (`Academic
  Institution`, `Non-profit Organization`, `Commercial`, `Governmental Organization`, `Other
  Organizations`), nor `"Not for Any Organizations"` with any of those roles.

### `applicant_locations` and `activity_locations`

- Always resolve place names with `resolve_locations` (1–20 places per call) and pass the returned
  `'Country'` or `'Country/State/County/City'` strings verbatim. Skip any `null` result.
- Locations are hierarchical: including a state also matches grants open to its whole country;
  excluding removes only that exact place.
- `*` and `?` are plain characters, not wildcards.
- `include_unspecified` defaults to `true` (keeps grants that state no location). Even with
  `include_unspecified: false`, grants marked `"Unrestricted"` are **always** kept when `include` is
  set.

### `deadlines` vs `relative_deadline`

- `deadlines`: `{"from": "YYYY-MM-DD", "to": "YYYY-MM-DD"}` — both bounds required, `from <= to`.
- `relative_deadline`: `{"type": "within" | "from", "direction": "next" | "last", "count": N, "unit": "day" | "week" | "month"}`. Replaces `deadlines` if both are set.
- Both apply to `Open` and `Closed` grants; `Continuous` grants have no deadline and are kept
  whenever `"Continuous"` is in `status`.

### `amounts`

- USD only; convert other currencies before calling.
- Matched by range overlap (`min <= max` when both set).
- `include_unspecified` defaults to `true`.

### Limits and sorting

- `limit`: 1–20 per page.
- `offset + limit <= 50000` (larger values are rejected with the max allowed offset, not truncated).
- `total` is capped at 50,000.
- `sort_field` values: `earliest_submission`, `added_date`, `amount_per_grant_max`,
  `sponsors_sort`, `title_sort` (ignored when `topic` is a semantic string). `sort_direction`
  defaults to `asc`.
