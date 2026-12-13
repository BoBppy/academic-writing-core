#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deterministic linter for academic manuscripts (zero third-party dependencies).

Separates zero-false-positive Hard Fails (exit 1) from Draft Pending items
and per-venue Soft Telemetry diagnostics.

Usage:
  python3 scripts/prose_lint.py paper/main.tex [--stage draft|submit] \
      [--venue conf-light|ieee-trans|journal-general|conf-2col|conf-1col] \
      [--spec PAPER_SPEC.md] [--json]
  python3 scripts/prose_lint.py paper/sections/ --stage submit --venue ieee-trans --spec PAPER_SPEC.md
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

PRIMARY_VENUES = ("conf-light", "ieee-trans", "journal-general", "conf-2col", "conf-1col")

VENUE_ALIASES = {
    "journal-bc": "journal-general",
    "elsevier": "journal-general",
    "ieee": "ieee-trans",
    "2col": "conf-2col",
    "1col": "conf-1col",
    "usenix": "conf-2col",
    "issta": "conf-1col",
}

VENUE_CONFIG = {
    "conf-light": {
        "para_bands": {"short": (35, 55), "mid": (60, 100), "deep": (105, 180)},
        "num_targets": {"Abstract": 4, "Intro": 10, "Conclusion": 4},
        "num_p75": {"Intro": 20, "Conclusion": 6},
        "comma_and_max": 16.0,
        "hyph_max": 25.0,
        "short_opener_max": 25.0,
        "ving_max": 10.0,
    },
    "conf-2col": {
        "para_bands": {"short": (35, 55), "mid": (60, 100), "deep": (105, 180)},
        "num_targets": {"Abstract": 4, "Intro": 10, "Conclusion": 4},
        "num_p75": {"Intro": 20, "Conclusion": 6},
        "comma_and_max": 16.0,
        "hyph_max": 25.0,
        "short_opener_max": 25.0,
        "ving_max": 10.0,
    },
    "conf-1col": {
        "para_bands": {"short": (35, 60), "mid": (61, 120), "deep": (121, 190)},
        "num_targets": {"Abstract": 4, "Intro": 10, "Conclusion": 2},
        "num_p75": {"Intro": 24, "Conclusion": 5},
        "comma_and_max": 16.0,
        "hyph_max": 25.0,
        "short_opener_max": 25.0,
        "ving_max": 10.0,
    },
    "ieee-trans": {
        "para_bands": {"short": (35, 55), "mid": (56, 120), "deep": (121, 180)},
        "num_targets": {"Abstract": 4, "Intro": 10, "Conclusion": 4},
        "num_p75": {"Intro": 20, "Conclusion": 6},
        "comma_and_max": 16.0,
        "hyph_max": 30.0,
        "short_opener_max": 20.0,
        "ving_max": 10.0,
    },
    "journal-general": {
        "para_bands": {"short": (35, 55), "mid": (56, 105), "deep": (106, 165)},
        "num_targets": {"Abstract": 4, "Intro": 10, "Conclusion": 4},
        "num_p75": {"Intro": 20, "Conclusion": 6},
        "comma_and_max": 18.0,
        "hyph_max": 30.0,
        "short_opener_max": 25.0,
        "ving_max": 10.0,
    },
}

# Hard Fail (exit 1): deterministic submission blockers calibrated for zero false positives
HARD_FAIL_RULES: list[tuple[str, str, str]] = [
    ("scaffolding", r"\bmain[-_ ]?agent\b", "Agent-workflow scaffolding leak (exempt in PAPER_SPEC Allowed if domain term)"),
    ("scaffolding", r"\bsub[-_ ]?agent\b", "Agent-workflow scaffolding leak (exempt in PAPER_SPEC Allowed if domain term)"),
    ("scaffolding", r"\bcodex\s+review\b|\bclaude\s+pass\b", "Internal review-tool reference leak"),
    ("scaffolding", r"\bagent[-_ ]?based\s+workflow\b|\bLLM[-_ ]?as[-_ ]?a[-_ ]?reviewer\b", "Workflow jargon leak (exempt in PAPER_SPEC Allowed if domain term)"),
    ("scaffolding", r"\bprompt\s+template\s+v\d+\b|\bqualification\s+gate\b", "Internal prompt version or self-imposed gate jargon"),
    ("scaffolding", r"\bcomposite\s+gate\b|\bpassed\s+(?:the\s+)?(?:composite\s+)?gate\b", "Self-imposed gate jargon (report measured metrics instead)"),
    ("scaffolding", r"\bpre[-_ ]?regist(?:ered|ration)\b|\bpre[-_ ]?fixed\s+threshold\b", "Unverified pre-registration claim (cite OSF/AsPredicted ID in the same context if genuine)"),
    ("scaffolding", r"\bPAPER_SPEC\.md\b", "Internal authoring contract filename leak"),
    ("scaffolding", r"(?:/(?:Users|home)/[A-Za-z0-9._-]+/|C:\\Users\\)", "Local filesystem path leak (breaks double-blind anonymity)"),
    ("scaffolding", r"(?:主代理|子代理|模型作为审稿员)", "Non-English agent-workflow jargon leak"),
    # Multi-word Gen-1 AI cliches (single-word inflators are tracked in SOFT_WATCH_RE)
    ("tier1_ai", r"\bbeacon\s+of\b|\ba\s+testament\s+(?:to|of)\b", "Banned Gen-1 AI cliche phrase (state concrete mechanism or impact)"),
    ("tier1_ai", r"\b(?:ever[- ]evolving\s+landscape|game[- ]changing|paradigm\s+shift)\b", "Banned Gen-1 AI cliche phrase"),
    # Revision-round and patch-experiment residue
    ("patch_leak", r"\bto\s+further\s+address\s+(?:potential\s+)?concerns?\b", "Patch-experiment phrasing (integrate naturally into main evaluation)"),
    ("patch_leak", r"\baddress(?:ing)?\s+(?:the\s+)?reviewers?(?:'s?)?\s+(?:concerns?|comments?|feedback)\b", "Reviewer-response residue (integrate into main narrative)"),
    ("patch_leak", r"\bwe\s+additionally\s+(?:conducted|ran|performed)\s+(?:a\s+)?(?:supplementary|follow-up|additional)\s+experiment\b", "Patch-experiment phrasing (present as unified design)"),
    ("patch_leak", r"\bto\s+allay\s+(?:potential\s+)?concerns?\b", "Defensive patch phrasing"),
    ("patch_leak", r"\b(?:revised|original)\s+(?:E\d+|Exp(?:eriment)?\.?\s*\d+)\b", "Revision-chronology split (present experiments as one cohesive suite)"),
    ("patch_leak", r"\bseparate\s+revision\s+(?:stud(?:y|ies)|candidate|experiment)\b", "Revision-patch experiment residue (merge into unified evaluation)"),
    ("patch_leak", r"\bin\s+this\s+(?:revised\s+(?:version|manuscript|paper)|revision)\b", "Revision meta-commentary (omit revision history from body text)"),
]

# Placeholders: PENDING in draft stage (exit 0), Hard Fail in submit stage (exit 1)
PLACEHOLDER_RULES: list[tuple[str, str, str]] = [
    ("placeholder", r"\[TODO(?::[^\]]*)?\]", "Unfilled [TODO] placeholder (fill with measured data; never fabricate)"),
    ("placeholder", r"\[R\d+\]", "Residual reviewer revision tag [Rn]"),
    ("placeholder", r"\b(?:TBD|FIXME)\b", "Residual TBD/FIXME placeholder"),
]

PREREG_EVIDENCE_RE = re.compile(r"\b(?:OSF|osf\.io|AsPredicted|registration|registered\s+at)\b", re.I)

# Soft Telemetry watch list (diagnostic only, never exits 1; excludes legitimate high-frequency terms like 'crucial')
SOFT_WATCH_RE = re.compile(
    r"\b(delv(?:e|es|ed|ing)|meticulously|groundbreaking|paramount|revolutioniz(?:e|es|ed|ing)|"
    r"seamlessly|remarkably|multifaceted|underscores?|intricate|intricately|"
    r"pivotal|tapestry|kaleidoscope|commendably|fascinatingly|effortlessly|"
    r"synergistically|compellingly|indisputably|noteworthily)\b",
    re.I,
)
STAT_QUAL_RE = re.compile(
    r"(?:p\s*[<≤=]|p-value|statistically|Wilcoxon|Mann[- ]Whitney|t[- ]test|chi[- ]square|Fisher|ANOVA|Kruskal|A_?\{?12\}?|Cohen|Bonferroni|effect\s+size)",
    re.I,
)

# Non-gerund sentence-initial -ing words (prepositions, pronouns, common nouns)
NON_GERUND_ING = {
    "during", "regarding", "concerning", "including", "excluding", "according",
    "depending", "notwithstanding", "pending", "barring", "something", "nothing",
    "everything", "anything", "string", "strings", "spring", "timing", "king",
    "ring", "thing", "things", "being", "meaning", "morning", "evening",
}
HYPHEN_SKIP_PREFIX = ("non-", "re-", "pre-", "co-", "sub-", "un-", "de-", "in-", "post-", "e-", "x-", "u-", "s-")
HYPHEN_TECH_ID_RE = re.compile(
    r"^(?:CVE|CWE|SHA|AES|RSA|UTF|TLS|SSL|HTTP|ARM|x86|OS|IP|CPU|GPU|API|SDK|GUI|CLI|SQL|XML|JSON|ZIP|PDF|APK|ELF|JVM|EVM|LLVM|GCC|RFC|ISO|IEEE)-",
    re.I,
)

# Section headings: LaTeX \section, Markdown # (excluding "# of ..." plot labels), or plain standard headings
SPEC_SECTION_PAT = re.compile(
    r"^(?:"
    r"\\(?:sub)?section\*?\{([^}]+)\}"
    r"|#{1,3}[ \t]+(?!of\b)(?=[A-Z0-9§])([^\n]+)"
    r"|(?:(?:[1-9]|1\d)(?:\.\d+)*\.?[ \t]+|[IVX]+\.[ \t]+)?("
    r"Abstract"
    r"|Introduction"
    r"|Background(?:[ \t]+[^\n.,;]{1,35})?"
    r"|Threat[ \t]+Model(?:[ \t]+[^\n.,;]{1,25})?"
    r"|Problem[ \t]+(?:Statement|Formulation|Definition)(?:[ \t]+[^\n.,;]{1,20})?"
    r"|Overview(?:[ \t]+[^\n.,;]{1,30})?"
    r"|(?:[A-Z][A-Za-z0-9\-]+[ \t]+)?Design(?:[ \t]+(?:of|and)[ \t]+[^\n.,;]{1,30})?"
    r"|Experiment(?:al)?[ \t]+(?:Design|Setup)(?:[ \t]+[^\n.,;]{1,25})?"
    r"|Study[ \t]+Design(?:[ \t]+[^\n.,;]{1,25})?"
    r"|Methodology(?:[ \t]+[^\n.,;]{1,30})?"
    r"|Approach(?:[ \t]+[^\n.,;]{1,30})?"
    r"|Implementation(?:[ \t]+[^\n.,;]{1,30})?"
    r"|Evaluation(?:[ \t]+[^\n.,;]{1,30})?"
    r"|Experiment(?:al)?[ \t]+Results?(?:[ \t]+[^\n.,;]{1,25})?"
    r"|Experiments?(?:[ \t]+[^\n.,;]{1,25})?"
    r"|Results?(?:[ \t]+[^\n.,;]{1,25})?"
    r"|Discussion(?:[ \t]+and[ \t]+(?:Conclusion|Future[ \t]+Work|Limitations))?"
    r"|Limitations?(?:[ \t]+[^\n.,;]{1,25})?"
    r"|Threats[ \t]+to[ \t]+Validity"
    r"|Related[ \t]+Works?"
    r"|Conclusions?(?:[ \t]+and[ \t]+Future[ \t]+Work)?"
    r"|Ethic(?:al|s)[ \t]+Considerations?"
    r"|Open[ \t]+Science(?:[ \t]+[^\n.,;]{1,25})?"
    r"|Data[- ]Availability(?:[ \t]+Statement)?"
    r"))[ \t]*$",
    re.M,
)


def parse_venue(value: str) -> str:
    key = value.strip().lower()
    resolved = VENUE_ALIASES.get(key, key)
    if resolved not in VENUE_CONFIG:
        valid = ", ".join(PRIMARY_VENUES)
        raise argparse.ArgumentTypeError(f"invalid venue '{value}' (choose from: {valid})")
    return resolved


def _split_terms(cell: str) -> list[str]:
    out = []
    for item in re.split(r"[,;/，；、]+", cell):
        term = item.strip().strip("`\"' ")
        if term and len(term) >= 2 and term.lower() not in ("-", "—", "无", "none", "n/a"):
            out.append(term)
    return out


def load_spec_terms(spec_path: Path | None) -> tuple[list[str], set[str]]:
    """Read (forbidden synonyms, Allowed domain exemptions) from PAPER_SPEC.md."""
    if not spec_path or not spec_path.exists():
        return [], set()
    text = spec_path.read_text(encoding="utf-8", errors="replace")
    banned: list[str] = []
    allowed: set[str] = set()
    lines = text.splitlines()
    ban_col: int | None = None
    allow_col: int | None = None
    in_table = False
    for ln in lines:
        s = ln.strip()
        m_inline = re.match(r"^(?:[-*]\s*)?(?:\*\*)?Allowed(?:\s*(?:domain\s+terms?|领域术语))?(?:\*\*)?[：:]\s*(.+)$", s, re.I)
        if m_inline:
            for t in _split_terms(m_inline.group(1)):
                allowed.add(t.lower())
            continue
        if s.startswith("|") and not in_table:
            headers = [c.strip() for c in s.strip("|").split("|")]
            b_idx = next((i for i, h in enumerate(headers) if re.search(r"禁用|Forbidden|Avoid", h, re.I)), None)
            a_idx = next((i for i, h in enumerate(headers) if re.search(r"Allowed|豁免|允许", h, re.I)), None)
            if b_idx is not None or a_idx is not None:
                in_table, ban_col, allow_col = True, b_idx, a_idx
                continue
        if in_table:
            if not s.startswith("|"):
                in_table, ban_col, allow_col = False, None, None
                continue
            if re.match(r"^\|[\s:\-|]+\|$", s):
                continue
            cols = [c.strip() for c in s.strip("|").split("|")]
            if ban_col is not None and ban_col < len(cols):
                banned.extend(_split_terms(cols[ban_col]))
            if allow_col is not None and allow_col < len(cols):
                for t in _split_terms(cols[allow_col]):
                    allowed.add(t.lower())
    return sorted(set(banned)), allowed


def strip_non_prose(text: str, is_tex: bool) -> str:
    ref_m = re.search(r"(?m)^(?:\\bibliography\{|\\printbibliography|\\section\*?\{References\}|#{1,3}\s+References\s*$|(?:\d+\.?\s+)?References\s*$)", text, re.I)
    if ref_m:
        text = text[: ref_m.start()]
    if is_tex:
        text = re.sub(r"(?<!\\)%.*$", "", text, flags=re.M)
        for env in ("table", "table*", "tabular", "tabularx", "figure", "figure*", "wrapfigure", "wraptable", "algorithm", "algorithm*", "lstlisting", "verbatim", "equation", "equation*", "align", "align*", "gather", "gather*"):
            text = re.sub(rf"\\begin\{{{re.escape(env)}\}}.*?\\end\{{{re.escape(env)}\}}", "\n\n", text, flags=re.S)
        text = re.sub(r"\\caption(?:\[[^\]]*\])?\{(?:[^{}]|\{[^{}]*\})*\}", " ", text)
        text = re.sub(r"\\\[.*?\\\]", " ", text, flags=re.S)
    # Strip ACM front-matter metadata blocks (CCS Concepts / Keywords / Reference Format)
    text = re.sub(
        r"(?ms)^(?:CCS Concepts|Additional Key Words and Phrases|ACM Reference Format)\b.*?(?=\n(?:(?:\d+\.?\s+)?Introduction|#{1,3}\s+\S|\\section)|\Z)",
        "\n\n",
        text,
    )
    # Strip IEEE page-1 editorial and grant footnotes so grant IDs do not pollute Abstract
    text = re.sub(
        r"(?m)^(?:Manuscript\s+received|Received\s+\d+\s+[A-Z][a-z]+\s+\d{4}\b).*?(?:revised|accepted|Date\s+of\s+publication|Grant|supported\s+in\s+part|associate\s+editor)[^\n]*$",
        "",
        text,
        flags=re.I,
    )
    text = re.sub(
        r"(?m)^(?:See\s+https?://www\.ieee\.org/publications/rights|Digital\s+Object\s+Identifier\b|Color\s+versions\s+of\s+one\s+or\s+more\s+of\s+the\s+figures).*$",
        "",
        text,
        flags=re.I,
    )
    text = re.sub(r"(?m)^.*https?://doi\.org/\S+.*$", "", text)
    text = re.sub(r"(?m)^Proc\.\s+ACM\s+Softw\.\s+Eng\..*$", "", text)
    text = re.sub(r"```.*?```", "\n\n", text, flags=re.S)
    text = re.sub(r"(?m)^\|.*\|$", "", text)
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.S)
    text = re.sub(r"(?m)^\s*\d{1,3}\s*$", "", text)
    return text


def clean_for_numbers(prose: str) -> str:
    s = prose
    s = re.sub(r"\\(?:cite[pt]?|ref|eqref|label|autoref|cref)\{[^}]*\}", " ", s)
    s = re.sub(r"\$[^$\n]+\$", " ", s)
    s = re.sub(r"\[[0-9,\s–-]+\]", " ", s)
    s = re.sub(r"\b(?:Section|Sec\.|Table|Tab\.|Fig(?:ure)?\.?|Appendix|App\.|Listing|Algorithm|Alg\.|Eq\.?|Equation|Line|Lines|RQ|Step|Phase|Stage|Tier|CWE|CVE|RFC|ISO|IEEE)\s*[-#:]?\s*[A-Z]?\d+(?:[.\-]\d+)*[a-z]?\b", " ", s, flags=re.I)
    s = re.sub(r"§\s*[A-Z]?\d+(?:\.\d+)*", " ", s)
    s = re.sub(r"\b(?:19|20)\d{2}s?\b", " ", s)
    s = re.sub(r"(?:^|\s)-O[0-3sz]\b|\bx86[-_ ]?64\b|\bARM(?:v\d+|64)\b|\b(?:HTTP|TLS|SSL|SSH|IP|SHA|AES|RSA|UTF|X\.509|OAuth|PKCS)[/\s\-v]*\d+(?:\.\d+)*\b", " ", s, flags=re.I)
    s = re.sub(r"\bv\d+(?:\.\d+)+\b|\b\d+[- ]?(?:bit|bits|page|pages|column|col)\b", " ", s, flags=re.I)
    s = re.sub(r"\b(?:GPT|Llama|Qwen|Claude|DeepSeek|CodeGen|StarCoder|Gemma|Mistral|Gemini)[A-Za-z0-9._\-]*\b", " ", s, flags=re.I)
    return s


def extract_empirical_numbers(prose: str) -> list[str]:
    cleaned = clean_for_numbers(prose)
    nums = re.findall(r"\b\d+(?:,\d{3})*(?:\.\d+)?(?:\s*%|×|x\b)?", cleaned)
    return [re.sub(r"\s+", "", n) for n in nums if not re.fullmatch(r"\d", re.sub(r"\s+", "", n))]


def classify_section_bucket(title: str) -> str:
    t = title.lower()
    if "abstract" in t:
        return "Abstract"
    if "intro" in t:
        return "Intro"
    # Check design/setup/methodology before experiment so Experimental Setup maps to Method unless nested under Eval
    if any(k in t for k in ("design", "setup", "method", "approach", "implement", "architecture", "overview")):
        return "Method"
    if any(k in t for k in ("eval", "experiment", "result", "empirical", "rq", "measurement")):
        return "Eval"
    if "conclu" in t:
        return "Conclusion"
    return "Other"


def split_sections_for_telemetry(prose: str) -> list[tuple[str, str]]:
    matches = list(SPEC_SECTION_PAT.finditer(prose))
    if not matches:
        return [("Body", prose)]
    out: list[tuple[str, str]] = []
    for i, m in enumerate(matches):
        title = (m.group(1) or m.group(2) or m.group(3) or "Section").strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(prose)
        out.append((title, prose[start:end]))
    return out


def analyze_file(path: Path, venue: str, stage: str, spec_banned: list[str], spec_allowed: set[str]) -> dict:
    raw = path.read_text(encoding="utf-8", errors="replace")
    is_tex = path.suffix.lower() == ".tex"
    prose = strip_non_prose(raw, is_tex)

    hard_fails: list[dict] = []
    pending_items: list[dict] = []

    rules = list(HARD_FAIL_RULES)
    for term in spec_banned:
        rules.append(("spec_synonym", rf"\b{re.escape(term)}\b", f"Matched PAPER_SPEC forbidden synonym '{term}'"))

    offset = 0
    for idx, line in enumerate(prose.splitlines(keepends=True), 1):
        s = line.strip()
        if s:
            for cat, rx, note in rules:
                for m in re.finditer(rx, line, re.I):
                    matched_norm = re.sub(r"[-_\s]+", " ", m.group(0).strip().lower())
                    if cat == "scaffolding" and (
                        m.group(0).strip().lower() in spec_allowed
                        or matched_norm in {re.sub(r"[-_\s]+", " ", a) for a in spec_allowed}
                    ):
                        continue
                    if cat == "scaffolding" and re.search(r"pre[-_ ]?regist", m.group(0), re.I):
                        pos = offset + m.start()
                        ctx = prose[max(0, pos - 200) : min(len(prose), pos + 200)]
                        if PREREG_EVIDENCE_RE.search(ctx):
                            continue
                    hard_fails.append({"line": idx, "category": cat, "match": m.group(0), "note": note})
            for cat, rx, note in PLACEHOLDER_RULES:
                for m in re.finditer(rx, line, re.I):
                    item = {"line": idx, "category": cat, "match": m.group(0), "note": note}
                    if stage == "submit":
                        hard_fails.append(item)
                    else:
                        pending_items.append(item)
        offset += len(line)

    plain = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?(?:\{[^}]*\})?", " ", prose)
    plain_no_hdr = re.sub(r"(?m)^#{1,6}[ \t]+.*$", "", plain)
    words = re.findall(r"\b[A-Za-z][A-Za-z0-9'-]*\b", plain_no_hdr)
    total_words = len(words)

    emp_nums = extract_empirical_numbers(prose)
    num_density = round(len(emp_nums) / max(total_words, 1) * 1000.0, 1)

    vcfg = VENUE_CONFIG[venue]
    sec_blocks = split_sections_for_telemetry(prose)
    sec_num_counts: dict[str, int] = defaultdict(int)
    num_non_eval_buckets: dict[str, set[str]] = defaultdict(set)
    prev_bucket = "Other"
    for title, chunk in sec_blocks:
        bucket = classify_section_bucket(title)
        if bucket == "Method" and prev_bucket == "Eval" and "setup" in title.lower():
            bucket = "Eval"
        nums = extract_empirical_numbers(chunk)
        sec_num_counts[bucket] += len(nums)
        if bucket != "Eval":
            for nv in set(nums):
                num_non_eval_buckets[nv].add(bucket)
        prev_bucket = bucket
    cross_sec_repeats = {nv: sorted(bks) for nv, bks in num_non_eval_buckets.items() if len(bks) >= 3}
    p75_alerts = [
        f"{bk}={sec_num_counts[bk]} (>P75 {lim})"
        for bk, lim in vcfg["num_p75"].items()
        if sec_num_counts.get(bk, 0) > lim
    ]

    raw_paras = [p.strip() for p in re.split(r"\n\s*\n|(?=\\paragraph\{)", plain_no_hdr) if len(p.strip().split()) >= 15]
    para_lens = [len(re.findall(r"\b[A-Za-z][A-Za-z0-9'-]*\b", p)) for p in raw_paras]
    para_lens = [w for w in para_lens if w >= 15]
    bands = vcfg["para_bands"]
    para_summary: dict = {"count": len(para_lens)}
    if para_lens:
        med = sorted(para_lens)[len(para_lens) // 2]
        # Skip PDF page-chunk inputs where median block > 280w does not reflect paragraph boundaries
        if med > 280:
            para_summary["note"] = f"PDF page-chunk input (median block {med}w > 280w); paragraph bucketing skipped"
        else:
            s_lo, s_hi = bands["short"]
            m_lo, m_hi = bands["mid"]
            d_lo, d_hi = bands["deep"]
            p_mean = sum(para_lens) / len(para_lens)
            p_std = math.sqrt(sum((x - p_mean) ** 2 for x in para_lens) / len(para_lens))
            para_cv = round(p_std / p_mean, 3) if p_mean > 0 else 0.0
            tofu_runs = 0
            if len(para_lens) >= 5:
                for i in range(len(para_lens) - 4):
                    win = para_lens[i : i + 5]
                    w_mean = sum(win) / 5.0
                    w_std = math.sqrt(sum((x - w_mean) ** 2 for x in win) / 5.0)
                    if w_mean > 0 and (w_std / w_mean) < 0.20:
                        tofu_runs += 1
                tofu_win_pct = round(tofu_runs / (len(para_lens) - 4) * 100.0, 1)
                tofu_alert = (para_cv < 0.35) or (tofu_win_pct > 15.0)
            else:
                tofu_win_pct = 0.0
                tofu_alert = False
            para_summary.update({
                "median_w": med,
                "para_cv": para_cv,
                "short": sum(s_lo <= w <= s_hi for w in para_lens),
                "mid": sum(m_lo <= w <= m_hi for w in para_lens),
                "deep": sum(d_lo <= w <= d_hi for w in para_lens),
                "other": sum(not (s_lo <= w <= s_hi or m_lo <= w <= m_hi or d_lo <= w <= d_hi) for w in para_lens),
                "tofu_win_pct": tofu_win_pct,
                "tofu_alert": tofu_alert,
            })

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", re.sub(r"\s+", " ", plain_no_hdr)) if len(s.split()) >= 4]
    sent_count = max(len(sentences), 1)
    short_openers = 0
    if raw_paras and para_summary.get("note") is None:
        for p in raw_paras:
            first_s = re.split(r"(?<=[.!?])\s+", p.strip(), maxsplit=1)[0]
            if 3 <= len(first_s.split()) < 10:
                short_openers += 1
    short_opener_pct = round(short_openers / max(len(raw_paras), 1) * 100.0, 1) if para_summary.get("note") is None else None
    short_opener_max = vcfg["short_opener_max"]
    comma_and_max = vcfg["comma_and_max"]
    ving_max = vcfg["ving_max"]
    hyph_max = vcfg["hyph_max"]

    comma_and_cnt = sum(1 for s in sentences if re.search(r",\s+and\s+[a-z]", s))
    comma_and_pct = round(comma_and_cnt / sent_count * 100.0, 1)
    dense_paren_sents = sum(1 for s in sentences if len(re.findall(r"(?:\([^)]*\d[^)]*\)|\[[0-9.,\s–-]+\])", s)) > 2)

    ving_openers = 0
    for s in sentences:
        m_v = re.match(r"^([A-Z][a-z]{3,}ing)\b", s)
        if m_v and m_v.group(1).lower() not in NON_GERUND_ING:
            ving_openers += 1
    ving_opener_pct = round(ving_openers / sent_count * 100.0, 1)

    raw_hyphs = re.findall(r"\b[A-Za-z]{2,}-[A-Za-z]{2,}(?:-[A-Za-z]{2,})*\b", plain_no_hdr)
    compound_hyphs = [
        h for h in raw_hyphs
        if not h.lower().startswith(HYPHEN_SKIP_PREFIX) and not HYPHEN_TECH_ID_RE.match(h)
    ]
    compound_hyphen_per_1k = round(len(compound_hyphs) / max(total_words, 1) * 1000.0, 1)

    triplets = 0
    openers2 = [" ".join(s.lower().split()[:2]) for s in sentences]
    for i in range(len(openers2) - 2):
        if openers2[i] and openers2[i] == openers2[i + 1] == openers2[i + 2]:
            triplets += 1

    bare_sig = 0
    for m in re.finditer(r"\bsignificantly\b", plain_no_hdr, re.I):
        ctx = plain_no_hdr[max(0, m.start() - 120) : min(len(plain_no_hdr), m.end() + 120)]
        if not STAT_QUAL_RE.search(ctx):
            bare_sig += 1

    soft_words = Counter(w.lower() for w in SOFT_WATCH_RE.findall(plain_no_hdr))
    em_dashes = len(re.findall(r"—|---", prose))

    return {
        "file": str(path),
        "venue": venue,
        "stage": stage,
        "words": total_words,
        "hard_fails": hard_fails,
        "pending": pending_items,
        "telemetry": {
            "empirical_numbers": len(emp_nums),
            "empirical_num_per_1k_words": num_density,
            "section_num_counts": dict(sec_num_counts),
            "section_num_p75_alerts": p75_alerts,
            "cross_section_repeats_non_eval_ge3": cross_sec_repeats,
            "paragraphs": para_summary,
            "short_opener_lt10w_pct": short_opener_pct,
            "short_opener_max": short_opener_max,
            "short_opener_alert": (short_opener_pct is not None) and (short_opener_pct > short_opener_max),
            "comma_and_pct": comma_and_pct,
            "comma_and_max": comma_and_max,
            "comma_and_alert": comma_and_pct > comma_and_max,
            "ving_opener_pct": ving_opener_pct,
            "ving_max": ving_max,
            "ving_opener_alert": ving_opener_pct > ving_max,
            "compound_hyphen_per_1k": compound_hyphen_per_1k,
            "hyph_max": hyph_max,
            "compound_hyphen_alert": compound_hyphen_per_1k > hyph_max,
            "dense_paren_gt2_sents": dense_paren_sents,
            "isomorphic_triplets": triplets,
            "bare_significantly": bare_sig,
            "em_dashes": em_dashes,
            "soft_watch_words": dict(soft_words),
        },
    }


def collect_targets(target: Path, spec_path: Path | None = None) -> list[Path]:
    if target.is_file():
        return [target]
    spec_resolved = spec_path.resolve() if spec_path else None
    out: list[Path] = []
    for p in sorted(target.rglob("*")):
        if not (p.is_file() and p.suffix.lower() in (".tex", ".md") and ".git" not in p.parts):
            continue
        if spec_resolved and p.resolve() == spec_resolved:
            continue
        if p.name.lower() == "paper_spec.md":
            continue
        out.append(p)
    return out


def print_report(results: list[dict]) -> int:
    total_hard = sum(len(r["hard_fails"]) for r in results)
    for r in results:
        t = r["telemetry"]
        hf = r["hard_fails"]
        pd = r["pending"]
        status = "FAIL" if hf else "PASS"
        print(f"=== [{status}] {Path(r['file']).name} ({r['venue']} | stage={r['stage']} | {r['words']}w) ===")
        if hf:
            print(f"  [HARD FAIL] {len(hf)} item(s) (must clear before submission):")
            for item in hf[:20]:
                print(f"    L{item['line']} [{item['category']}] '{item['match']}' -> {item['note']}")
        else:
            print("  [HARD FAIL] 0")
        if pd:
            print(f"  [PENDING] {len(pd)} item(s) (advisory in draft; Hard Fail in submit):")
            for item in pd[:10]:
                print(f"    L{item['line']} '{item['match']}' -> {item['note']}")
        print("  [SOFT TELEMETRY] (diagnostic only; never chop prose mechanically to game metrics):")
        p75_note = f" | P75 alert: {t['section_num_p75_alerts']}" if t["section_num_p75_alerts"] else ""
        print(f"    - Empirical numbers: {t['empirical_numbers']} ({t['empirical_num_per_1k_words']}/1k w) | sections: {t['section_num_counts']}{p75_note}")
        if t["cross_section_repeats_non_eval_ge3"]:
            print(f"    - Cross-section repeats (non-Eval >=3): {t['cross_section_repeats_non_eval_ge3']}")
        print(f"    - Paragraphs: {t['paragraphs']}")
        op_str = "N/A" if t["short_opener_lt10w_pct"] is None else f"{t['short_opener_lt10w_pct']}%"
        op_flag = " [ALERT]" if t["short_opener_alert"] else ""
        ca_flag = " [ALERT]" if t["comma_and_alert"] else ""
        vi_flag = " [ALERT]" if t["ving_opener_alert"] else ""
        hy_flag = " [ALERT]" if t["compound_hyphen_alert"] else ""
        print(
            f"    - Rhythm & syntax: <10w opener={op_str} (<={int(t['short_opener_max'])}%{op_flag}) | "
            f"', and'={t['comma_and_pct']}% (<={int(t['comma_and_max'])}%{ca_flag}) | "
            f"V-ing opener={t['ving_opener_pct']}% (<={int(t['ving_max'])}%{vi_flag}) | "
            f"compound-hyphen={t['compound_hyphen_per_1k']}/1k w (<={int(t['hyph_max'])}{hy_flag})"
        )
        print(
            f"    - Density & style: >2-paren sents={t['dense_paren_gt2_sents']} | "
            f"isomorphic triplets={t['isomorphic_triplets']} | bare 'significantly'={t['bare_significantly']} | em-dashes={t['em_dashes']}"
        )
        if t["soft_watch_words"]:
            print(f"    - Soft watch words: {t['soft_watch_words']}")
    print("\n[Keep-List Reminder] Preserve legitimate However/Specifically/This means, calibrated hedges, and technical citations (§4.2, Table 3); do not fragment prose to raise CV.")
    return 1 if total_hard > 0 else 0


def main() -> None:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(
        description="Deterministic linter for academic manuscripts (Hard Fail vs Pending vs Soft Telemetry)."
    )
    ap.add_argument("target", type=Path, help="Target .tex/.md file or directory to scan")
    ap.add_argument(
        "--stage",
        choices=("draft", "submit"),
        default="draft",
        help="Check stage: draft ([TODO] is PENDING) or submit (placeholders fail exit 1)",
    )
    ap.add_argument(
        "--venue",
        type=parse_venue,
        default="conf-light",
        metavar="{" + ",".join(PRIMARY_VENUES) + "}",
        help="Venue profile (default: conf-light)",
    )
    ap.add_argument(
        "--spec",
        type=Path,
        help="Optional PAPER_SPEC.md path (loads Forbidden synonyms and Allowed domain exemptions)",
    )
    ap.add_argument("--json", action="store_true", help="Emit machine-readable JSON output")
    args = ap.parse_args()

    spec_banned, spec_allowed = load_spec_terms(args.spec)
    files = collect_targets(args.target, args.spec)
    if not files:
        sys.exit(f"[ERROR] No .tex/.md files found: {args.target}")

    results = [analyze_file(f, args.venue, args.stage, spec_banned, spec_allowed) for f in files]
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        rc = 1 if any(r["hard_fails"] for r in results) else 0
    else:
        rc = print_report(results)
    sys.exit(rc)


if __name__ == "__main__":
    main()
