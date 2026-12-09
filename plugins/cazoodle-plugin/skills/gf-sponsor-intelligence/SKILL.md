---
name: gf-sponsor-intelligence
description: Discover, disambiguate and profile funding sponsors (government agencies, foundations, corporations, international bodies, societies) in GrantForward. Use this whenever the user asks which agencies or foundations fund a research area, wants a dossier or mission summary of a specific sponsor, needs to compare sponsors by active grant volume, or wants a combined view of a sponsor's open grants, upcoming forecasts and past awards, even if they never say "sponsor". Searches by name, country, type and research interests, disambiguates similar agency names using grant counts, reads sponsor descriptions, and optionally synthesizes their open grants, pre-solicitations and awards when those scopes are granted. For finding specific open grants use gf-funding-finder.
compatibility: Requires the GrantForward (GF) MCP server and the gf_mcp scope, plus gf_sponsors_read; gf_grants_read, gf_pre_solicitations_read and gf_awards_read enrich the sponsor dossier with open calls, forecasts and past awards when granted.
metadata:
  publisher: GrantForward
  version: "1.0.0"
  scopes: "gf_mcp gf_sponsors_read"
---

# Sponsor intelligence: funder discovery and sponsor dossiers

Picking the right funder is half the battle in research development. GrantForward indexes
agencies, foundations, corporations, societies, and international bodies with their research
interests and active grant counts. This workflow handles both **funder discovery** ("which
foundations fund marine conservation?") and **sponsor profiling** ("tell me about the Simons
Foundation and what they fund").

## Ground rules for GrantForward tools

- Tool names may carry a host prefix (for example `mcp__gf__search_sponsors`). Put every argument inside the single `inp` object.
- **Stop on missing access.** This workflow needs `get_sponsor_detail`, which needs
  `gf_sponsors_read`. `search_sponsors` can work without it, through another scope, so only a
  `get_sponsor_detail` call tells. If it answers `insufficient_scope: required gf_sponsors_read`,
  tell the user that their GrantForward access does not include sponsor profiles
  (`gf_sponsors_read`) and stop. Do not substitute other GrantForward tools or answer from memory.
- **No contact details in GrantForward.** `get_sponsor_detail` returns the sponsor's description
  and metadata, **never** emails, phone numbers, or program-officer contacts. If asked for a
  contact, say plainly that GrantForward does not index sponsor contacts and link to the sponsor's
  GrantForward `url`.
- **An error is not "empty portfolio".** Optional portfolio checks (`search_grants`,
  `search_pre_solicitations`, `search_awards`) require their own OAuth scopes. If a scope is
  missing, report which portfolio section was skipped and deliver the sponsor profile from
  `search_sponsors` and `get_sponsor_detail`. If a call fails, report it and stop retrying.
- **Respect limits and latency:**
  - `limit` is at most 20 per page; `offset + limit` cannot exceed 100,000 (rejected, not cut).
  - `sort_field: "grant_count"` is the **slowest** request: use it for a single page (`offset: 0`,
    `limit: 10–20`) to pick the main sponsor among similar names or surface top funders — never to
    browse deep pages. It ranks at most the first 100,000 matching sponsors, and grant counts
    refresh every 2 minutes (a grant added minutes ago may not be counted yet).
- **Answer only from returned data.** Link every sponsor to its returned `url`. Never build or
  guess URLs.

## Pick the mode

- **Mode A — Profile a named sponsor** ("tell me about DARPA / Wellcome Trust / NSF"): follow
  Steps 1, 3, and 4.
- **Mode B — Discover funders for a topic** ("which foundations fund pediatric oncology?"): follow
  Steps 2, 3, and 4.

## 1. Resolve and disambiguate a named sponsor (Mode A)

Call `search_sponsors(query="<distinctive words>", sort_field="grant_count", limit=10)`:

- Use **distinctive words** (e.g. `"national science"`), not the full official title.
- If an acronym returns nothing, expand it to its words once before giving up.
- Similar names often exist (parent agency, sub-institutes, regional chapters). Use `grant_count`,
  `country`, `type`, `aliases`, and `parent_id` to pick the right entity.
- If several plausible sub-entities remain (e.g. NIH institutes) and they differ in meaning, ask
  one short clarifying question — or profile the parent plus top sub-entities by `grant_count`.

## 2. Discover sponsors by topic and filters (Mode B)

Call `search_sponsors` with `query=""` (empty is allowed when other filters are set) plus the
constraints the user asked for. For full interest-query rules, read `references/interest-queries.md`.

- **`interests`**: list of exact lowercase research-interest keywords (any one matches).
- **`advanced_interests`**: `Keywords` (`all` / `any` / `none`) or `KeywordsQuery` (`root_group`)
  matched against the sponsor's **research interests** (not grant text):
  - A multi-word term must equal an interest **exactly** (e.g. `"cancer research"`).
  - A single word matches every interest containing it (e.g. `"cancer"`).
  - Use short, common interest names; `*` and `?` are plain characters, not wildcards.
- **`types`**: `IncludeExclude` of sponsor types (`Federal/National`, `State/Provincial`,
  `Foundation`, `Corporate`, `Professional Association/Society`, `Academic`, `International`,
  `Other`).
- **`countries`**: sponsor's country (e.g. `"United States"`; common spellings like `"Vietnam"`
  are mapped automatically).
- **`sort_field: "grant_count"`** (one page only) puts the most active funders first.

**Reading returned `interests`**: when an interest filter is used, each sponsor returns up to 20
of its research interests — the **matched ones first**, followed by other top interests of that
sponsor. Seeing unrelated interests in the list is normal; the filter itself already decided who
matched.

If results are thin, switch multi-word phrases in `advanced_interests` to single core words, drop a
narrow filter, and note what you relaxed.

## 3. Read sponsor details

Call `get_sponsor_detail(sponsor_id)` for the target sponsor (Mode A) or the top 3–5 discovered
sponsors (Mode B) to retrieve their mission `description`.

## 4. Optional full-portfolio synthesis

When profiling 1–3 sponsors and the caller has the corresponding OAuth scopes, enrich the dossier:

| Section | Tool call | Scope needed |
|---|---|---|
| **Open grants** | `search_grants(sponsors={"include": [id]}, status=["Open", "Continuous"], sort_field="earliest_submission", limit=10)` | `gf_grants_read` |
| **Upcoming forecasts** | `search_pre_solicitations(sponsors=[id], status=["Active"], limit=10)` (never combine `sponsors` with `keywords_any`) | `gf_pre_solicitations_read` |
| **Recent funded awards** | `search_awards(sponsors=[id], sort_field="start_date", sort_direction="desc", limit=10)` (never combine `sponsors` with `keywords_any`) | `gf_awards_read` |

If a topic was also given, add it to `topic` (for grants) or `keywords_all` (for pre-solicitations
and awards). If any scope is missing, simply note which portfolio sections are unavailable.

## 5. Deliver

### Mode A — Sponsor dossier

1. **Overview**: sponsor name linked to `url`, `type`, `country`, `aliases`, active `grant_count`,
   and mission summary from `get_sponsor_detail`.
2. **Research focus**: top `interests` (with grant counts when present).
3. **Active portfolio** (for each available scope):
   - Open & continuous grants (total + top items with deadlines and amounts)
   - Active pre-solicitations / forecasts (total + upcoming items)
   - Recent awards (total + sample amounts and themes)
4. **Caveats**: GrantForward does not index sponsor contact details; `grant_count` refreshes every
   2 minutes.
5. **Next steps**: offer to run a targeted grant search for this sponsor with `gf-funding-finder`,
   or analyze its funded awards in depth with `gf-award-intelligence`.

### Mode B — Funder discovery shortlist

1. **Summary**: total matching sponsors, filters used, and any relaxations.
2. **Sponsor table**:
   `| # | Sponsor | Type | Country | Active grants | Matched interests | Mission summary |`
   Link every sponsor name to its GrantForward `url`.
3. **Next steps**: offer to profile any sponsor in depth (Mode A) or search open grants across the
   top sponsor IDs with `gf-funding-finder`.
