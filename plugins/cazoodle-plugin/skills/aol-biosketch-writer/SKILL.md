---
name: aol-biosketch-writer
description: Write, revise or polish an academic biosketch from Academic Online (AOL) records. Covers the department faculty profile (Biosketch / Known for / Current areas of emphasis / Website, about one page) and funder biosketches (the NIH 2026 Common Form and Supplement personal statement and contributions to science, and NSF products and synergistic activities). Use this whenever the user asks to draft, update, shorten, tighten or check a biosketch, bio sketch, faculty bio, faculty profile or "known for" paragraph, for themselves ("my biosketch") or a colleague, or pastes or links a draft bio to fix (Google Docs or Drive, Notion, GitHub, Word online), even if they don't say "biosketch". It grounds every claim in AOL education, positions, honors, publications and grants, ties each contribution to its evidence, and marks what it could not verify instead of inventing it.
compatibility: Requires the Academic Online (AOL) MCP server and the aol_mcp scope, plus aol_researchers_read; profile_info for "my biosketch"; optionally, storage connectors (Google Drive or Docs, Notion, GitHub, OneDrive and others) to read and save drafts; code execution with Python 3 for the checker script.
metadata:
  publisher: Academic Online
  version: "1.0.0"
  scopes: "aol_mcp aol_researchers_read profile_info"
---

# Biosketch writer

A biosketch is read by people deciding something about its subject: a department review, a
visiting committee, a study section. They skim. What persuades them is a short, specific record:
what this person built or found, and proof that it mattered. What loses them is a CV pasted into
prose, a list of topics, or a superlative nobody can check. And because the biosketch carries the
subject's name, any invented fact is a professional liability for them, not just a writing flaw.

So this skill does two jobs: it **gathers verifiable evidence** from AOL, and it **writes in the
genre's proven shape**. When evidence is missing it says so, rather than filling the gap.

## Non-negotiables

1. **Every factual claim has a source**: an AOL record, the user's message, or a draft the user
   supplied. Degrees, years, titles, awards, amounts, adoption claims, "firsts": nothing from
   memory or inference. A claim you can't source becomes `[TO CONFIRM: ...]` in the text and an
   item in the questions list.
2. **AOL's `biography` field is not evidence.** AOL may generate it from metadata. Use it to
   orient yourself, never as the source of a fact. Use the structured records
   (`get_researcher_experience`, publications, grants) instead.
3. **Don't infer contributions from titles alone.** A paper title tells you the topic, not that
   the person "introduced" or "pioneered" anything. Phrase "Known for" from what the records
   support (a highly cited line of papers, an award for the work, a funded program), and ask the
   user for the adoption and impact story, which AOL rarely holds.
4. **No metrics unless the user supplies them.** AOL citation counts and h-index values can be
   masked (an h-index of 5 or less is hidden) or stale. They are fine for choosing which work to
   feature, not for printing.
5. **It's the subject's document.** Return a draft for their review. Don't present it as final or
   "approved", and don't send it anywhere.

## Workflow

### 1. Pin down the request
- **Who**: "my biosketch" means `get_current_user_profile` with `{}`; use `researcher_id` when
  `profile_linked` is true, otherwise ask who they are. For anyone else, resolve the name with
  `suggest_researcher_names` or `search_researchers(names=[...])` and check the institution. If
  two people share the name and nothing says which, ask: a profile of the wrong person is a
  serious error.
- **Which format**:
  - A department or faculty profile is the default for "biosketch", "faculty bio" or "profile".
    Read `references/department-profile.md`.
  - An NIH or NSF biosketch, personal statement, contributions to science or synergistic
    activities: read `references/agency-formats.md`. These need the project and the person's role;
    ask for both if missing.
  - If the user pastes a template or instructions, those govern over the defaults here.
- **Where the work lives**: pasted text, an uploaded file, or a link or name in the user's
  workspace (a Google Doc, a Drive folder of department profiles, a Notion page, a file in a
  repository). Read it with whatever connector this host provides. If the user names a place you
  have no tool for, ask them to paste the text. Also note where the result should go. Read
  `references/storage.md` whenever a workspace is involved; the safe default is a new draft
  beside the source, never an overwrite.
- **New draft or revision**: if the user supplied a draft, keep their facts, voice choices and
  emphasis. Fix structure, defects and evidence gaps; don't rewrite it into someone else's
  profile. Check its facts against AOL and report any disagreement rather than silently picking
  one.

### 2. Gather the evidence
Run these together (they are independent) for the `researcher_id`:
- `get_researcher_profile`: current position, institution, units, keywords, research interest.
- `get_researcher_experience` with no `section`: education, work experience and honors in one
  call. Ask for `services` or `activities` separately if service or outreach matters (NSF
  synergistic activities, or a senior profile).
- `get_researcher_publications` with `page_size: 50`: find the lines of work (clusters of related
  titles), the most-cited papers and the recent ones.
- `get_researcher_grants`: sponsor, title, role, years and amount. A large current grant often
  anchors "Current areas of emphasis".

If a tool fails or is denied, say which one and continue with what you have; a missing source
becomes gaps, not guesses.

### 3. Build an evidence sheet before writing
For yourself, map each candidate sentence to its source:
- Degrees and institutions, years, positions with start years, current title.
- Honors with year and organization; mark which ones are *for a specific contribution* (those go
  in "Known for").
- Two to four contributions: the named line of work, its representative papers (title and year),
  and any evidence of impact in the records (an award, a grant built on it, citations used only to
  rank).
- Current work: recent papers (last 2-3 years) and active grants.
- Gaps: the advisor, the website, adoption or impact stories, teaching awards, service roles,
  and anything the format asks for that the records lack.

### 4. Draft
Follow the format reference. For the department profile, in short:
- **Biosketch** (~150 words): full name and title, then PhD (institution, year), prior positions,
  joining year and promotions, then honors grouped and dated (5-8, most prestigious kind first),
  then major service and roles.
- **Known for** (~130 words): two to four contributions, each *named idea -> what was new ->
  evidence it mattered*, with any award attached to the contribution it recognized.
- **Current areas of emphasis** (~95 words): two or three thrusts in the present tense, anchored
  in recent papers and active grants.
- **Website**: a complete URL from AOL or the user, else `[TO CONFIRM: website]`.
- Third person, full name once, then the surname only. Concrete nouns and numbers; no "renowned",
  "groundbreaking" or "world-leading".

### 5. Check the draft
If you can run code, run the checker on the draft text. It catches first-person slips, leftover
notes, truncated URLs, keyword-only sections, length problems and superlatives. Write the text to
a scratch file wherever code runs (a sandbox or the working folder); this is a working copy, not
the user's document:
```bash
python3 <skill-dir>/scripts/check_profile.py draft.txt --name "Full Name"         # department profile
python3 <skill-dir>/scripts/check_profile.py draft.txt --format nih --chars       # NIH narratives
```
(`-` in place of the file name reads stdin.) Fix every ERROR; look at every WARN. Without code
execution, check the same list by hand from section 8 of `references/department-profile.md`. Then reread for what a script can't see: every
claim traceable to the evidence sheet, no story told twice, nothing past-tense in "Current".

### 6. Deliver
Your reply must contain the full draft text, not just a file path, so the user can read and judge
it. Give, in this order:
1. **The draft**, in the exact layout of the format.
2. **Sources**: a short table of the claims and where each came from (AOL tool and record, or the
   user), with the AOL profile link (`academic_online_url`) when it is returned.
3. **Please confirm or supply**: each `[TO CONFIRM]` item as a direct question, starting with
   what would most strengthen the profile, which is usually evidence of impact for "Known for".
4. For a revision: a short list of what changed and why ("moved the 2021 test-of-time award to
   Known for, next to the work it recognized").

**Saving it.** The user's workspace, not a local file, is usually where the draft belongs:
- If the user asked for a destination, or the draft came from a workspace you can write to, save
  it there following `references/storage.md`. The default is a new
  `Lastname_Firstname_Biosketch_DRAFT` next to the source, in that tool's native format (Google
  Doc, Notion page, a Markdown file on a branch with a pull request, .docx).
- Overwrite or edit the original only when the user asked for exactly that.
- Give the link the tool returned, and still show the full text in the reply.
- With no storage tool, the reply is the deliverable. Offer to reformat it for wherever they'll
  paste it.

## Edge cases
- **Sparse records** (new faculty, teaching track, little in AOL): write a shorter, accurate
  profile and ask targeted questions; don't stretch thin evidence with adjectives. For teaching
  faculty, the evidence is courses, enrollments, tools and teaching awards; ask for them.
- **The draft and AOL disagree** (a year, an amount, a title): keep the user's value in the draft,
  and list the disagreement for them to resolve.
- **Several profiles at once** (a whole department or a shared folder): confirm the list and the
  destination once before writing anything, then do one researcher at a time with the same
  workflow (`references/storage.md`, section 5). Each person gets their own output and questions
  list. Don't reuse sentences across people.
- **Shortening** ("cut to 250 words"): cut lists first (honors, venues, students), then
  secondary contributions; keep the named contributions and their evidence.
