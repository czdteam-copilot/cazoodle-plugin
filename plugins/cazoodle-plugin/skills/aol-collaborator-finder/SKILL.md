---
name: aol-collaborator-finder
description: Find potential research collaborators with the Academic Online (AOL) MCP tools for the user ("me", "my lab"), a named researcher, or a department. Use this whenever someone wants collaborators, co-authors or partners for a project or paper, people with complementary expertise, researchers at another university to team up with, or a warm introduction path to someone, even if they never say "collaborator". It separates existing co-authors from new candidates, combines AOL network suggestions with topic and project search, vets candidates on recent work, and returns a ranked, evidence-backed shortlist with mutual connections. For a full grant team use aol-grant-team-builder; for writing to the candidates use aol-research-outreach.
compatibility: Requires the Academic Online (AOL) MCP server and the aol_mcp scope, plus aol_researchers_read; aol_units_read for departments; profile_info for 'me'.
metadata:
  publisher: Academic Online
  version: "1.1.0"
  scopes: "aol_mcp aol_researchers_read aol_units_read profile_info"
---

# Collaborator finder

Good collaborator recommendations are **specific** (why this person, for this project),
**honest** (a suggestion says nothing about interest or availability) and **actionable** (who
can introduce you). AOL offers three different signals: existing co-authorship, network-based
suggestions and topic similarity. The best shortlists combine all three.

## Ground rules for AOL tools

- Tool names may carry a host prefix (for example `mcp__aol__search_researchers`). Put every
  argument inside the single `inp` object. `get_current_user_profile` and
  `get_current_user_affiliations` take `{}`.
- Resolve people to researcher IDs and reuse the returned `id`. Never pass a name where an ID is
  expected.
- An error is not an empty result. If `isError` is set or the payload carries `error` or
  `error_code`, report it and name any missing scope. A short or empty page with
  `has_next_page: true` means more candidates may exist.
- If a tool fails (for example `suggest_researcher_collaborators` is unavailable), tell the user
  which tool failed and with what error. Then still deliver: build the candidate list another way
  (`search_researchers` on the focal topics, the collaboration graph for warm paths), and say which
  signals are missing as a result, such as network suggestion scores.
- A `null` metric is unavailable or masked. Write "n/a". The h-index is hidden for low-h profiles
  and for some caller roles, so never treat a missing value as low impact.
- Link each researcher you name to their `academic_online_url`. Never build or guess a URL.
- Existing collaborators, similar researchers and suggested partners are different things. A
  `suggestion_score` is a network signal, not evidence of willingness.
- AOL can lag job moves. If the host has web search, confirm the current position of anyone you
  recommend contacting. If it doesn't, say the details come from AOL only.

## 1. Identify the focal person and the goal

- **The user**: call `get_current_user_profile` with `{}`. If `profile_linked` is false, ask who the
  focal researcher is, or continue with topic search only and say that network signals are
  unavailable.
- **A named researcher**: use `suggest_researcher_names` or `search_researchers(names=[...])`.
  Disambiguate with institution and department. If two plausible people share a name and nothing
  in the request decides it, ask.
- Read the focal profile with `get_researcher_profile`. Its `keywords` and `research_keywords`
  (with share of output and topic h-index) describe what the focal already covers.
- **The goal**:
  - Topic or project description.
  - Similar expertise (same methods) or **complementary** expertise (fills a gap, such as data
    access or a domain the focal lacks). Complementary is usually what people need when they
    describe a project, and similar is what they need for a co-author on the same problem.
  - Scope: same institution, external, a region, or anywhere.
  - Career stage, and how many candidates.

  If any of these are unstated, default to a mix of complementary and similar, all institutions,
  and a final shortlist of 5-8, and say so.

## 2. Map the existing network first

Call `get_researcher_collaborators` with `researcher_id`, `verified_only: true` and
`page_size: 50`. It returns co-authors with `num_pubs` (joint papers) and `common_keywords`. Use it
to:

- **remove existing co-authors from the "new" list**. List the ones relevant to the topic
  separately, as people to re-engage.
- **find introduction paths** in Step 5. These co-authors are the bridges.

To focus on active ties, add `year_start` and `year_end`. They must be given as a pair.

## 3. Generate candidates from several channels

Run the channels that fit the goal. Then merge by researcher `id`, drop the focal person, and tag
each candidate with the channels that found it. A candidate surfaced by two independent channels
is a strong lead.

| Channel | Call | Good for |
|---|---|---|
| Network suggestions | `suggest_researcher_collaborators(researcher_id, keywords=[topic terms], exclude_institution_id=<own institution>)` when partners must be external | People near the focal's network, with `suggestion_score`, `potential_collab_topics` and `common_keywords`. US researchers only. |
| Project fit | `search_researchers(project_abstracts=["<1-2 paragraph project description>"], exclude_institution_ids=[...])` | Extracts concepts from the description. Check `extracted_keywords` to confirm the search understood the project. |
| Gap topics | `search_researchers(keyword_query={"must": [...], "should": [...]}, ...)` for each topic the project needs but the focal lacks | Complementary expertise |
| Similar profile | `search_researchers(seed_profile_ids=["<focal id>"])` | Peers working on the same problems. Similar, not complementary. |
| Department-level | `suggest_unit_collaborators(unit_id, mode: "external")`, then `get_unit_faculty` | When the user is thinking about a department partnership |

Useful `search_researchers` filters: `exclude_institution_ids`, `institution_id`, `states`,
`cities`, `positions` and `seniorities` (bucket 0 = 1-10 years, 1 = 10-20, and so on).
`page_size` 20-30 is usually enough.

## 4. Vet the top candidates (8-12)

For each candidate:

- `get_researcher_profile`: position, institution, `research_keywords`, and email availability
  for any later outreach.
- `get_researcher_publications` with `page_size` 5-10: look for recent, relevant papers. Note one
  concrete title and year per candidate, because it becomes the "why" in the report and the hook
  in any email.
- `get_researcher_grants` when funding history matters.

Drop or demote candidates whose relevant work is older than about 8 years, unless the user wants
senior advisors. A high `suggestion_score` on an inactive profile is a common false positive.

## 5. Find warm introduction paths

For the top 5 candidates, call `get_researcher_collaborators` for the candidate and intersect the
result with the focal's collaborator IDs from Step 2. A shared co-author is the best route to an
introduction: name them and say how many joint papers they have with each side.

For a broader picture, `get_collaboration_graph` with `entity_type: "researcher"`, the focal as
`entity_id` and `max_nodes` up to 50 shows second-degree ties. Its edge weights are all-time.

## 6. Rank transparently

Give each candidate a short rationale across these dimensions instead of a single opaque score:

- **Fit**: matched topics and one specific recent paper or grant.
- **Complementarity**: the gap they fill for this project.
- **Activity**: recent relevant output.
- **Proximity**: a mutual co-author, a network suggestion, or none.
- **Practicalities**: institution, location and career stage, against the user's constraints.

Don't rank on h-index. It is not topic-specific, it is masked for some callers and profiles, and it
says nothing about fit. Mention it only as context when it is visible.

## 7. Report

```
## Top candidates
| # | Researcher | Institution · position | Why a fit (evidence) | Connection | Found via |
|---|------------|------------------------|----------------------|------------|-----------|

### 1. <Name, linked to academic_online_url>
- Fit: <topics + one concrete recent paper/grant with year>
- Brings: <the gap they fill>
- Introduction path: <shared co-author and joint-paper counts, or "no mutual co-authors in AOL">
- Possible angle: <one sentence on what you could do together>

## Existing collaborators worth re-engaging   (only if relevant)
## How I searched   (channels, filters, assumptions)
## Caveats          (suggestions ≠ interest; AOL data may lag moves; masked metrics)
## Next steps       (offer introduction emails via aol-research-outreach, or a team via aol-grant-team-builder)
```

Don't contact anyone yourself. If the user wants to reach out, hand off to the
`aol-research-outreach` workflow, which drafts messages for approval.
