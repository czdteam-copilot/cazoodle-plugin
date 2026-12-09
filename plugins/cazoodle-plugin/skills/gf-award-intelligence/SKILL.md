---
name: gf-award-intelligence
description: Analyze past and ongoing funded awards (grants already given) in GrantForward to see what sponsors actually fund, benchmark award amounts, identify funded institutions and principal investigators, or review a researcher's or organization's grant track record. Use this whenever the user asks who got funded on a topic, what a sponsor has funded recently, how much typical awards are worth, what grants an institution or PI has won, or wants competitive award intelligence before writing a proposal, even if they never say "award". Resolves sponsors and categories, queries awards cleanly without keyword/sponsor OR traps, reads top abstracts, and delivers an evidence-backed funded-landscape brief with honest sample caveats. For open grants to apply for use gf-funding-finder; for upcoming forecasts use gf-funding-radar.
compatibility: Requires the GrantForward (GF) MCP server and the gf_mcp scope, plus gf_awards_read.
metadata:
  publisher: GrantForward
  version: "1.0.0"
  scopes: "gf_mcp gf_awards_read"
---

# Award intelligence: funded projects, benchmarks and track records

An **award** is a grant that was already given — not an opportunity to apply for. Past and ongoing
awards show what sponsors *actually* fund in practice: typical dollar sizes, favored methods,
recurring recipient institutions, and funded PIs. This workflow turns GrantForward award records
into a grounded brief without overclaiming beyond the retrieved sample.

## Ground rules for GrantForward tools

- Tool names may carry a host prefix (for example `mcp__gf__search_awards`). Put every argument inside the single `inp` object.
- **Stop on missing access.** This workflow needs `search_awards` and `get_award_detail`, which
  need `gf_awards_read`. If a call answers `insufficient_scope: required gf_awards_read`, tell the
  user that their GrantForward access does not include award data (`gf_awards_read`) and stop.
  Do not substitute other GrantForward tools or answer from memory.
- **Resolve named filters before searching:**
  - Sponsors -> `search_sponsors(query="<distinctive words>")` (pass integer IDs in `sponsors`).
    A sponsor is never a keyword.
  - Fields -> `search_categories(query="...")` (pass exact returned names in `categories`).
- **Critical query trap: never combine `keywords_any` with `sponsors`.** GrantForward ORs
  `keywords_any` with the `sponsors` filter, which returns unrelated awards from that sponsor or
  unrelated sponsors matching the words. Put sponsor IDs in `sponsors` and topic terms in
  `keywords_all` instead.
- **Plain-text keyword rules**: `keywords_all`, `keywords_any` and `keywords_exclude` take plain
  words and `"quoted phrases"` only — **no** `AND`, `OR`, `NOT`, parentheses, or minus signs. They
  search title, program, abstract, and program manager.
- **Respect limits.** `limit` is at most 20 per page. `offset + limit` cannot exceed 100,000, and
  `total` is capped at 100,000 (report 100,000 as "at least 100,000").
- **An error is not "no awards".** Report missing OAuth scopes or failed calls plainly and stop
  retrying.
- **Answer only from returned data.** Link every award to its returned `url` (the GrantForward
  page — there is no link to the sponsor's original page). Say "not stated" for missing fields.

## 1. Pick the analysis lens

Settle the goal from the user's request and choose the right filters and sort:

| Goal | Key filters | Recommended `sort_field` / `sort_direction` |
|---|---|---|
| **Topic funded landscape** ("what's been funded in X?") | `keywords_all` (or `keywords_any` without `sponsors`), `start_dates` (e.g. last 3–5 years), optional `categories` | Unset (relevance) for topical focus; run a second call with `awarded_amount` `desc` or `start_date` `desc` for largest / newest |
| **Sponsor funding priorities** ("what does NSF fund in X?") | `sponsors=[<id>]` + `keywords_all` (never `keywords_any`), `start_dates` | `start_date` `desc` (recent priorities) and `awarded_amount` `desc` (flagship awards) |
| **PI or organization track record** ("grants won by MIT / Jane Doe") | `recipients=[...]` and/or `principal_investigators=[...]` | `start_date` `desc` or `awarded_amount` `desc` |
| **Award size benchmark** ("typical size for X grants") | Topic + `sponsors` + `types` + recent `start_dates` | `awarded_amount` `desc` (top end) and `awarded_amount` `asc` (lower end) |

Filter details:

- **`recipients`** (organization names) and **`principal_investigators`** (person names): each
  entry must match all its words; multiple entries are ORed. Use distinctive words as written in
  records — investigator names are usually `"LAST, FIRST"` (e.g. `"SMITH, JANE"` or just the
  distinctive last name + first name).
- **`status`**: `Ongoing`, `Finished`, or `Unspecified` (award states no status). Leave unset for
  all statuses.
- **`start_dates`**: `{"from": "YYYY-MM-DD", "to": "YYYY-MM-DD"}` (either end optional). Convert
  relative phrases ("last 5 years") from today's date.
- **`amounts`**: awarded amount in USD (`min` / `max`, either end optional; convert other
  currencies first).
- **`types`**: `IncludeExclude` of fixed award types (`Research Project`,
  `Fellowship/Scholarship/Dissertation`, `Training/Course`, `Equipment/Facility/Organization`,
  `Collaboration/Cooperative Agreement`, etc.).
- **`cfda_numbers`**: US federal program numbers (e.g. `'93.701'`).

## 2. Search and adjust

Call `search_awards` with `limit: 20`. Remember that when `sort_field` is set (`award_title`,
`start_date`, `awarded_amount`), `sort_direction` defaults to **`asc`** — always pass `"desc"` for
newest or largest awards.

Adjusting:

- **Zero or too few hits**: relax one constraint at a time — fewer words in `keywords_all`, shorter
  PI/recipient name (e.g. drop middle initial or try `"LAST, FIRST"`), drop a category or type
  filter, widen `start_dates` — and tell the user what you relaxed.
- **Too many or off-topic hits**: add a distinguishing term to `keywords_all` or
  `keywords_exclude`, or narrow by `sponsors`, `categories`, `types`, or `start_dates`.
- **Paging**: fetch `offset > 0` only when the user asks for more or when a small second page is
  needed to verify a pattern.

## 3. Read abstracts on the most informative awards

Call `get_award_detail(award_id)` on the top 3–6 representative awards to inspect `abstract`,
`program_title`, `categories`, `cfda_number`, and `fiscal_year`. Use these details to explain
*what* funded projects actually propose (methods, populations, deliverables) rather than
extrapolating from titles alone.

## 4. Deliver

Use this structure, skipping sections that don't apply:

1. **Bottom line**: 2–3 sentences answering the question directly, with total matching awards
   (noting "at least 100,000" if capped).
2. **Notable awards table**:
   `| Award | Sponsor | Recipient | PI | Amount (USD) | Start date | Status |`
   Link every title to its GrantForward `url`. Note "not stated" for null fields.
3. **Observed patterns** (clearly scoped to the retrieved sample):
   - Typical award amounts seen (e.g. median/range of the returned page, labeled as sample-based,
     not a full-index statistic)
   - Recurring sponsors, programs (`program_title` / `cfda_number`), and funded themes from
     `get_award_detail` abstracts
   - Active recipient institutions or PIs appearing in the sample
4. **How I searched & caveats**: filters, date window, any relaxations, and explicit note that
   patterns come from the top N retrieved records (out of `total`), not a complete census of all
   matches.
5. **Next steps**: offer to find **currently open** grants from the top sponsors with
   `gf-funding-finder`, check upcoming calls with `gf-funding-radar`, or profile a sponsor with
   `gf-sponsor-intelligence`.

## Common mistakes

- Treating an award as an open funding opportunity to apply for.
- Combining `keywords_any` with `sponsors` (they are ORed, polluting the results).
- Sorting by `awarded_amount` or `start_date` without setting `sort_direction: "desc"`.
- Reporting statistics computed from 20 returned awards as if they were population averages across
  thousands of matches.
