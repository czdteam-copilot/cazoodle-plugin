---
name: gf-grant-fit-check
description: Audit eligibility, scope alignment and go/no-go fit for 1 to 5 specific GrantForward funding opportunities against an applicant's profile, and compare candidate grants side by side. Use this whenever the user pastes grant IDs, titles or GrantForward URLs and asks "am I eligible for this grant", "which of these grants should we apply to", "check eligibility and deadlines", "compare these funding opportunities", or wants a go/no-go screening memo before writing a proposal. Fetches full grant records, screens every eligibility dimension with explicit Met / Risk / Verify statuses, flags limited submissions, and optionally checks precedent awards and sponsor priorities when those scopes are available. For discovering new grants from scratch use gf-funding-finder.
compatibility: Requires the GrantForward (GF) MCP server and the gf_mcp scope, plus gf_grants_read; gf_awards_read and gf_sponsors_read add precedent award and sponsor context when granted.
metadata:
  publisher: GrantForward
  version: "1.0.0"
  scopes: "gf_mcp gf_grants_read"
---

# Grant fit check: eligibility audit and go/no-go comparison

Applying to an ineligible or misaligned solicitation wastes weeks of PI and research-office effort.
A reliable go/no-go check reads the full grant record, tests each eligibility requirement against
the applicant's actual profile, names what is **not stated** in GrantForward so nothing is assumed,
and (when award history is accessible) checks what the sponsor has actually funded.

## Ground rules for GrantForward tools

- Tool names may carry a host prefix (for example `mcp__gf__get_grant_detail`). Put every argument inside the single `inp` object.
- **Stop on missing access.** This workflow needs `get_grant_detail`, which needs
  `gf_grants_read`. If a call answers `insufficient_scope: required gf_grants_read`, tell the user
  that their GrantForward access does not include grant data (`gf_grants_read`) and stop. Do not
  substitute other GrantForward tools or answer from memory.
- **Only public grants are readable.** A `grant_id` outside GrantForward's public index returns
  "not found" in `get_grant_detail`; report that plainly.
- **An error is not a clear signal.** If an optional enrichment tool (`search_awards`,
  `get_sponsor_detail`) is unavailable or denied due to missing OAuth scopes, note that the
  precedent/sponsor check was skipped and complete the eligibility audit from grant records. If a
  call fails, report it and stop retrying.
- **Never guess eligibility.** GrantForward's `eligibility` text is a summary; when a requirement
  (such as citizenship, indirect cost cap, cost-sharing, or PI track) is absent from
  `get_grant_detail`, mark it **Verify on solicitation** rather than "Eligible".
- **Link every record** to its returned GrantForward `url`. Never fabricate or guess URLs.

## 1. Identify the grants and the applicant profile

- **Grants (1–5)**:
  - If the user gave `grant_id` values (or GrantForward URLs containing `grant_id=<id>`), call
    `get_grant_detail(grant_id)` directly.
  - If the user gave titles or sponsor + program names, locate them first with
    `search_grants` (resolve the sponsor via `search_sponsors` if named; leave `status` unset if
    the grant might already be closed so you can confirm its status). Confirm the match before
    auditing.
- **Applicant profile**: extract from the request:
  - Career stage / role (undergraduate, graduate, postdoc, early-career, senior PI, etc.)
  - Organization type (academic institution, non-profit, commercial/small business, government)
  - Applicant location, work location, and citizenship (if relevant)
  - Project summary, target budget (in USD), and timeline

Ask one short question only if the user gave neither a grant nor an applicant context. Otherwise
audit against what is given and mark unknown applicant attributes as **Confirm**.

## 2. Read the full grant records

Call `get_grant_detail(grant_id)` for every grant under review. Extract and verify:

- `status` (`Open`, `Continuous`, `Closed`) and `earliest_submission`
- `amount_info` (award ceiling, total funding, or not stated)
- `is_limited` (limited submission — cap on proposals per institution)
- `all_types` (grant mechanism: Research Project, Fellowship, Training, Equipment, etc.)
- `all_applicant_types` and raw `eligibility` text
- `description`, `categories`, and `sponsors` (with IDs)

## 3. Screen every eligibility dimension

Evaluate each grant on a strict three-state scale:

- **Met**: the grant's returned fields and `eligibility` text explicitly allow the applicant.
- **Risk / Blocker**: a clear conflict or constraint (e.g. `Closed` status, wrong career stage or
  organization type, `is_limited: true` needing internal competition, tight deadline, budget
  mismatch).
- **Verify**: not stated in GrantForward or depends on institutional/sponsor fine print (e.g.
  tenure-track requirement, cost-sharing, letter of intent, geographic or citizenship fine print).

Check these dimensions for every grant:

| Dimension | What to check in `get_grant_detail` |
|---|---|
| Status & timeline | `status` and `earliest_submission`; flag if `Closed`, due within 30 days, or `Continuous` |
| Applicant & org type | `all_applicant_types` and `eligibility` text |
| Career stage & citizenship | `eligibility` text (often omits citizenship when unrestricted or leaves it to the RFA) |
| Scope & mechanism | `description`, `all_types`, `categories` vs the user's project |
| Funding level | `amount_info` vs requested budget |
| Limited submission | `is_limited` — if `true`, flag that internal institutional selection is required before the sponsor deadline |

## 4. Optional precedent and sponsor check

If the caller has `gf_awards_read` or `gf_sponsors_read` (don't fail if they don't — simply skip
and note why):

- **Precedent awards** (`search_awards` with `sponsors=[<sponsor_id>]` and `keywords_all` set to
  2–3 core project terms — never combine `keywords_any` with `sponsors`, because they are ORed):
  check 3–5 recent awards (`sort_field: "start_date"`, `sort_direction: "desc"`) and call
  `get_award_detail` on 1–2 closest hits. This shows typical award sizes, funded topics, and
  whether the sponsor funds similar institutions.
- **Sponsor mission** (`get_sponsor_detail(sponsor_id)`): check whether the sponsor's broader
  mission aligns with the project. (Note: GrantForward has no sponsor contact details.)

## 5. Deliver

### For a single grant

1. **Verdict**: `Go`, `Conditional Go (verify items below)`, or `No-Go`, in 2–3 sentences with the
   decisive reasons.
2. **Eligibility & fit matrix**:
   `| Criterion | Grant requirement (GrantForward) | Applicant | Status |`
3. **Scope & precedent check**: alignment with `description`, plus 1–3 precedent awards (if
   `gf_awards_read` was available) or a one-line note that award history was not checked.
4. **Verify on the official solicitation**: bullet list of every `Verify` item plus a link to the
   GrantForward `url` for the full record and official sponsor link.

### For 2–5 grants (side-by-side comparison)

1. **Recommendation**: which grant(s) to prioritize and in what order, and which to drop.
2. **Comparison table**:
   `| Grant | Sponsor | Status / Deadline | Amount | Limited? | Eligibility | Scope fit | Verdict |`
   Link every grant title to its GrantForward `url`.
3. **Key blockers & verify items**: concise per-grant bullets for every `Risk / Blocker` and
   `Verify` item.
4. **Next steps**: if none fit well, offer to widen the search with `gf-funding-finder`, or scan
   upcoming calls with `gf-funding-radar`.
