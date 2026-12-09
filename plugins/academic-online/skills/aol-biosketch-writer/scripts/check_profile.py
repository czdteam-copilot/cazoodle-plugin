#!/usr/bin/env python3
"""Check a biosketch draft for the mechanical defects editors send back.

Usage:
    python3 check_profile.py DRAFT.md [--name "Maya Okafor"] [--format dept|nih] [--chars]
    python3 check_profile.py - --name "Maya Okafor" < draft.txt      # text on stdin

DRAFT (a path, or - for stdin) is plain text or Markdown (text exported from Google Docs, Notion
or Word works too) with labelled sections, e.g.
    Biosketch: ...
    Known for: ...
    Current areas of emphasis: ...
    Website: https://...
(Markdown headings such as "## Known for" also work.) For --format nih, label the
narratives "Personal Statement:" and "Contribution 1:" ... "Contribution 5:".

Prints one line per finding (ERROR = must fix, WARN = look at it) and a length table.
Exit code 1 if there is any ERROR. Standard library only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# Word ranges observed in 130 department profiles (10th-90th percentile), with some slack.
DEPT_RANGES = {"biosketch": (80, 240), "known for": (60, 210), "current areas of emphasis": (35, 150)}
DEPT_TOTAL_MAX = 560  # about one page with headings
NIH_CHAR_LIMITS = {"personal statement": 3500, "contribution": 2000}

LABELS = [
    ("biosketch", r"(?:brief\s+)?bio[\s-]?sketch"),
    ("known for", r"known\s+for"),
    ("current areas of emphasis", r"current\s+(?:areas?|are)\s+of\s+emphasis|current\s+research"),
    ("website", r"(?:lab\s+)?web\s?(?:site|page)"),
    ("personal statement", r"personal\s+statement"),
    ("contribution", r"contribution(?:\s+to\s+science)?\s*\d*"),
    ("honors", r"honors?"),
    ("name", r"name(?:\s+(?:and|&)\s+title)?"),
    ("title", r"(?:professional\s+)?title"),
]
LABEL_RE = re.compile(
    r"(?im)^[ \t]*(?:#+[ \t]*|\*\*)?(" + "|".join(p for _, p in LABELS) + r")(?:\*\*)?[ \t]*:?(?:\*\*)?[ \t]*(?=\S|$)"
)

# "I" only as a pronoun: not M.I.T., I/O, Phase I, I-GUIDE, or inside a quoted title.
FIRST_PERSON = re.compile(
    r"(?<![\w./\-\"“])(?<!Phase )(?<!Part )(?<!Type )(?<!Calculus )(?<!Title )"
    r"(?:I(?:'m|’m|'ve|’ve)?(?=\s+[a-z])|\b(?:[Mm]y|[Mm]yself)\b|\bme\b)"
)
COLLECTIVE_WE = re.compile(r"\b(?:[Oo]ur|[Ww]e)\b")
PLACEHOLDER = re.compile(r"\[(?:TO CONFIRM|MISSING|TBD|TODO)[^\]]*\]|\b(?:TODO|TBD|XXX|lorem ipsum)\b", re.I)
NOTE_TO_SELF = re.compile(r"(?im)^\s*(?:awards?\s+to\s+add|photo|instructions|note|notes)\s*:")
PUFFERY = [
    "world-leading", "world leading", "world-renowned", "world renowned", "renowned", "preeminent", "pre-eminent",
    "groundbreaking", "ground-breaking", "revolutionary", "visionary", "luminary", "unparalleled", "unprecedented",
    "cutting-edge", "cutting edge", "state-of-the-art", "game-changing", "trailblazing", "best in the world",
    "one of the most", "highly acclaimed", "internationally acclaimed", "passionate about", "internationally recognized",
    "leading researcher", "a leader in", "breakthroughs", "seminal", "exciting", "transformative", "pushes the frontiers",
]
METRIC = re.compile(r"\bh-?index\b|\bcitations?\b|\bcited\s+(?:over|more\s+than)\b", re.I)
URL = re.compile(r"(?:https?://|www\.)\S+")


COMMON_TLDS = {"com", "edu", "org", "net", "io", "me", "dev", "ai", "gov", "info", "app", "site", "page", "science"}
TRUNCATED_TLDS = {"ed", "ne", "or", "go", "inf"}  # edu, net, org, gov, info cut short


def url_truncated(url: str) -> bool:
    """True when the host's last label is not a plausible TLD (e.g. 'illinois.ed')."""
    host = re.sub(r"^(?:https?://)?", "", url.rstrip(".,;)")).split("/")[0].split(":")[0]
    tld = host.rsplit(".", 1)[-1].lower() if "." in host else ""
    if tld in COMMON_TLDS:
        return False
    # Long TLDs (.science, .university, .example) are real; flag only empty, 1-letter or cut-short ones.
    return not tld.isalpha() or len(tld) < 2 or tld in TRUNCATED_TLDS


def label_key(raw: str) -> str:
    raw = raw.lower()
    for key, pat in LABELS:
        if re.fullmatch(pat, raw.strip(), flags=re.I):
            return key
    return raw


def split_sections(text: str) -> list[tuple[str, str]]:
    marks = list(LABEL_RE.finditer(text))
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        out.append((label_key(m.group(1)), text[m.end():end].strip()))
    return out


def words(s: str) -> int:
    return len(re.findall(r"\b[\w'’-]+\b", s))


def check(text: str, name: str | None, fmt: str, show_chars: bool) -> tuple[list[str], list[str]]:
    findings, table = [], []
    sections = split_sections(text)
    keys = [k for k, _ in sections]

    if fmt == "dept":
        for need in ("biosketch", "known for", "current areas of emphasis"):
            if need not in keys:
                findings.append(f"ERROR missing section: {need}")
        if "website" not in keys:
            findings.append("WARN no Website line (most profiles end with one; mark [TO CONFIRM] if unknown)")

    total = 0
    for key, body in sections:
        n = words(body)
        total += n if key in DEPT_RANGES else 0
        row = f"{key:<28} {n:>5} words"
        if show_chars or fmt == "nih":
            row += f" {len(body):>6} chars"
        table.append(row)
        if fmt == "dept" and key in DEPT_RANGES:
            lo, hi = DEPT_RANGES[key]
            if n == 0:
                findings.append(f"ERROR {key}: empty")
            elif n < lo:
                findings.append(f"WARN {key}: {n} words, short (typical {lo}-{hi}); a bare keyword list is the usual cause")
            elif n > hi:
                findings.append(f"WARN {key}: {n} words, long (typical {lo}-{hi})")
            if key != "website" and n and body.count(".") == 0:
                findings.append(f"WARN {key}: no full sentence; editors return fragment lists")
        if fmt == "nih":
            limit = next((v for k, v in NIH_CHAR_LIMITS.items() if key.startswith(k)), None)
            if limit and len(body) > limit:
                findings.append(f"ERROR {key}: {len(body)} characters, over the ~{limit} limit")
        if key == "website":
            m = URL.search(body)
            if not m:
                findings.append("WARN website: no URL" + ("" if "[" in body else " (write [TO CONFIRM: website])"))
            elif url_truncated(m.group(0)):
                findings.append(f"ERROR website: URL looks truncated: {m.group(0)}")
    if fmt == "dept" and total > DEPT_TOTAL_MAX:
        findings.append(f"WARN total {total} words over ~{DEPT_TOTAL_MAX}; likely more than one page")
    table.append(f"{'TOTAL (3 narrative sections)':<28} {total:>5} words")

    narrative = "\n".join(b for k, b in sections if k not in ("website", "name", "title")) or text
    if fmt == "dept":
        for m in FIRST_PERSON.finditer(narrative):
            ctx = narrative[max(0, m.start() - 30): m.end() + 30].replace("\n", " ")
            findings.append(f"ERROR first person in a third-person profile: ...{ctx}...")
        for m in COLLECTIVE_WE.finditer(narrative):
            ctx = narrative[max(0, m.start() - 30): m.end() + 30].replace("\n", " ")
            findings.append(f"WARN 'we/our': fine as a general 'how can we...', wrong if it means the subject's group: ...{ctx}...")
    for m in PLACEHOLDER.finditer(text):
        findings.append(f"WARN placeholder left for the user: {m.group(0)}")
    for m in NOTE_TO_SELF.finditer(text):
        findings.append(f"ERROR note-to-self line must be folded in or removed: {m.group(0).strip()}")
    low = narrative.lower()
    for p in PUFFERY:
        if p in low:
            findings.append(f"WARN unsupported superlative '{p}': replace with the evidence (award, adoption, scale)")
    for m in METRIC.finditer(narrative):
        ctx = narrative[max(0, m.start() - 40): m.end() + 20].replace("\n", " ")
        findings.append(f"WARN metric mentioned, confirm it is current and user-supplied: ...{ctx}...")
    for a, b in re.findall(r"\b(\w+)\s+(\1)\b", narrative, flags=re.I):
        if a.lower() not in ("that", "had"):
            findings.append(f"WARN repeated word: '{a} {b}'")
    if re.search(r"\.\.(?!\.)", narrative):
        findings.append("WARN double period '..'")

    if name and fmt == "dept":
        parts = name.split()
        first, last = parts[0], parts[-1]
        uses_first_alone = len(re.findall(rf"\b{re.escape(first)}(?!\s+{re.escape(parts[1] if len(parts) > 1 else '')})\b", narrative)) if len(parts) > 1 else 0
        uses_last = len(re.findall(rf"\b{re.escape(last)}\b", narrative))
        uses_dr = len(re.findall(rf"\b(?:Dr|Prof|Professor)\.?\s+{re.escape(last)}\b", narrative))
        if uses_last == 0:
            findings.append(f"WARN the subject's surname '{last}' never appears")
        forms = [f for f, c in (("first name alone", uses_first_alone), ("surname", uses_last - uses_dr), ("Dr./Prof. + surname", uses_dr)) if c]
        if len(forms) > 1:
            findings.append(f"WARN mixed name forms after the first mention: {', '.join(forms)}; pick one (surname is the house norm)")
    return findings, table


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("draft", help="draft file, or - to read stdin")
    ap.add_argument("--name", help="subject's full name, for name-form consistency")
    ap.add_argument("--format", choices=("dept", "nih"), default="dept")
    ap.add_argument("--chars", action="store_true", help="also show character counts")
    a = ap.parse_args()
    findings, table = check(sys.stdin.read() if a.draft == "-" else Path(a.draft).read_text(encoding="utf-8"), a.name, a.format, a.chars)
    print("\n".join(table))
    print()
    print("\n".join(findings) if findings else "OK no findings")
    sys.exit(1 if any(f.startswith("ERROR") for f in findings) else 0)


if __name__ == "__main__":
    main()
