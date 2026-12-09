---
name: gf-funding-radar
description: Track upcoming funding announcements (pre-solicitations, forecasts, notices of intent to publish/issue/reissue, requests for information, proposers' days) in GrantForward before full grant calls open. Use this whenever the user asks what funding is coming up, wants to monitor agency forecasts or notices of intent, asks about RFIs or proposers' days, or wants to build a 3-to-12-month grant pipeline in a topic or from specific sponsors, even if they never say "pre-solicitation". Resolves sponsors and categories, searches active announcements, vets top items for estimated publication and response dates, and delivers an actionable early-preparation pipeline. For grants already open now use gf-funding-finder; for past funded grants use gf-award-intelligence.
compatibility: Requires the GrantForward (GF) MCP server and the gf_mcp scope, plus gf_pre_solicitations_read; gf_grants_read optionally checks whether an announced call is already open.
metadata:
  publisher: GrantForward
  version: "1.0.0"
  scopes: "gf_mcp gf_pre_solicitations_read"
---

# Funding radar: pre-solicitations and upcoming calls

A pre-solicitation is an early signal — a forecast, a notice of intent (NOI), a request for
information (RFI), or a proposers' day — **not** an open grant. Teams that catch forecasts 3–6
months early have time to assemble partners, gather preliminary data, and respond to RFIs. This
workflow turns GrantForward pre-solicitations into a dated preparation pipeline.

## Ground rules for GrantForward tools

- Tool names may carry a host prefix (for example `mcp__gf__search_pre_solicitations`). Put every
  argument inside the single `inp` object.
- **Stop on missing access.** This workflow needs `search_pre_solicitations` and
  `get_pre_solicitation_detail`, which need `gf_pre_solicitations_read`. If a call answers
  `insufficient_scope: required gf_pre_solicitations_read`, tell the user that their GrantForward
  access does not include pre-solicitation data (`gf_pre_solicitations_read`) and stop. Do not
  substitute other GrantForward tools or answer from memory.
- **Resolve named filters before searching:**
  - Sponsors -> `search_sponsors(query="<distinctive words>")` (pass integer IDs in `sponsors`).
    A sponsor is never a keyword.
  - Fields -> `search_categories(query="...")` (pass exact returned names in `categories`).
- **Critical query trap: never combine `keywords_any` with `sponsors`.** GrantForward ORs
  `keywords_any` with the `sponsors` filter, which returns unrelated announcements from that
  sponsor or unrelated sponsors matching the words. Put the sponsor IDs in `sponsors` and the
  topic terms in `keywords_all` instead.
- **Plain-text keyword rules**: `keywords_all`, `keywords_any` and `keywords_exclude` take plain
  words and `"quoted phrases"` only — **no** `AND`, `OR`, `NOT`, parentheses, or minus signs.
  Words are matched as phrases; longer matches rank higher.
- **Respect limits.** `limit` is at most 20 per page. `offset + limit` cannot exceed 100,000, and
  `total` is capped at 100,000 (report 100,000 as "at least 100,000").
- **An error is not "no announcements".** Report missing OAuth scopes or failed calls plainly and
  stop retrying.
- **Answer only from returned data.** Link every announcement to its returned `url` (the
  GrantForward page — there is no link to the sponsor's original page, and no contact details in
  the record). Say "not stated" instead of guessing dates or amounts.

## 1. Frame the radar

Settle from the request:

- **Topic**: 1–4 core concepts (for `keywords_all`) and any exclusions (`keywords_exclude`).
- **Status**: default to `["Active"]` unless the user asks for expired/past or all announcements.
- **Sponsors or fields**: resolve via `search_sponsors` / `search_categories`.
- **Announcement types** (`types: {"include": [...], "exclude": [...]}`):
  - Forecasts / upcoming calls: `Forecasted`, `Notice of Intent to Publish`,
    `Notice of Intent to Issue`, `Notice of Intent to Reissue`
  - Early engagement: `Request for Information`, `Proposers' Day/Industry Day`
  - Other: `Other`
- **Dates**: convert relative phrases ("next 6 months", "posted this quarter") into `YYYY-MM-DD`
  ranges (`from` / `to`, either end optional):
  - `posting_dates`: when the pre-solicitation was posted.
  - `estimated_publication_dates`: when the full grant call is expected to publish.
- **Budget & source**: `amounts` in USD (estimated total; convert other currencies first);
  `sources` are exact collection site names (e.g. `'grants.gov'`) — only set `sources` if the user
  explicitly names one, because a wrong name returns 0 hits.

## 2. Search and refine

Call `search_pre_solicitations` with `limit: 20`:

- **Default sort** (unset `sort_field`): newest estimated posting date first — best for monitoring
  what was recently announced.
- **Topic relevance**: set `sort_field: "_score"` when searching a broad topic with keywords.
- **Other sorts**: `modified_date`, `title`, `estimated_posting_date` (`sort_direction` defaults
  to `asc` when `sort_field` is set; use `desc` for newest).

Adjusting:

- **Few or no hits**: relax one constraint at a time — use fewer terms in `keywords_all`, drop a
  category or type filter, widen date bounds, or unset `status` to see if announcements recently
  expired — and report what you relaxed.
- **Too many or off-topic hits**: add a distinguishing term to `keywords_all` or `keywords_exclude`,
  switch to `sort_field: "_score"`, or narrow by sponsor/category.

## 3. Vet top announcements

Call `get_pre_solicitation_detail(pre_solicitation_id)` on the top 4–8 relevant announcements to
extract:

- `estimated_publication_date` (may be `YYYY-MM-DD` or sponsor prose like "Spring 2027")
- `response_date` (critical for RFIs and Proposers' Days — action may be needed now)
- `expiry_date` (note: for forecasts, the source's `expiry_date` can be earlier than
  `response_date`; report both as returned)
- `eligibility`, `submission` (how to respond or participate), `matching_requirement`, and
  `description`

If the user also has `gf_grants_read` and an announcement's estimated publication date is near or
in the past, optionally run a quick `search_grants` for the sponsor + title keywords to check
whether the full solicitation has already opened.

## 4. Deliver

Group the pipeline by action horizon, skipping empty groups:

1. **Summary**: total active matches (noting "at least 100,000" if capped), date window, and any
   relaxations.
2. **Action needed soon (RFIs & Proposers' Days)**: items with an upcoming `response_date`.
3. **Upcoming solicitations (Forecasts & NOIs)**:
   `| Announcement | Sponsor | Type | Est. publication | Est. amount | Posting date | Status |`
   Link every title to its GrantForward `url`. Note "not stated" for missing dates or amounts.
4. **Key details & prep notes** (for vetted items): 2–3 lines each on scope, eligibility,
   submission/response instructions, and whether a matching open grant was found.
5. **Caveats**: pre-solicitations are forecasts — dates and funding levels can change or calls may
   never be published; contact details are not stored in GrantForward (point users to the
   GrantForward `url`).
6. **Next steps**: offer to search currently open calls in the same topic with `gf-funding-finder`,
   or inspect prior awards from these sponsors with `gf-award-intelligence`.
