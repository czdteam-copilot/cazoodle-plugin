---
name: aol-international-networks
description: Map and analyze international research collaboration networks with the Academic Online (AOL) MCP tools for an institution, a department, center or institute, or a researcher. Covers partner countries, foreign partner organizations, the researchers and units behind each tie, and the key connections. Use this whenever the user asks about international collaborations, global or strategic partnerships, co-authorship with a country, partner universities abroad, dependence on a single partner, bridge or broker researchers, or wants a map or diagram of a collaboration network, even if they never say "network". It produces country and partner rankings, momentum (recent vs all-time), concentration and dependency analysis, key connectors, and a network view with the key connections highlighted, all cited to AOL.
compatibility: Requires the Academic Online (AOL) MCP server and the aol_mcp scope, plus aol_institutions_read, aol_units_read and aol_researchers_read.
metadata:
  publisher: Academic Online
  version: "1.1.0"
  scopes: "aol_mcp aol_institutions_read aol_units_read aol_researchers_read"
---

# International collaboration networks

The useful answer is rarely "we work with 40 countries". It is: which ties matter, who carries
them, whether they are growing or fading, and where the organization depends on one partner or
one person. This skill gets there in four layers: countries, partner organizations, people, and
network structure.

## Ground rules for AOL tools

- Tool names may carry a host prefix (for example `mcp__aol__get_collaboration_graph`). Put every
  argument inside the single `inp` object. `get_current_user_affiliations` takes `{}`.
- Resolve the focal entity to an ID first and reuse it. Unit and institution `query` fields are
  plain names. Country codes are ISO codes (`DE`, `GB`, `CA`, `CN`, `JP`, ...).
- An error is not an empty network. If `isError` is set or the payload carries `error` or
  `error_code`, report it. Evidence flags such as `include_researchers` need the matching extra
  scope: `aol_researchers_read` for researchers, `aol_units_read` for units. If one is denied, say
  which scope is missing and continue without that evidence.
- A `null` metric is unavailable or masked. Write "n/a", not 0.
- Link AOL entities to their returned `academic_online_url`. Many foreign partners are external
  (`is_external: true`) and have no AOL page. Name them without a link, and never invent one.
- Edge weights in `get_collaboration_graph`, and unit researcher evidence, are **all-time** even
  when you request a shorter period. For rankings, report the returned `effective_time_filter`.

## 1. Frame the question

- **Focal entity**:
  - an institution: "our university". Resolve it with `get_current_user_affiliations` or
    `suggest_institution_names`.
  - a unit: a department, center or institute. Resolve it with `search_units(query=["<name>"])` or
    `suggest_unit_names`.
  - a researcher: resolve with `suggest_researcher_names`.
- **Period**: unless told otherwise, compare `all` with `last_5_years`, because momentum is what
  separates live partnerships from historical ones. Use `last_10_years` when the user asks about
  "the last decade".
- **Focus**: particular countries, and topics (`keywords`).

## 2. Country overview

| Focal | Call | Returns |
|---|---|---|
| Institution | `get_institution_collaboration_countries(institution_id, time_filter, keywords)` | Per-country metrics (joint publications, citations, `common_keywords`) |
| Unit | `get_unit_international_collaborations(unit_id, time_filter)` | `countries` summaries, plus a page of partners in `results` |
| Researcher | `get_researcher_international_collaborations(researcher_id, countries, time_filter)` | `countries` summaries, plus paged foreign partners |

Call once per period, `all` and then `last_5_years`, to get momentum.

## 3. Partner organizations in the key countries

For the top 3-5 countries, and any the user named:

- **Institution focal**: `get_institution_collaborators` with `geography: "international"`,
  `country_code`, `time_filter`, `include_researchers: true` and `include_units: true`.
  - These "international detail" options only validate when everything else stays at its default:
    `sort_by: "joint_pubs"`, `sort_order: "desc"`, `keywords_operator: "or"`, and no
    `publication_year_start`, `publication_year_end` or `search_term`.
  - To sort by `citations` or `fwci` or filter by exact years, use the standard list instead:
    `geography: "international"` without `country_code`, `time_filter` or `include_*`.
  - Evidence is capped at 20 researchers or units per partner, and `evidence_truncated: true` means
    more exist.
- **Unit focal**: `get_unit_international_collaborations` with `unit_id`, `country_code` and
  `include_researchers: true`. Researcher evidence requires `country_code` and is all-time.
- **Researcher focal**: the partner records from Step 2, filtered with `countries=[...]`.

## 4. Identify the key connections

Work these out explicitly; they are the heart of the report.

- **Strongest ties**: partners ranked by joint publications. Check impact (citations, `fwci`) so a
  high-volume, low-impact tie isn't mistaken for a strategic one.
- **Key connectors**: the researchers or units that carry the most joint work with a country or
  partner. The evidence lists show *who* is involved, not *how much*, so quantify it:
  - For each likely connector, call `get_researcher_international_collaborations` with
    `researcher_id`, `countries: ["<ISO code>"]` and the same `time_filter` as the partner figures.
  - Compare their joint papers with a partner to the focal entity's total with that partner, for
    example "Oliver Grant: 300 of Rheinland's 470 joint papers (64%)". A researcher's record can
    include papers from earlier affiliations, so present the share as approximate.
  - When the user asks who carries the most international work overall, rank the connectors by
    their summed joint papers across partners.
  - **Flag single-person dependencies**: one researcher behind most of a country's ties is both
    an asset and a risk, because the tie leaves when that person retires or moves.
- **Brokers**: nodes that bridge otherwise separate clusters. Get the network with
  `get_collaboration_graph`, using `entity_type` and `entity_id`, `max_nodes` up to 100 (50 for
  units), and `max_edges` large enough, such as 300.
  - If you can run Python, use the bundled script: write the graph result, exactly as returned,
    to `graph.json` with your file-writing tool, then run one plain command:
    `python3 <skill-dir>/scripts/network_metrics.py graph.json` (`<skill-dir>` is this skill's base
    directory). Don't pass the data through a heredoc, `python -c` or `echo`: restricted shells
    often refuse those. The script reports weighted degree, betweenness, edges whose removal splits
    the network, and a Mermaid diagram with the top nodes highlighted.
  - Otherwise rank nodes by the sum of their edge weights, and look for nodes that are the only
    link between groups.
- **Concentration**: the share of international joint publications held by the top country, and by
  the top 3 partners. Use this rule of thumb: above about 30% for one partner is a dependency worth
  stating. Also report the count of distinct countries.
- **Momentum**: recent share = last-5-year count ÷ all-time count, per country or partner. Compare
  ties with each other, and remember that the current year is partial.
- **What each tie is about**: `common_keywords` for each country or partner.

## 5. Context and opportunities (optional, when useful)

- **Benchmark**: `rank_collaborating_entities` with `entity_type: "institution"`,
  `mode: "international"` and a `country_code` shows where the focal stands among institutions
  that collaborate with that country. `entity_type: "country"` ranks countries; it needs
  `mode: "all"`, and its `order_by` is `collab_pubs` or `collab_institutions`.
- **Gaps**: countries strong in the focal's top topics (from `get_institution_top_keywords` or
  `get_unit_top_keywords`) but with few joint publications.
- AOL's partner *suggestion* tools cover US partners only (`suggest_institution_collaborators`
  modes `us_internal`/`us_external`, and `suggest_researcher_collaborators`). Don't present their
  output as international recommendations.

## 6. Show the network, highlighting the key connections

- If the host can render charts or artifacts, draw:
  - a bar chart of the top countries, all-time vs recent
  - a network diagram with edge width proportional to joint publications and the key connectors
    and brokers highlighted
- Otherwise include the Mermaid diagram from `scripts/network_metrics.py`, or hand-write one with
  15 nodes or fewer: label edges with joint-paper counts, and style key nodes, for example
  `style X fill:#ffd54f,stroke:#e65100,stroke-width:3px`.
- Keep the diagram readable by showing only the top nodes. The tables carry the full detail.

## 7. Report

1. **Bottom line**: 3-5 sentences covering the biggest ties, the trend, and the main risk or
   opportunity.
2. **Scope and method**: the focal entity, periods, countries and topics, and the tools used.
3. **Top countries**: `Country | Joint pubs (all) | Joint pubs (recent) | Recent share | Main topics`.
4. **Key partner organizations** for each top country, with AOL links where they exist and "external
   (no AOL page)" otherwise.
5. **Key connections**: connectors, brokers and the strongest ties, each with its evidence.
6. **Risks and opportunities**: concentration, single-person dependencies, fading ties, gaps.
7. **Network view**.
8. **Caveats**: graph weights are all-time; quote `effective_time_filter`; evidence is capped at 20
   per partner; filtered pages can be short; external partners lack AOL pages.
9. **Sources**.
