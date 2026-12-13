# Venue Profiles, On-Site Calibration & Compliance

> Empirically calibrated baseline drawn from published security, systems, and software-engineering articles across IEEE Transactions, Elsevier journals, and two-column/single-column conference proceedings.

## 1. Scope Boundaries

1. **Domain Scope**: Thresholds reflect systems, security, networking, and software-engineering publications. Verify subfield conventions via the on-site calibration steps in §5 when targeting pure theory, graphics, or domain-specific venues.
2. **Word Budget Over Preprint Pages**: Single-column preprint templates (e.g., `elsarticle` on arXiv) often span `22–25` pages for manuscripts that typeset to `9–14` two-column journal pages. Budget `journal-general` length by **main-body word count (`~8,000–14,000` words)** and the target Guide for Authors rather than preprint page counts.
3. **Anti-Pattern Exclusion**: Elevated hyphenation, loose `, and` chains, and revision-round chronology leaks observed in weaker publications are enforced as anti-patterns to avoid, not permissive targets.

## 2. Shared Invariants vs. Venue Profile Differences

**Shared invariants across venues**: visual paragraph median `~77–81w` (P75 `~118w`, P90 `~165w`), paragraph-uniformity check (`para_cv < 0.35` or uniform 5-paragraph windows `> 15%`), sentence median `~18.5–20w`, sentence-initial `V-ing` ceiling `≤ 10%`, section number targets (`Abstract ≤ 4`, `Intro ≤ 10` [Soft `>20`], `Method 0` eval results, `Eval` detail in tables, `Conclusion ≤ 4` [Soft `>6`]), and low passive-voice baseline (`~10–13 / 1k w`).

| Dimension | `conf-light` (Aliases: `conf-2col`, `conf-1col`) | `ieee-trans` (IEEE Transactions) | `journal-general` (Elsevier / General Journals) |
|---|---|---|---|
| **Title & Abstract** | `System/Hook: Mechanistic Subtitle` common; `180–240w` (`1–2` ¶, `8–10`s), gap turn by S2–S3 | Balanced **`50/50` declarative (no colon) vs. `Tool: Mechanism`**; **single-¶** `200–325w` + `Index Terms—` | `Tool: Expansion/Mechanism` or declarative + method subtitle; **single-¶** `175–260w` + `Keywords:` |
| **§1 Roadmap & Related Work** | **Omit** `§1` roadmap (bind `(§4)` to contribution bullets); RW mostly near end | **Omit `§1` roadmap by default** (most modern Trans papers end `§I` at contributions); RW `§II` or end, often with `✓/✗` comparison `TABLE` | Keep concise final `§1` roadmap (`The remainder of this paper...`) when customary; RW often pairs with `✓/✗` or `●/○` feature table |
| **Length & Section Weight** | `~8k–10.5k w` within strict CFP page cap; compact `Method` (`~18%–22%`), substantive `Discussion` | `14–18p` two-column (`~9.5k–11k w`); **self-contained `Method` (`~25%–35%`)**, concise `Discussion` | **`~8k–14k` main-body words**; self-contained `Method` plus dedicated `Discussion / Limitations` |
| **Formal & Eval Pillars** | Baseline matrix, ablations, real-world findings or de-biased replication | **Mandatory runtime/memory/TCB overhead** + parameter-sensitivity curves, cross-dataset/temporal generalization, and Big-$O$ complexity or security analysis | Parameter/scale sensitivity + multi-dataset or large-scale sweeps; embed human-subject IRB, consent, and debriefing inside `User Study` |
| **Agency (`we/our` `/1k w`)** | **`14–22`** (strong `we + plain verb`) | **`8–15`** (`we + plain verb` shares ~40% of subjects with `<System>/<Module> + active verb`) | **`6–15`** (`we + plain verb` + concrete component subjects; avoid passive walls) |
| **`prose_lint.py` Soft Bands** | `, and ≤16%` \| `hyph ≤25/1k` \| `<10w ≤25%` \| `¶ 35–55 / 60–100 / 105–180w` (`conf-1col`: `35–60 / 61–120 / 121–190w`) | `, and ≤16%` \| `hyph ≤30/1k` \| `<10w ≤20%` \| `¶ 35–55 / 56–120 / 121–180w`; formal `Moreover/Furthermore/Additionally` permitted | `, and ≤18%` \| `hyph ≤30/1k` \| `<10w ≤25%` \| `¶ 35–55 / 56–105 / 106–165w` |
| **Declarations & Back-Matter** | Strictly per active CFP (e.g., unpaginated `Ethical Considerations` + `Open Science` / `Artifact`) | **No standalone conference Ethics/Open-Science sections** (fold disclosure & repo URL into body); front-page grant/editorial footnote + optional `ACKNOWLEDGMENT` + `Author Biographies` | Pre-`References` blocks: **`CRediT` + `Declaration of competing interest` + `Acknowledgments` + `Data availability`** (+ GenAI block only if used) |

## 3. Journal-Specific `Mode E1 / E2` Audit Checks

Alongside universal `E1` gates (Claim-to-Raw-Data numerical fidelity, 3-axis citation verification with frozen-`.bib` prose softening, `prose_lint.py --stage submit` zero Hard Fails, and clean LaTeX build), verify four journal items:
1. **Self-Contained Methodology**: every symbol in equations and numbered `Algorithm` blocks is defined inline or in a `Notation` table, and threat/trust assumptions or Big-$O$ complexity bounds match the implementation.
2. **Literature Comparison Matrix**: when `Related Work` sits in `§II` or spans $\ge 4$ tool families, include a qualitative `✓/✗` comparison table or explicit closing contrast paragraph locking the orthogonal gap.
3. **Efficiency, Sensitivity & Generalization**: report runtime/memory/TCB overhead alongside component ablations and hyperparameter-sensitivity or cross-dataset/temporal generalization experiments.
4. **Publisher-Native Packaging**: remove conference-only unpaginated back-matter headers for IEEE Transactions (place disclosures/URLs in body text and add `Index Terms` + `Author Biographies`), or supply `CRediT`, `Competing Interests`, and `Data Availability` before `References` for Elsevier venues.

## 4. Truthful Four-Module GenAI Disclosure & Zero-Scaffolding Firewall

1. **Verify Active Venue Policy First**: Most pre-2027 published papers carry no in-body GenAI writing statement because disclosures were either inapplicable or collected in submission forms. Always check the active CFP or Guide for Authors to determine whether disclosure belongs in the submission portal, a pre-Reference publisher declaration (included **only** when GenAI assisted writing), `Acknowledgments`/Methodology, or an unpaginated conference appendix.
2. **Truthful Four-Module Record (No Preset Human-Percentage Boilerplate)**:
   - **(1) Hypotheses & Study Design**: document human formulation of research questions, threat models, and study protocols (write `"without AI involvement"` **only** when literally true).
   - **(2) Writing & Editorial Polishing**: state human authorship of technical arguments, specify any assistive grammar/polishing use, and confirm line-by-line factual verification by the authors.
   - **(3) Code & Pipelines**: distinguish author-designed core systems and evaluation harnesses from routine scripting assistance, verified by local execution and testing.
   - **(4) Evaluation, Scoring & Ground Truth**: describe models evaluated as **research subjects** in `Methodology/Evaluation`, not the assistive disclosure; when models assist rubric coding or screening, report **only measured** calibration agreement (e.g., Cohen's $\kappa$ against human gold labels) without inventing temperatures or fixed human-share ratios.
3. **Zero-Scaffolding Firewall**: Strip all agent-workflow jargon (`main agent`, `sub-agent`, `Codex review`, `Claude pass`, `prompt template v2`), local paths, internal filenames (`PAPER_SPEC.md`, `Decision Log`), and unregistered `pre-registered` / `composite gate` phrases lacking a public registration ID (e.g., OSF or AsPredicted). Domain terms describing a studied agent or LLM system are exempted via `Allowed` in `PAPER_SPEC.md`.

## 5. Fast 2–4 Exemplar On-Site Calibration

Before freezing `PAPER_SPEC.md` for an unfamiliar journal or conference, inspect **2–4 recent accepted papers** of the same contribution genre from that exact venue and record six items: (1) LaTeX template, page/word ceiling, and blind-review rules; (2) single-block vs. structured abstract range and `Index Terms—` vs. `Keywords:`; (3) `§1` roadmap presence and `Related Work` placement/comparison matrix; (4) canonical domain terms for metrics and threat models (never copy source claims, numbers, or distinctive sentences); (5) expected formal proof, Big-$O$ complexity, sensitivity, or `Threats to Validity` blocks; and (6) mandatory current-cycle back-matter headings.
