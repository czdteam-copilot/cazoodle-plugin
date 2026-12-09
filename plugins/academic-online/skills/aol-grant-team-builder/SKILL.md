---
name: aol-grant-team-builder
description: Assemble a research team for a grant or funding opportunity with the Academic Online (AOL) MCP tools, and match lists of funding opportunities to researchers. Use this whenever the user wants to put together a proposal team; find co-PIs, co-investigators or senior personnel; staff the expertise a solicitation requires; decide who at their institution should apply for a call; or route a batch of funding opportunities (NSF, NIH, DOE, foundations) to the right faculty. Use it even if the user only pastes a solicitation or asks "who should be on this proposal". It turns the opportunity into expertise roles, searches inside and outside the institution, vets candidates on recent work and funding, checks team cohesion, and delivers a role coverage matrix with primary and backup picks. Invitation emails go through aol-research-outreach, and nothing is sent without explicit approval.
compatibility: Requires the Academic Online (AOL) MCP server and the aol_mcp scope, plus aol_researchers_read; profile_info for 'my institution'.
metadata:
  publisher: Academic Online
  version: "1.1.0"
  scopes: "aol_mcp aol_researchers_read profile_info"
---

# Grant team builder

Reviewers judge a team on three questions. Does every aim have a credible owner? Have these people
worked together? Can this team deliver? Build the team the same way: from the opportunity's
requirements to roles, and from roles to candidates backed by evidence.

## Ground rules for AOL tools

- Tool names may carry a host prefix (for example `mcp__aol__recommend_researchers_to_grants`).
  Put every argument inside the single `inp` object. `get_current_user_profile` and
  `get_current_user_affiliations` take `{}`.
- Reuse returned IDs, and resolve names with `suggest_researcher_names` or `search_researchers`
  before reading records.
- An error is not "no matches". Before using a result, check `isError` and any payload `error` or
  `error_code`. Report denials and failures plainly, and name any missing scope.
- A `null` metric is unavailable or masked. Write "n/a", and never read it as weak.
- Link every person named to their `academic_online_url`. Never build or guess URLs.
- A search hit or recommendation shows topical fit only. It says nothing about availability,
  eligibility or interest, so present candidates as leads to confirm.

## Pick the mode

- **One opportunity, build a team**: follow Steps 1-7.
- **Many opportunities** (a funding newsletter, a list of calls), deciding who should hear about
  each: go to [Batch matching](#batch-matching).

## 1. Capture the opportunity

Pull these from the user's text, the solicitation, or a URL if the host can read web pages:

- sponsor and program
- deadline and funding level
- team rules: PI eligibility, limits on senior personnel, multi-institution requirements, and
  required roles such as an evaluator, a community partner or an industry partner
- review criteria
- the project idea or aims

Ask only for what blocks the search, usually the project focus and whether external members are
allowed. Assume the rest and state the assumptions.

## 2. Turn requirements into roles

Write a role table before searching:

| Role | Why the proposal needs it | Search concepts (2-5) | Must-haves | Internal / external |
|---|---|---|---|---|

Typically 3-6 roles. Include the PI: read their profile with `get_current_user_profile` (or
`get_researcher_profile` for a named PI) and don't recruit for expertise the PI already covers.
Search concepts should be specific: "clinical decision support" and "EHR phenotyping" find better
people than "health".

## 3. Search per role, through several channels

| Channel | Call | Notes |
|---|---|---|
| Whole-project fit | `search_researchers(project_abstracts=["<project summary>"])` | Check `extracted_keywords` to see what it understood. |
| Per role | `search_researchers(keyword_query={"must": [...], "should": [...]}, institution_id=<own>)`, or `exclude_institution_ids=[<own>]` for external roles | Add `positions`, `seniorities` and `states` as the rules require. `page_size` 20-30. |
| Strongest internal people per topic | `rank_researchers(institution_id or unit_id, subject_area or subject_areas, year_range: "last_5_years", top_k: 5-10)` | Needs an explicit scope: take it from `get_current_user_affiliations`, and ask which one if several fit. Pass exactly one of `subject_area` or `subject_areas`. |
| Opportunity-level match | `recommend_researchers_to_grants(grants=[{"id": "opp-1", "title": "...", "keywords": [4-8 specific concepts]}], top_k: 10)` | Returns inside (the caller's institution) and outside shortlists. |

How to read `recommend_researchers_to_grants`:

- `score` is the **number of the grant's keywords a researcher matches**. It is not a quality
  score, so report it as "matched 4 of 6 topics".
- More specific keywords give more discriminating results.
- `threshold` sets a minimum keyword h-index, which favors established expertise.

Merge the candidates for each role by `id`.

## 4. Vet the candidates

For the top 2-4 candidates per role:

- `get_researcher_profile`: position, department and `research_keywords`.
- `get_researcher_publications` with `page_size` 5-10: recent work that matches the role. Record
  one concrete title and year.
- `get_researcher_grants`: prior awards from the **same sponsor** are a strong plus. Several large
  active awards can mean limited capacity; flag that, but don't assume it.
- `get_researcher_experience(section: "honor_award")` when distinctions matter, for example career
  awards for early-career co-PIs.

PI and co-PI eligibility depends on institutional policy. Flag the position (for example
"Assistant Professor (tenure-track?)") for the user to confirm instead of deciding it.

## 5. Check team cohesion

Prior joint work strengthens a proposal. Call `get_researcher_collaborators` for the PI with
`page_size: 50`. If the core team is small, do the same for each core member. Then note existing
co-authorships among the proposed members: "has published with the PI (N joint papers)" versus
"new collaboration". Some new ties are fine; a team of strangers is a weakness worth naming.

## 6. Compose the team

Pick a primary and a backup for each role, and balance:

- coverage of every role without duplicating expertise
- career stages (senior credibility plus early-career investigators)
- the internal/external mix the user or sponsor wants
- disciplinary breadth where the call asks for convergence

Stay within the sponsor's size limits.

## 7. Deliver

1. **Team at a glance**: `Role | Primary | Backup | Key evidence | Internal/External | Cohesion`.
2. **Coverage matrix**: roles × members, with ● for primary coverage and ○ for secondary.
3. **Member rationales**: 2-3 lines each with concrete evidence (a paper or grant, with year) and
   the AOL link.
4. **Gaps and risks**: uncovered expertise, eligibility questions, capacity flags, and missing
   email addresses.
5. **Next steps**: confirm interest, then outreach.

If the user asked for invitation emails, follow the `aol-research-outreach` skill. If it isn't
available:

- Write each email from verified facts only.
- Use addresses exactly as AOL returns them, and mark missing ones as missing; never guess them.
- Present the drafts for approval.
- **Don't send or schedule anything until the user approves the exact recipients and text.**

## Batch matching

1. Normalize each opportunity to an `id`, a `title`, and 4-8 specific `keywords` taken from the call
   text. Avoid generic words such as "research" or "innovation".
2. Call `recommend_researchers_to_grants` with at most 20 grants per call; split longer lists. Use
   `top_k` 5-10, an optional `threshold`, and `exclude_institution_ids` to keep institutions out of
   the outside lists.
3. Read the output.
   - `grant_matches` is keyed by the grant `id`. **Inside** means the caller's institution, and
     **outside** means everyone else.
   - If the caller has no institution context, inside lists can be empty; say so.
   - If the payload has `error`, report it as a failure, not as "no matches".
   - If the call fails, say so in the reply and fall back to `search_researchers` (or
     `rank_researchers`) per opportunity with the same keywords, filtered to the caller's
     institution. Label the routing as a fallback: there are no "matched N of M" counts.
4. Spot-check the top 1-3 matches per opportunity with `get_researcher_profile` and drop false
   positives: a keyword match on a peripheral topic is not a focus.
5. Deliver a routing table. Put one line above it on how to read the numbers: "matched N of M"
   counts the opportunity's keywords found in a researcher's AOL topics; it is not a quality
   rating. Follow the table with short notes on weak or empty matches:

   `Opportunity | Deadline | Best internal matches (matched/total keywords) | Suggested lead | External partners (if relevant) | Notes`
