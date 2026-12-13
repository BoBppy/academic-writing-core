# academic-writing-core

A lean, self-contained academic paper writing, de-AI prose editing, compression, and deterministic linting skill for AI coding agents (Antigravity, Claude Code, Codex, OpenCode).

Calibrated on published computer science papers across **IEEE Transactions**, **Elsevier archival journals**, and **major CS conferences**, `academic-writing-core` acts as a single unified engine that prevents multi-round LLM audit-patch bloat, tofu-block paragraphs, cross-section number repetition, second-order telegraphic prose, and third-order gerund/hyphen compression.

## Architecture (4 Files, Zero External Dependencies)

```text
academic-writing-core/
├── install.py                                        # Cross-agent installer
├── LICENSE                                           # MIT License
├── README.md
└── academic-writing-core/                            # Installed skill payload (strictly 4 files)
    ├── SKILL.md                                      # Routing, 5-level arbitration, PAPER_SPEC & 4 modes
    ├── references/
    │   ├── prose_and_narrative.md                    # Anti-defensive framing, 3-tier de-AI rules & figure preset
    │   └── venue_profiles_and_compliance.md          # Venue profiles, publisher compliance & GenAI disclosure
    └── scripts/
        └── prose_lint.py                             # Zero-dependency deterministic linter (Hard Fail vs Soft Telemetry)
```

## Quick Install

```bash
git clone https://github.com/BoBppy/academic-writing-core.git
cd academic-writing-core

python3 install.py --list                             # Check target paths & installation status
python3 install.py antigravity claude                 # Install globally for Antigravity and Claude Code
python3 install.py all                                # Install globally for all supported agents
python3 install.py claude --project /path/to/paper    # Install at project level only
```

## Workflow Modes

1. **`draft` (5-Step Backward Authoring)**: Freezes a 1-page `PAPER_SPEC.md` (canonical terminology, `Allowed` domain terms, real engineering examples, section number budgets, and `Decision Log`), then drafts in evidence-first order: `Evaluation → Method/Design → System/Threat Model → Background/Related Work → Introduction/Abstract/Title/Conclusion`.
2. **`edit` (Protected In-Place Polishing)**: Preserves equations, `\cite{}`/`\ref{}`, measured numbers, `[TODO]` placeholders, and calibrated epistemic qualifiers; returns `0-pass no-op` when clean and caps revisions at `≤2` passes.
3. **`compress` (Evidence-Preserving Shortening)**: Trims textbook background, throat-clearing signposts, and cross-section number repetition without weakening ablations, threat-model bounds, or denominator transparency.
4. **`audit` (`E1` Deterministic Hard Audit + `E2` Converged Review)**:
   - **`E1`**: Zero-context check clearing Claim-to-Raw-Data mismatches, 3-axis citation verification, `prose_lint.py --stage submit` Hard Fails, and publisher/CFP compliance.
   - **`E2`**: Capped at 2 rounds (never auto-edits), respects `Decision Log` `[WONTFIX]` boundaries without backfilling minor nitpicks, outputs `0 [Fatal]` when no fatal flaw exists, and surfaces 3–5 `[ACCEPT / WONTFIX]` decisions for human sign-off.

## Deterministic Linter (`prose_lint.py`)

Runs purely on the Python 3 standard library with zero model calls:

```bash
# Draft stage ([TODO] reported as PENDING, exit code 0 if no Hard Fails)
python3 academic-writing-core/scripts/prose_lint.py main.tex --venue ieee-trans --spec PAPER_SPEC.md

# Submission stage (Mode E1: residual [TODO]/[Rn], scaffolding, patch/revision leaks, or forbidden synonyms exit 1)
python3 academic-writing-core/scripts/prose_lint.py main.tex --venue journal-general --spec PAPER_SPEC.md --stage submit

# Supported venue profiles: ieee-trans | journal-general | conf-light | conf-2col | conf-1col
python3 academic-writing-core/scripts/prose_lint.py sections/ --venue conf-light --spec PAPER_SPEC.md --stage submit
```

## License

Released under the [MIT License](LICENSE).
