---
name: aol-research-landscape
description: Analyze research topic trends and benchmark institutions with the Academic Online (AOL) MCP tools. Use this whenever the user asks which research topics are trending, emerging, growing or fading; how a field has developed over time; which universities lead or are rising in a topic; how their institution compares with peers or named competitors on publications, citation impact or grant funding; who their peer institutions are; or what an institution's research strengths are. Also use it for provost, dean or strategic-planning benchmarking, and for "where is X research strongest" questions, even if the user never says "trend" or "benchmark". Produces a quantified, cited landscape report with momentum signals, size-normalized comparisons and honest caveats.
compatibility: Requires the Academic Online (AOL) MCP server and the aol_mcp scope, plus aol_institutions_read; aol_researchers_read for top researchers; profile_info for 'my institution'.
metadata:
  publisher: Academic Online
  version: "1.1.0"
  scopes: "aol_mcp aol_institutions_read aol_researchers_read profile_info"
---

# Research landscape: topic trends and institution benchmarking

AOL has no single "trending topics" endpoint. Trend and benchmark answers come from combining
several institution-level tools and reading their numbers carefully. This skill covers which
tool gives which signal, call shapes that pass validation, and how to report without overclaiming.

## Ground rules for AOL tools

- Tool names may carry a host prefix (for example `mcp__aol__get_institution_trends`). Put every
  argument inside the single `inp` object. `get_current_user_profile` and
  `get_current_user_affiliations` take `{}`.
- Resolve names to IDs before analysis and reuse the returned `id` values. Institution and unit
  `query` fields take plain names: not Lucene, not topics.
- An error is not an empty result. If `isError` is set, or a payload carries `error` or
  `error_code` (for example `insufficient_scope`), report it and name the missing scope. Then
  continue with what you can still do. A short or empty page with `has_next_page: true` means more
  candidates may exist.
- A `null` metric means unavailable or masked for this caller. Write "n/a", never 0, and don't rank
  on it. Some topic statistics fill missing rows with 0, so treat an isolated 0 as "no measured
  activity", not as proof of absence.
- Link every institution, unit and researcher you name to its returned `academic_online_url` (or
  `institution_academic_online_url` / `unit_academic_online_url`). Never build or guess a URL. With
  no record link, cite [Academic Online Explore](https://academic.online/explore/) as a general
  reference.

## Step 1: Pin down the question

Settle these from the request. Ask only when a wrong guess would waste the whole analysis;
otherwise state your assumption in the report.

- **Topics**: 1-10 concepts. Break a broad area ("AI", "climate") into 3-8 concrete sub-topics,
  because trends live in sub-topics and broad labels average them away.
- **Institutions**: named ones, the caller's own (resolve it with `get_current_user_affiliations`),
  its peers (Step 3), or "whoever leads" (Step 3).
- **Period**: `last_5_years` for "now" or "recently", `last_10_years` for "over the decade", `all`
  for overall strength. When the question is about change, use two periods: the change is the gap
  between them.
- **Lens**: volume (publications), impact (citations, h-index, top-10% papers), funding, growth.
  Always pair totals with a size-normalized version (per faculty or per paper).

## Step 2: Normalize the topics

Call `suggest_related_keywords` with `keywords` set to the user's terms. It returns related concepts
with `researcher_count`. Use the concept names it returns, because they match AOL's glossary. The
counts also give scale: a topic with 40 researchers behaves differently from one with 4,000, and
tiny topics produce noisy trends.

Any `subject_area` input takes exactly one topic, with no commas. To cover several topics, make
separate calls, or use `get_institution_statistics`, which takes up to 10 `keywords` at once.

**If the user wants you to discover the trending topics** ("what's hot in materials science?"),
build a candidate list first. Take the `top_ranking_keywords` from `get_institution_top_keywords`
for 3-5 leading institutions, or from `get_unit_top_keywords` for leading departments found with
`search_units`. Add `suggest_related_keywords` on a few seed terms. Then score the candidates for
momentum (Step 4) and report the ones that are actually accelerating.

## Step 3: Resolve the institutions

- **Named**: `suggest_institution_names` returns up to 10 matches.
  `search_institutions(query=[names], states, classifications, school_types)` also works.
- **Peers**: call `get_institution_peers` with `institution_id`, `page_size` of at least 5, and
  optional `subject_area`, `states` and `sort_by: "peer_score"`. Report `peer_score` with its
  components (`research_overlap`, `profile_similarity`, `school_type_match`, `location_match`,
  `control_match`), so the user can see *why* these institutions count as peers.
- **Topic leaders**: call `get_institution_analysis` with `subject_area` and `year_range`. Set
  `sort_by` to `total_pubs`, `h_index`, `total_citations` or `pct_top10_cited`, and omit
  `institution_ids` to scan all candidates. A call accepts at most 20 IDs.
- `explore_institutions` returns a random sample. Never present it as a census or a ranking.

## Step 4: Measure momentum

Use at least two independent signals. Each one fails in a different way, so agreement between them
is what makes a trend claim credible.

| Signal | Call | How to read it |
|---|---|---|
| Annual series | `get_institution_trends`: `institution_ids` (1-20), one `subject_area`, `metric: "total_pubs"` (or `total_citations`, ...), `year_range: "all"` | Year-by-year output per institution |
| Growth ranking | `get_institution_analysis`: `subject_area`, `sort_by: "pub_cagr"` or `"recent_5yr_share"` | Who is accelerating in the topic |
| Recent vs all-time | `get_institution_statistics` with `time_filter: "last_5_years"`, then again with `"all"` | recent share = last-5-year count ÷ all-time count |
| Current emphasis | `get_institution_top_keywords`, `get_unit_top_keywords`, `search_units(keywords, keyword_time_filter: "recent")` | What a place works on now |
| Who drives it | `rank_researchers(institution_id or unit_id, subject_area, year_range: "last_5_years")` | Researchers leading the topic recently, by topic h-index |

Computing growth correctly:

- **Use complete years only.** Drop the current calendar year, which is partial, and every year
  whose `is_forecast` flag is true. Otherwise CAGR looks artificially low or negative. Show the
  partial and forecast years separately, labeled.
- If you can run Python, use the bundled script rather than writing your own:
  1. Write the `get_institution_trends` result, exactly as returned, to `trends.json` with your
     file-writing tool.
  2. Run one plain command: `python3 <skill-dir>/scripts/trend_metrics.py trends.json`, where
     `<skill-dir>` is this skill's base directory. Add `--current-year YYYY` if the system date
     might be wrong.

  Don't pass the data through a heredoc, `python -c` or `echo`: restricted shells often refuse
  those. The script applies the rules above and prints a markdown table with CAGR, the last-3 vs
  prior-3 year change, and peak year. If the command is refused, compute by hand: CAGR =
  (last / first)^(1/(years-1)) − 1 over complete years, and say when yearly counts are under about
  20, because small counts are noisy.
- **Recent share**: if output were spread evenly over about 20 years, 5 years would hold about 25%.
  Shares well above that indicate a young or accelerating topic. Compare topics with each other
  rather than against a fixed cut-off.
- A topic growing at most institutions is a field-level trend. Growth concentrated in one or two
  institutions is an institutional bet. Say which one you see.

## Step 5: Benchmark institutions

Choose the tool by the question:

- **`compare_institutions`**: 2-20 `institution_ids` on standard indicators, with `year_range`, an
  optional single `research_areas` topic, `order_by` and `order`. **Only 8 indicators pass
  validation**: `total_publications`, `publications_per_faculty`, `total_citations`,
  `citation_per_faculty`, `citation_per_paper`, `h_index`, `total_grant_funding`,
  `grant_funding_per_faculty`. The same 8 are the only valid `order_by` values. The schema enum
  lists others, such as `publications_growth_rate`, `papers_in_top_10_percent` and
  `international_collaborations`, but the server rejects them. Get those from
  `get_institution_analysis` instead.
- **`get_institution_statistics`**: topic-specific metrics for up to 20 institutions × 10 topics.
- **`get_institution_analysis` with `institution_ids`**: the richest metric set, including
  `h5_index`, `i10_index`, `pct_top10_cited`, `pct_top1_cited`, `int_collab`, `pub_cagr`,
  `recent_5yr_share`, `faculty_count`, `active_researchers` and `total_grant_amount`. Use it for
  quality, growth or collaboration questions. Results come back as institution cards carrying
  these metrics.
- **`get_institution_trends`**: annual series. Valid `metric` values are `total_pubs`,
  `pubs_per_faculty`, `total_citations`, `citations_per_faculty`, `citations_per_paper`,
  `total_grant`, `total_grant_amount` and `grant_amount_per_faculty`.
- **`get_institution_profile`** and **`get_institution_top_keywords`**: context and research
  strengths.

Size matters. A large institution wins every total, so put a normalized metric (per faculty, per
paper) beside each total and report `faculty_count` when available. Where a metric is null for one
institution, compare the others on it and say who is missing.

## Step 6: Write the report

Use this structure, and skip any section that doesn't apply:

1. **Bottom line**: 2-4 sentences that answer the question directly.
2. **Scope and method**: topics as normalized, institutions, periods, tools used, assumptions.
   When the institutions are peers from `get_institution_peers`, say in one sentence what the peer
   score combines (research overlap, profile similarity, and school type, location and control
   matches), so a reader can judge whether the peer set is fair.
3. **Findings**: compact tables sorted by the metric that matters, with units and "n/a" for null
   values.
4. **Trend view**: a chart if the host can render one. Otherwise a year × institution table, with
   the partial year and forecast years labeled.
5. **Interpretation**: what is growing, where, and who drives it; strengths and gaps relative to
   peers.
6. **Caveats**: only the ones that apply (see below).
7. **Sources**: an AOL link for every institution, unit and researcher named.

Caveats worth stating when relevant:

- Small counts: a series of a few papers a year can double on noise alone. Say so whenever yearly
  counts are under about 20, and don't call such a topic "booming" or "collapsing".

- The current year is partial, and forecast years are model output, not data.
- Topic statistics use AOL's normalized concept, which may be broader or narrower than the user's
  phrase. Name the concept you used.
- Metric time windows are defined upstream and may differ between endpoints. Faculty counts and
  some productivity metrics are all-time.
- Some metrics can be masked for the caller's role. Masked metrics appear as null.
- AOL benchmarks the institutions it profiles, which are US institutions. Foreign organizations
  mostly appear as collaboration partners (see the `aol-international-networks` skill).

## Common mistakes

- Ranking on totals alone and calling the biggest institution "the leader" in impact.
- Growth figures that include the partial current year or forecast years.
- Passing unsupported indicators to `compare_institutions`, or putting two topics in one
  `subject_area`.
- Calling a topic "declining" because one institution dipped; check several institutions first.
- Treating a suggestion, a sample (`explore_institutions`) or a zero as a measured fact.
