# Department faculty profile: patterns and craft

Distilled from 130 faculty profiles written for a 2026 computing-department review, and the
department's own brief. All examples below are invented (fictional people and systems); they
show the moves, not anyone's content.

## Contents
1. The brief and the shape
2. Paragraph 1: Biosketch
3. Paragraph 2: Known for
4. Paragraph 3: Current areas of emphasis
5. Voice, names and house style
6. Variants by career track
7. Weak versus strong, side by side
8. Defects editors send back

## 1. The brief and the shape

The department asked each faculty member for three paragraphs, at most one page:
1. **Biosketch**: where the PhD is from, positions held, major awards and honors.
2. **Known for**: what they have done that is noteworthy. An award given *for* a contribution is
   mentioned with that contribution.
3. **Current areas of emphasis**: one paragraph.
Then **Website**.

Output layout, with exactly these labels:
```
[Full name], [title / endowed chair]
Biosketch: ...
Known for: ...
Current areas of emphasis: ...
Website: https://...
```

Observed lengths (median, with the 10th-90th percentile range): Biosketch 150 words (90-230),
Known for 130 (70-205), Current 95 (40-145). About 380 words in all. Over ~450 words usually
breaks the one-page limit; the longest drafts (600-730 words) were the ones that needed cutting.

The three paragraphs answer three different questions: *who is this* (credentials), *why does
it matter* (past contributions with proof), *what next* (present work). Most weak profiles blur
them: a CV inside "Known for", or the same startup story told in two paragraphs.

## 2. Paragraph 1: Biosketch

**Order of moves** (skip what doesn't apply):
1. Opening line: "[Full name] is a [rank] in the [unit] at [institution][, where she directs the
   X Lab]." Leaders open with the role: "[Name] is Director of ... and the [Chair] Professor."
   An older but still accepted form starts with the PhD: "[Surname] received his Ph.D. in
   [field] from [university] in [year], advised by [advisor]."
2. PhD: institution, year, field; the advisor if known (common for junior faculty).
3. Postdoc and earlier positions, including industry ("Before joining Illinois, she was a
   researcher at ...").
4. Joining year and promotions ("joined in 2016 as Assistant Professor; promoted to Professor in
   2024"). Endowed chairs with the year conferred.
5. Affiliate appointments (other departments, institutes).
6. Honors, grouped (below).
7. Service and leadership: editor-in-chief, program or general chair, society chair, department
   or center roles.
8. Teaching recognition.
9. Entrepreneurship: company, the person's role, the outcome ("co-founded Arclight Systems in
   2015, serving as CTO; acquired in 2021").

**Honors ordering.** The corpus has no single convention, and long undifferentiated lists are
the commonest reason a bio runs long. The best practice, which the strongest senior bios follow:
- Group by kind: memberships and fellowships first (national academies, society Fellows), then
  major research awards, then early-career awards, then teaching, then service.
- Give the year for each. Best papers as "venue + year" ("Best Paper Awards at SOSP 2024 and
  FAST 2020"), or counted when there are many ("three best paper awards at OSDI").
- Keep 5-8 items in this paragraph. If an award recognizes a specific contribution, move it to
  "Known for" and don't repeat it here.
- Junior faculty typically: NSF CAREER, industry faculty awards, dissertation award,
  fellowships, "Rising Stars", best papers.

## 3. Paragraph 2: Known for

This is the paragraph editors read hardest. The strong pattern is **named contribution -> what
it did that was new -> evidence that it mattered**, repeated for two to four contributions:

> Ortega is known for making replicated storage both fast and strongly consistent. She introduced
> *read-time durability*, which moves durability work from writes to reads; the work received the
> FAST 2021 Best Paper Award and its design was adopted in the open-source Kiln database. ...

Evidence that persuades, roughly strongest first:
- Third-party adoption: in a standard, a widely used library or a named company's production
  system ("included in Apache Spark's MLlib"; "codified in an ASTM standard").
- Policy or public use: cited in testimony, used by a government agency, used at press briefings.
- Named adopters or scale of use: "adopted by nine universities", "470,000 users", "a course
  that grew from 18 to 1,800 students a year".
- A measured effect: "cut false alarms in commercial systems by up to 95%".
- An award for that specific contribution: test-of-time, best paper, a society prize.
- A precise "first": "the first near-linear-time algorithm for ...". Qualify it exactly; an
  unqualified "first" is a claim an editor will query.

Structure: prose with "First, ... Second, ..." or inline "(1) ... (2) ..." both work. Bullets
work only when each bullet is a full contribution with evidence; a bullet list of noun phrases
("Contributions to X") is the weakest form.

**How it fails**
- A list of topics ("clustering, sparsity, graphical models") with no contribution.
- A tautology: "Among her major contributions are information extraction and AI for science."
- Venues instead of results: "has published in SIGMOD, VLDB, KDD ...".
- A role description or CV: "served as program chair of ..." (service belongs in paragraph 1).
- Self-justifying claims ("work that tends to remain cited for decades") with no proof.
- Student placements or PhD counts as the main content (one sentence at most, and only for senior
  faculty).

## 4. Paragraph 3: Current areas of emphasis

The most polished framing is **two or three named thrusts**:
> Ortega's current work has three thrusts. The first builds shared-log abstractions for
> multi-cloud applications. The second ... The third ...

Other good framings:
- Problem -> obstacle -> the person's approach ("Such research has been held back by the lack of
  open infrastructure; to address this, her group released ...").
- Led by a major grant or center, naming the sponsor and the scale ("leads a $12 million
  NSF-funded institute on ...").
- Project by project, each with its named artifact.

Write in the present ("is developing", "focuses on"); one forward-looking sentence at the end is
fine ("Next, she will ..."). Don't drift into past results, which belong in "Known for". Never
write that the person "is still exploring" areas: if there's no content, ask.

## 5. Voice, names and house style

- **Third person throughout.** First-person slips ("During my PhD, I interned ...") are the
  most common defect in self-written drafts. A general "how can we build systems that ..." is
  acceptable as a rhetorical question; "our group" is not.
- **One name form.** Full name in the first sentence, then the **surname** alone ("Ortega
  introduced ..."). This is the dominant house style. "Dr. Ortega" or the first name are also
  seen, but don't mix forms in one profile. If the subject's draft uses a first name or "Prof.",
  keep their choice and make it consistent.
- Use the person's pronouns as their own draft or profile states them. If neither states them,
  write around pronouns with the surname; don't infer them from the name.
- Official names exactly: unit, college and institution, endowed-chair titles, award names.
- Numbers concrete and placed after the claim they support; dollar amounts with the sponsor.
- No unsupported superlatives: "world-leading", "renowned", "groundbreaking", "one of the most",
  "internationally recognized", "passionate". Replace each with the fact that would justify it.
  If no fact does, cut it.
- Metrics (citations, h-index) appear in some profiles, but only when the person supplies them;
  database values go stale and can be masked.

## 6. Variants by career track

| Track | Biosketch emphasis | Known for | Current emphasis |
|---|---|---|---|
| Assistant professor | PhD + advisor, postdoc, early-career awards, best papers | 1-3 ideas from PhD/postdoc, with the paper's award | The new lab's thrusts |
| Senior / distinguished | Chairs, academies, Fellows, leadership roles; trim to the top honors | Defining contributions and their long-term uptake | Center or grant leadership plus research thrusts |
| Teaching track | Path into teaching, courses created, named teaching awards with years, program roles | Courses or tools built, scale (enrollment, adopting campuses), measured outcomes, visible public work | Course redesigns (name the course), new platforms, broadening participation; research if any |
| Industry / founder history | Company, role, years, outcome (acquired, raised, deployed) | The research the company commercialized and its deployment | Current research; keep the company story to one place |
| New hire (first year) | Full path, including prior institution | Prior-institution work ("Before joining Illinois ...") | Plans as concrete projects, not "establishing areas of focus" |

## 7. Weak versus strong, side by side

Known for, weak:
> Data science, statistical learning, accessibility in STEM education.

Known for, strong (same fictional person, assuming the facts are available):
> Ruiz is known for making statistics education accessible at scale. His open textbook on
> statistical learning in R is used in courses at more than 40 universities, and he led the
> redesign of the department's introductory data-science sequence for screen-reader users, work
> recognized with the campus accessibility award in 2024.

Current emphasis, weak:
> Baseball research.

Current emphasis, strong:
> Ruiz is currently applying Bayesian hierarchical models to player-tracking data, using the
> project as the basis of a new undergraduate course in sports analytics (STAT 4xx, first
> offered in 2026).

If the facts behind the strong version aren't available, don't invent them: write what is
supported and mark the gap with `[TO CONFIRM: ...]`.

## 8. Defects editors send back

Mechanical (the checker script finds these):
- First person in third-person text.
- Notes-to-self and template residue: "Awards to add:", "Photo:", copied instruction text.
- Truncated or missing website URL.
- A section that is only keywords, or is missing.
- Over-length (over ~450 words of narrative).
- Unsupported superlatives.

Editorial (you must catch these):
- The same story in two paragraphs (a startup or a flagship system told in both the Biosketch
  and Known for).
- Facts that disagree with other sources (a funding amount, a year, an award name).
- Wrong official names (unit, college, chair) and award-name typos.
- Past results in "Current", or current work in "Known for".
- Mixed name forms.
- Dates that will age badly ("recently", "this year"): use the year.
