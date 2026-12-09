---
name: gf-funding-finder
description: Find open and continuous funding opportunities (grants, fellowships, scholarships, contracts) in GrantForward matching a research idea, project abstract, or set of constraints. Use this whenever the user asks to find grants or funding for a topic, project, student, postdoc, faculty member, or organization; wants funding from specific sponsors, countries, fields, or within a deadline or dollar range; or pastes a project summary asking "what grants can I apply for", even if they never say "GrantForward". Resolves places, sponsors and categories first, searches via semantic and/or keyword channels, vets the top hits with full details, and delivers a ranked shortlist with deadlines, amounts, eligibility notes and links. For deep eligibility auditing of specific grants use gf-grant-fit-check; for upcoming calls not yet open use gf-funding-radar; for past funded projects use gf-award-intelligence.
compatibility: Requires the GrantForward (GF) MCP server and the gf_mcp scope, plus gf_grants_read.
metadata:
  publisher: GrantForward
  version: "1.0.0"
  scopes: "gf_mcp gf_grants_read"
---

# Funding finder

A useful grant shortlist is **eligible** (fits who is applying, where and when), **current**
(open or continuous, not expired), and **verified** (key constraints checked against full grant
records, not guessed from search snippets). GrantForward separates topic matching from structured
filtering, and named filters require resolved IDs or canonical names. Follow this workflow from
request to vetted shortlist.

## Ground rules for GrantForward tools

- Tool names may carry a host prefix (for example `mcp__gf__search_grants`). Put every argument inside the single `inp` object.
- **Stop on missing access.** This workflow needs `search_grants` and `get_grant_detail`, which
  need `gf_grants_read`. If a call answers `insufficient_scope: required gf_grants_read`, tell the
  user that their GrantForward access does not include grant data (`gf_grants_read`) and stop.
  Do not substitute other GrantForward tools or answer from memory.
- **Resolve every named filter before searching.** A guessed place, sponsor name or category
  silently returns 0 hits:
  - Places -> `resolve_locations(locations=[...])` (up to 20 names per call; skip any `null`
    result and use returned strings verbatim).
  - Sponsors -> `search_sponsors(query="...")` (use distinctive words, not the full official name;
    pass the returned integer IDs in `sponsors`).
  - Subject fields -> `search_categories(query="...")` or browse via `parent_id` (pass exact
    returned category names in `categories`).
- **An error is not "no grants".** A missing OAuth scope (`insufficient_scope`) or a backend
  error fails the call. Report either plainly and stop retrying.
- **Respect limits.** `limit` is at most 20 per page. `offset + limit` cannot exceed 50,000, and
  `total` is capped at 50,000 (report 50,000 as "at least 50,000"). Only public grants are
  searchable or readable; any other ID returns "not found" in `get_grant_detail`.
- **Answer only from returned data.** Link every grant to its returned `url` (never build or guess
  URLs). Say a field is "not stated" instead of assuming deadlines, amounts or eligibility.

## 1. Capture the brief

Split the request into **topic** (what the work is about) and **constraints**:

- **Status**: default to `["Open", "Continuous"]` unless the user asks for closed/past or all
  grants. Without `status`, closed grants are returned too.
- **Timing**: use `relative_deadline` for "within the next 3 months" style requests; use `deadlines`
  (`from` / `to`) for explicit dates. (`relative_deadline` replaces `deadlines` if both are set.)
- **Budget**: `amounts` in USD (convert other currencies yourself first).
- **Applicant & eligibility**: `applicant_types`, `citizenships`, `applicant_locations`,
  `activity_locations`, `is_limited`.
- **Sponsor & program**: `sponsors` (IDs), `sponsor_types`, `sponsor_countries`, `grant_types`,
  `cfda_numbers`, `categories`.

Ask one short question only if the request cannot be searched as is. Otherwise set only the filters
the user asked for or clearly implied (every extra filter narrows results) and state your
assumptions.

## 2. Resolve named filters

| User mentions | Lookup call | How to pass it |
|---|---|---|
| City, state, or country of applicant/work | `resolve_locations(locations=[...])` | Use returned `'Country/State/County/City'` strings in `applicant_locations` or `activity_locations`. `*` and `?` are literal, not wildcards. |
| Named agency or foundation | `search_sponsors(query="<distinctive words>")` (expand acronyms if empty; use `sort_field: "grant_count"` on one page to pick the main agency among similar names) | Put IDs in `sponsors: {"include": [...]}` (or `"exclude"`). Never put a sponsor name in `topic`. Use `sponsor_types` for kinds of sponsors (e.g. `Foundation`), not named ones. |
| Broad academic field | `search_categories(query="...")` or `search_categories()` to browse top level | Pass exact returned `name` values in `categories`. Use categories when the user names a field rather than a narrow topic, or to narrow a broad search. |

If several plausible sponsors match, include all of their IDs (values inside a list are ORed) or
ask one short question if they are genuinely different organizations.

## 3. Search through the right topic channel

Choose the `topic` form to match how the user described their work. For full syntax and filter
edge cases, read `references/query-and-filters.md`.

| Channel | When to use | How to call `search_grants` |
|---|---|---|
| **Semantic query** | User describes a goal, project or abstract in their own words, or keywords would be vague | Pass `topic` as one short plain-language sentence of what the work aims to achieve — **no dates, amounts, places or sponsors in it**. Always ranked by similarity; ignores `sort_field`. |
| **Simple keywords** | User names specific terms, methods or programs that must appear, or wants results sorted (e.g. by deadline or max amount) | `topic={"all": [...], "any": [...], "none": [...]}`. Each term is an exact phrase in title/description; one concept per term, no quotes or boolean operators. |
| **Nested keywords** | Synonyms combined with required concepts or exclusions | `topic={"root_group": {"operator": "AND", "terms": [...], "groups": [...]}}`. |
| **Filter-only browse** | User asks for "all NIH open grants due next month" with no topic | Omit `topic` and set `sort_field` (e.g. `earliest_submission`, `amount_per_grant_max`, `added_date`). |

Key filter behaviors to keep in mind:

- Different filters are ANDed; values inside one list are ORed.
- `applicant_locations`, `activity_locations`, `citizenships`, `applicant_types` and `amounts` keep
  grants that state nothing unless `include_unspecified: false`. Use `false` only when the user
  needs an explicit requirement.
- **Location Unrestricted quirk**: with included locations, grants marked `"Unrestricted"` (open to
  any place) are **always kept**, even with `include_unspecified: false` — and they are most of the
  index (e.g. a Vietnam filter still keeps ~90% of grants in a semantic search). For place-specific
  grants, also add the place to keyword `topic`, or note clearly that unrestricted grants are
  included.
- **Semantic performance**: a semantic query ranks every grant matching the filters, so avoid a
  bare filter set (e.g. only `status`); add any narrowing filter the user implied. Its `total` is
  the number of grants ranked, not the number of grants about the topic.
- **Sorting**: `sort_direction` defaults to `asc`. Sorting by `earliest_submission` ascending puts
  grants without a deadline first; use `desc` for largest (`amount_per_grant_max`) or newest
  (`added_date`).
- **Deadlines**: apply to `Open` and `Closed` grants; `Continuous` grants have no deadline and are
  kept whenever `Continuous` is in `status`.

## 4. Check results and adjust

- **Zero or too few results**: relax one constraint at a time — broaden keywords or add synonyms,
  switch from keywords to a semantic query, set `include_unspecified` back to `true`, or drop the
  narrowest filter — and tell the user exactly what you relaxed.
- **Too many or off-topic results**: tighten the topic (add a required or excluded term, or switch
  from a vague semantic query to focused keywords) or add a filter the user implied.
- **Paging**: fetch `offset > 0` only when the user asks for more results.

## 5. Vet the top candidates

Before finalizing a shortlist, call `get_grant_detail(grant_id)` on the top 3–6 most promising
grants (or any grant the user asks about in detail) to confirm:

- `eligibility` and `all_applicant_types` actually fit the user
- `is_limited` (limited-submission cap per institution — flag early, because internal campus
  deadlines come weeks before the sponsor deadline)
- `description` matches the real scope of the project (not a false keyword hit)

## 6. Deliver

Use this structure, skipping sections that don't apply:

1. **Summary**: 1–2 sentences with total matches found (noting "at least 50,000" if capped, or
   explaining that semantic `total` is the ranked pool) and any filter assumptions or relaxations.
2. **Shortlist table**:
   `| # | Grant | Sponsor | Deadline | Amount | Fit & flags |`
   Link every grant title to its GrantForward `url`. Note `Continuous` or `not stated` where
   applicable, and flag `Limited submission` or `Unrestricted location` when relevant.
3. **Top-pick notes** (for vetted grants): 2–3 lines each summarizing scope and eligibility from
   `get_grant_detail`, with anything unstated marked for verification on the official solicitation.
4. **How I searched**: topic form (semantic vs keywords), resolved sponsors/locations/categories,
   and active filters.
5. **Next steps**: offer to run a full eligibility & go/no-go audit with `gf-grant-fit-check`,
   check upcoming calls with `gf-funding-radar`, or inspect past funded projects from these
   sponsors with `gf-award-intelligence`.

## Common mistakes

- Putting a sponsor name, deadline, location or dollar amount inside a semantic `topic` string.
- Guessing a category or location string without calling `search_categories` or `resolve_locations`.
- Assuming a location filter returns only place-specific grants without accounting for
  `"Unrestricted"` grants.
- Presenting a semantic search's `total` as "N grants about your topic" instead of the ranked pool.
- Omitting `status: ["Open", "Continuous"]` and accidentally surfacing closed grants as open calls.
