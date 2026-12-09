# Agency biosketch formats (NIH, NSF)

Read this file only when the user asks for a funder biosketch: an NIH or NSF biosketch, a
personal statement, contributions to science, or "my biosketch for the R01 / CAREER proposal".
A department profile is a different genre; see `department-profile.md`.

Agency forms change. The limits below are the ones in force in 2026 as summarized from NIH and
NSF guidance. Say so when you rely on them, and tell the user to check the current solicitation
and the SciENcv template before submitting. Never claim a draft is "compliant"; the agency's own
validation decides that.

## Contents
1. What changes when the reader is a reviewer
2. NIH (due dates on or after 25 January 2026)
3. NSF
4. Mapping AOL evidence to agency fields
5. What the skill can and cannot do

## 1. What changes when the reader is a reviewer

A department profile tells a general audience who someone is. A funder biosketch argues that
this person is qualified for **this role on this project**. Every choice follows from that:

- Write in the **first person** for the NIH Personal Statement and Contributions to Science
  ("My laboratory developed..."). Department profiles are third person; agency narratives are not.
- Select evidence for relevance to the proposed project, not for prestige. An honest list of three
  closely related products beats five padded ones.
- Separate what the person did from what the team or consortium did. Overstating a role in a
  biosketch is the same misrepresentation risk as authorship inflation.
- Ask for the project title, the person's role (PI, co-I, senior/key personnel, consultant) and
  the specific aims or a summary before drafting a personal statement. Without them you can only
  give a generic draft, and you should label it as such.

## 2. NIH (due dates on or after 25 January 2026)

NIH now uses the two-part **Biographical Sketch Common Form** plus the **NIH Biosketch
Supplement**, both generated in SciENcv. The pre-2026 Sections A-D narrative (five-page cap,
Section D scholastic performance) is retired; since 8 May 2026 an old-format biosketch is a
hard submission error. If the user hands you an A-D biosketch, say it must be rebuilt in the new
structure and offer to map its content across.

**Part 1, Common Form (structured, mostly data entry)**
- A. Professional Preparation: degree-granting education and postdoctoral training (institution,
  location, degree, completion month/year, field).
- B. Appointments and Positions: academic, research and relevant professional appointments.
- C. Products: up to 10 in all; up to 5 *closely related to the proposed project* and up to 5
  *other significant products*. Products include datasets, software and patents with a persistent
  identifier, not only papers.

**Part 2, NIH Supplement (the narrative)**
- Personal Statement, about 3,500 characters. The one place to argue fit. The most common
  reviewer complaint is a statement that restates the CV. Structure: what the project needs ->
  the specific experience that meets each need (with product numbers) -> the person's role and
  why they can deliver it. Gaps or career interruptions may be explained here briefly.
- Honors, up to 15 entries, year first ("2019 - CAREER Award, National Science Foundation"). Keep
  the ones a study section would recognize.
- Contributions to Science, up to 5, each about 2,000 characters with supporting citations. Each
  one: the problem or gap -> what the person found or built -> why it mattered (adoption, follow-on
  work, clinical or policy use) -> the person's specific role -> the cited products.

ORCID must be linked to eRA Commons **through SciENcv**; a missing link is the most common cause
of rejected submissions. Mention it in the hand-off checklist.

## 3. NSF

NSF also requires the common-form biosketch prepared in SciENcv: Professional Preparation,
Appointments and Positions, and Products (up to 5 closely related to the proposal and up to 5
other significant products). Since the 2024 PAPPG, **Synergistic Activities are a separate
document** (up to 5 items) rather than a section of the biosketch, and there is no free-form
personal statement. Some older guides and templates, including third-party export checklists,
still show Synergistic Activities as section D of the biosketch and a 2-3 page limit; follow the
current PAPPG and solicitation instead.

For NSF the writing work is mostly in:
- **Product selection**: which 5 + 5, and their full citations (complete author lists, DOI).
- **Synergistic Activities**: five concrete items that show broader impact: mentoring programs,
  curriculum or open courseware, software or datasets used by others, outreach, service such as
  editorial boards or program committees. Each item says what, for whom, and the scale ("an open
  course taken by 12,000 learners", not "extensive outreach").

## 4. Mapping AOL evidence to agency fields

| Field | AOL source | Notes |
|---|---|---|
| Professional preparation | `get_researcher_experience` section `education` | Completion month is rarely in AOL: mark `[TO CONFIRM: month]`. Location is not in AOL. |
| Appointments | section `work_experience` | Check the current title against `get_researcher_profile.position`. |
| Honors | section `honor_award` | Year, award, organization. |
| Products | `get_researcher_publications` | Choose by relevance to the project, then citations. AOL records may lack DOIs or full author lists: flag them. |
| Funding context | `get_researcher_grants` | Useful for the Personal Statement ("As PI of ... I led ..."). Current and pending support is a separate form; don't build it here. |
| Synergistic activities | sections `services`, `activities` | Often empty; ask the user. |

## 5. What the skill can and cannot do

- It produces draft text and a field-by-field fill sheet. It cannot submit, certify, or create a
  SciENcv record, and a local draft is not the investigator's certification.
- It does not invent product identifiers, completion dates, roles or character counts it has not
  checked. Count characters of each NIH narrative with `scripts/check_profile.py --chars` and
  report them.
