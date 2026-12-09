---
name: aol-expert-finder
description: Find qualified academic experts on a research topic in Academic Online (AOL) researcher records, for a specific purpose. Purposes include peer reviewers and review panels, external evaluators, tenure, promotion or thesis committee members, keynote speakers, advisory boards, consultants, and faculty hiring candidates or rising stars. Includes co-authorship conflict-of-interest screening and balance across institutions and career stages. Use this whenever the user asks who the experts or leading researchers on something are; needs reviewers, panelists, referees, external evaluators, speakers or candidates; wants the top people in a field, institution or department; or needs to check whether candidates have co-authored with someone, even if they never say "expert". Not for legal expert witnesses or non-academic specialists.
compatibility: Requires the Academic Online (AOL) MCP server and the aol_mcp scope, plus aol_researchers_read.
metadata:
  publisher: Academic Online
  version: "1.1.0"
  scopes: "aol_mcp aol_researchers_read"
---

# Expert finder

"Expert" means different things depending on the purpose. A reviewer needs deep, current topical
expertise and independence from the people being reviewed. A keynote needs visibility. A hiring
shortlist needs trajectory. Start from the purpose, search precisely, verify depth, then screen.

## Ground rules for AOL tools

- Tool names may carry a host prefix (for example `mcp__aol__search_researchers`). Put every
  argument inside the single `inp` object.
- Reuse returned researcher `id` values. Resolve named people (such as conflicted authors) with
  `suggest_researcher_names` and disambiguate them by institution.
- An error is not an empty result. If `isError` is set or the payload carries `error` or
  `error_code`, report it and name any missing scope. A short or empty page with
  `has_next_page: true` means more candidates may exist.
- A `null` metric is unavailable or masked. Write "n/a", and never treat it as low impact.
- Link each researcher to their `academic_online_url`. Never build or guess URLs.
- AOL doesn't know availability or willingness. Present everyone as a candidate to invite, not a
  confirmed participant.
- AOL can lag job moves. If the host has web search, confirm the current position of anyone you
  shortlist. If it doesn't, say that positions come from AOL.

## 1. Let the purpose drive the criteria

| Purpose | Prioritize | Must check |
|---|---|---|
| Peer reviewer, review panel, external evaluator | Deep current topical expertise (several relevant papers in the last 5 years); independence | Conflicts of interest (Step 5); spread across institutions |
| Tenure, promotion or thesis committee (external) | Seniority (rank at or above the candidate's), topical fit | Conflicts with the candidate and their advisor |
| Keynote or plenary speaker | Visibility, honors, communication record, seniority | Region or travel when the event is regional |
| Advisory board | Breadth, seniority, mix of perspectives | Institutional and disciplinary mix |
| Hiring, rising stars | Early or mid career (`seniorities` 0-1), strong recent trajectory | Recent topic-specific output, not lifetime totals |
| Consultant or industry advisor | Applied work, grants | Conflicts as for reviewers when relevant |

Settle these from the request: topic (as precise as possible), how many people, purpose,
conflicted parties (for reviews: the authors or PIs and their institutions), conflict window,
geography and career stage.

Defaults for the conflict window: 48 months for co-authorship, a common standard (NSF, for
example, uses it). Journals often use 3-5 years. State the window used, and tell the user to
confirm it against their sponsor's or journal's policy.

## 2. Build a precise topic query

- Call `suggest_related_keywords(keywords=[...])` to learn the concept names AOL uses, and to spot
  variants worth adding.
- Use a `keyword_query` for structured topics:
  - `must` for the core concept
  - `should` for variants and sub-areas
  - `must_not` for adjacent fields that pollute results

  Example: `{"must": [{"query": "solid-state electrolytes"}], "should": [{"query": "sulfide electrolytes"}, {"query": "garnet oxide"}], "must_not": [{"query": "fuel cells"}]}`
- Use a Lucene `query` for field-scoped criteria, for example `honor_award:(Fellow)`,
  `honor_award:("CAREER")`, `position:Professor`, or `department:("Materials Science")`. Operators
  must be uppercase, and phrases need quotes. Check complex expressions with
  `validate_search_query` first.
- Given a manuscript or proposal abstract, pass it as `project_abstracts=["..."]` and inspect
  `extracted_keywords`.

## 3. Search and rank

- `search_researchers` with the query, `page_size` 30-50, and `order_by: "relevance"`. Use
  `"h_index"` only when the user explicitly wants the most established or most cited.
- Filters: `positions`, `seniorities` (bucket 0 = 1-10 years, 1 = 10-20, 2 = 20-30, ...),
  `states`, `cities` (the institution's city), `institution_id` and `exclude_institution_ids`.
- For the top people at one institution or department, use
  `rank_researchers(institution_id or unit_id, subject_area or subject_areas, year_range)`. It ranks
  by **topic** h-index in the period, which tracks topical expertise better than a lifetime
  h-index. Pass exactly one of `subject_area` or `subject_areas`.
- Prefer candidates whose `match_keywords` and `matched_fields` hit their keywords or research
  interests over those matched only in biography text.

## 4. Verify depth (top ~10-15)

- `get_researcher_profile`:
  - `research_keywords` shows the share of the person's output on the topic, and the topic
    h-index.
  - Position and seniority.
  - Biographies can be machine-generated, so don't quote them as the person's own words.
- `get_researcher_publications` with `page_size` 10: for reviewers, require at least 2 relevant
  papers in the last 5 years, and note one title and year as evidence.
- `get_researcher_experience(section: "honor_award")` for speakers and boards: fellowships, major
  awards.

## 5. Screen for conflicts of interest (reviews, evaluations, committees)

For each conflicted party P (an author, PI or candidate) that you can resolve to an AOL ID:

1. **Co-authorship**: call `get_researcher_collaborators` for P with `verified_only: true`,
   `year_start` and `year_end` covering the window (for 48 months ending this year, from the
   current year minus 4 through the current year; the years must be given as a pair) and
   `page_size: 100`. Follow `has_next_page`. Any candidate in that set has a conflict. Record
   `num_pubs`.
2. **Same institution**: a candidate at P's institution, or at the submitting institution, is
   conflicted. Compare institution IDs, not names.
3. **Older ties**: if useful, call once more without the years to show co-authorship outside the
   window as "past co-author (outside window)". That is not a conflict, but worth disclosing.

Give every candidate a status:

- **Clear**: no AOL-visible conflict.
- **Conflict**: the reason, with joint-paper count and years.
- **Check manually**: what can't be seen in AOL.

Say plainly what AOL *can't* see: advisor and advisee relationships, co-applications on grants,
personal or financial ties, and co-authorships AOL hasn't linked. `verified_only` relates to
publication links, not identity. If a conflicted party can't be resolved in AOL, say that
co-authorship screening against them wasn't possible.

## 6. Balance the slate

- Usually no more than one person per institution, unless the user allows more.
- Mix career stages on panels and boards.
- Note geography, and keep the shortlist inside any regional constraint.
- Keep 2-3 alternates, because invitations get declined.

## 7. Report

```
## Recommended <reviewers | speakers | ...>
| # | Expert | Institution · position | Expertise evidence | COI status | Contact |
|---|--------|-----------------------|--------------------|------------|---------|
(Contact = "email in AOL" or "not in AOL", never a guessed address)

### Alternates
### Excluded for conflicts   (who, why, evidence)
### How I searched            (query, filters, purpose criteria)
### Screening method          (window, parties screened, what AOL cannot see)
### Caveats                   (availability unknown; positions per AOL; masked metrics)
```

Link every name. Offer to draft invitations with the `aol-research-outreach` skill. Don't contact
anyone without the user's approval of the exact message.
