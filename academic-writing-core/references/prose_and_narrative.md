# Academic Prose, Narrative & De-AI Reference

> Self-contained prose, narrative, and figure rules calibrated on published security, systems, and software-engineering conference and journal papers. Apply as a single style engine without stacking parallel rewriting rule sets on the same manuscript.

## 1. Evidence-Led Narrative & Claim Narrowing

Treat the manuscript as a technical presentation anchored on reproducible results rather than a project log or self-audit.

1. **Storyline Follows the Strongest Evidence**: Base problem framing, contribution ordering, and headline claims on completed measurements. When results contradict the initial hypothesis, re-anchor the scope and title/abstract when freezing `PAPER_SPEC.md` instead of patching a weak claim downstream.
2. **Verdict First, Evidence Attached**: Open paragraphs with a clear technical judgment or comparison backed immediately by `(Table N / Fig. N / §X)` data, formal properties, or concrete system behavior. Omit chronological debugging or trial-and-error logs.
3. **Handling Partial or Unfavorable Results**:
   - Verify universal, superlative, and statistical terms (`all`, `consistently`, `first`, `exploitable`, `significantly`) against every table cell and statistical test (`p`-value or effect size).
   - Drop tangential experiments that neither test the core mechanism nor rule out plausible confounders.
   - Narrow claim boundaries (`leads on 8 of 10 targets`) or center the comparison on the measured winning axis (e.g., trusted computing base size, cross-language coverage, zero binary modification, or stage latency).
   - Report local disadvantages clinically in one factual sentence plus one structural cause (*"Stage 1 eliminates false negatives at the cost of higher initial false positives."*). Ban `"unfortunately"`, `"merely"`, `"to some extent"`, `"may potentially"`, `"we simply"`, `"preliminary attempt"`, and apologetic parentheticals `(though admittedly slow)`.
   - Consolidate scope bounds in `Limitations`, `Discussion`, or `Threats to Validity` (`Boundary → Quantified Impact → Concrete Next Step`). Add no surprise self-negation in `Conclusion`, and use `"To the best of our knowledge"` at most once for a narrowly scoped claim.

## 2. Three-Generation De-AI Defense

1. **Gen-1 Inflated Lexicon**: Multi-word clichés (`a testament to`, `ever-evolving landscape`, `paradigm shift`, `game-changing`, `beacon of`) are hard-blocked. Single-word inflators (`delve`, `meticulously`, `intricate`, `intricately`, `groundbreaking`, `paramount`, `seamlessly`, `underscores`, `remarkably`, `pivotal`, `effortlessly`, `tapestry`, `commendably`, `multifaceted`, `revolutionize`) are reported by `prose_lint.py` as Soft Watch diagnostics (`crucial` is exempt); replace one only when it inflates an unmeasured claim rather than specifying an operation or delta.
2. **Gen-2 Staccato Overcorrection**: Avoid `<10`-word aphoristic paragraph openers above `20%` (`ieee-trans`) or `25%` (`journal-general` / `conf-light`). Delete staged reversals (`"It is not X; it is Y"`), announcement colons (`"The answer is simple:"`, `"The key insight is this:"`), subjectless fragments, anthropomorphic dataset/step subjects (*"The natural set shows..."* → name the evaluation or module), and negative meta-commentary (*"No model is involved in this section."*). Keep `12%–20%` short sentences ($\le 12$w) as complete verdicts or signposts; paired `>35`w mechanism sentences are normal, while runs of $\ge 3$ nested `>40`w sentences should be split.
3. **Gen-3 Compressed Reportese**:
   - Keep sentence-initial `V-ing` gerund subjects $\le 10\%$ (published median `1%–3%`): write `"We evaluated ToolX on 50 parsers and identified..."` rather than `"Evaluating ToolX on 50 parsers uncovers..."`.
   - Maintain natural active agency: conferences favor `we + plain verb` (`we/our` `14–22 / 1k w`), whereas journals (`6–15 / 1k w`) split active subjects between `we + plain verb` and named components (`"The analyzer prunes..."`, `"ToolX flags..."`), reserving passive voice (`~10–13 / 1k w`) for target internals.
   - Never stack $\ge 3$ modifiers before a noun; keep compound hyphens below `25 / 1k w` (conferences) or `30 / 1k w` (journals), and keep `, and` independent-clause joins within `16%` (`18%` in `journal-general`) using exact connectors (`because`, `whereas`, `while`, `so that`).
   - Build each Method and Evaluation paragraph around **one** mechanism or concrete engineering anchor from `PAPER_SPEC.md` rather than compressing four pipeline stages into an Abstract-like summary.

## 3. Semantic Invariants, Progressive Numbers & Guardrails

1. **Four Semantic Rules**: (a) *One concept, one term*—enforce the `PAPER_SPEC.md` glossary without synonym cycling (`alerts / warnings / reports`); (b) *Clean topic breaks*—interrupt $\ge 6$ consecutive tail-to-head noun-echo paragraphs with a fresh lead under `\paragraph{Title.}` or `\textbf{Title.}`; (c) *No isomorphic triplets*—vary or merge three consecutive identical sentence skeletons without dropping facts; (d) *Fact-frozen rewrites*—freeze quantities, qualifiers, exclusions, and `\cite{}` bindings before rewriting any paragraph.
2. **Progressive Number Disclosure**: **Abstract** $\le 4$; **§1 Introduction** $\le 10$ (Soft prompt `>20`); **Method/Design** `0` evaluation result numbers (architecture constants only); **Evaluation** places exhaustive cells in tables/figures while prose gives a table-lead sentence, headline contrast, mechanism, and outliers (no row-by-row recitation); **Conclusion** $\le 4$ (Soft prompt `>6`), zero new numbers. Vary analytical roles across sections (scale → contrast → mechanism → consequence).
3. **Keep vs. Never Inject**:
   - *Keep*: `However,` (never two consecutive paragraph openers), `In contrast,`, `Specifically,`, `Therefore,`, `This means`, `First / Second / Finally`, formal additive connectors (`Moreover / Furthermore / Additionally`), single calibrated hedges (`likely`, `suggests`), technical parentheses `(§4.2, Table 3)`, RQs, defined-term repetition, and `PAPER_SPEC.md` `Allowed` domain nouns (`agent`, `pipeline`, `harness`, `oracle`).
   - *Never inject*: unmeasured numbers, paths, versions, or examples absent from `PAPER_SPEC.md`; manufactured stakes (*"now more than ever"*); unrecorded foils; performed candor (*"to be honest"*); dramatic em-dashes; or chopped fragments. Mark missing measurements as `[TODO: ...]`.
4. **Two Integrity Guardrails**:
   - *No fabricated sub-mechanisms*: when an ablation or comparison reports only an aggregate delta without sub-class instrumentation, explain strictly the known algorithmic or implementation difference—never invent unmeasured sub-class convergence rates or internal causal stories.
   - *No revision-patch sediment*: fold supplementary experiments into the subsection or RQ they answer; strip reviewer-response prefixes (*"To further address reviewers' concerns..."*) and revision-chronology splits (*"revised E1 rerun vs. original E3 suite"*).

## 4. Self-Contained Publication Figure Preset (Matplotlib)

- **Palette & Encoding**: Use the colorblind-safe Okabe-Ito palette (`#0072B2`, `#D55E00`, `#009E73`, `#CC79A7`, `#E69F00`, `#56B4E9`, `#333333`) paired with triple redundant encoding (color + linestyle + marker) for grayscale legibility.
- **Vector Typography**: Set `mpl.rcParams['pdf.fonttype'] = 42` and `mpl.rcParams['ps.fonttype'] = 42`; size figures to target column width (`3.4–3.5 in` single-column, `7.0 in` double-column) with `8–10 pt` labels and export vector `.pdf`.
- **Clean Layout & Tables**: Use `constrained_layout=True`, strip top/right spines, place shared legends concisely above multi-panel grids (`(a)`, `(b)`), write self-contained `2–4`-sentence captions, and format tables with `booktabs` (`\toprule`, `\midrule`, `\bottomrule`, zero vertical rules, uniform decimal precision).
