---
name: academic-writing-core
description: >-
  Lean, empirically calibrated English academic paper writing, editing, compression, and converged
  auditing engine for IEEE Transactions, archival journals, and computer science conferences.
  Integrates a 1-page PAPER_SPEC contract, 5-step backward authoring, press-conference narrative,
  three-tier de-AI prose defenses, publisher compliance, and zero-dependency deterministic linting.
---

# Academic Writing Core（轻量英文学术写作与收敛审稿单引擎）

## 1. 路由与单引擎边界

1. **单一规则引擎**：若当前任务已显式加载某一特定会议的专属语料技能，则优先由该专属技能接管；其余一切英文期刊与学术会议的起草、润色、压缩与自审，**全程仅启用本技能单一引擎**，切勿同时叠加其他英文写作、去 AI 腔或风格修饰技能，避免多套规则冲突诱发电报体断句或高压缩报告腔。
2. **实证适用基线**：参数标定自安全、网络与系统工程类 IEEE Transactions、Elsevier 期刊及主流计算机顶会正刊实测数据，作为理工科英文论文实证基线，不替代目标刊物当期官方投稿指南（CFP / Guide for Authors）。

## 2. 4 文件资产地图与命令

| 路径 | 核心职责 | 何时加载 |
|---|---|---|
| `SKILL.md` | 路由边界、五级冲突仲裁、`PAPER_SPEC.md` 契约与四大工作模式 | 入口默认加载 |
| `references/prose_and_narrative.md` | 反防御发布会叙事、一至三阶去 AI 防线、跨语种语义守恒、`Keep/Never-Inject`、禁脑补未测机理、禁返修补丁沉积、Matplotlib 出版级预设 | `draft` / `edit` / `compress` 必读 |
| `references/venue_profiles_and_compliance.md` | `ieee-trans` / `journal-general` / `conf-light` 三档差异表、期刊补充核查、出版商合规与四模块 GenAI 披露、2–4 篇范文现场校准法 | 选刊定结构、`draft`、`audit` 必读 |
| `scripts/prose_lint.py` | 零依赖确定性扫描：分离零误报 `Hard Fail` 与分刊 `Soft Telemetry` | `draft` 收尾、`edit` 前置、`audit` (E1) 必跑 |

```bash
python3 scripts/prose_lint.py main.tex --venue ieee-trans --spec PAPER_SPEC.md                    # 起草/润色期（[TODO] 仅报 PENDING）
python3 scripts/prose_lint.py main.tex --venue journal-general --spec PAPER_SPEC.md --stage submit # 提交期 E1 硬门禁
python3 scripts/prose_lint.py sections/ --venue conf-light --spec PAPER_SPEC.md --stage submit     # 目录扫描（自动跳过 PAPER_SPEC.md）
```

## 3. 五级冲突仲裁与 1 页 `PAPER_SPEC.md` 契约

**唯一仲裁顺序**：`① 事实/数值/引用/不确定度守恒 > ② PAPER_SPEC.md 术语与配额 > ③ 当前 Venue Profile 实证规律 > ④ 零脚手架、零返修痕迹与出版商合规硬检 > ⑤ 局部清理（0 命中即 no-op，最多 ≤2 pass）`

动笔前先在论文项目根目录拟定 **≤1 页 `PAPER_SPEC.md`** 并由人类作者确认锁定，跨会话共享同一真相源：
1. **Fig. 1 逻辑闭环与真实工程锚点**：动机缺口 → 核心机制 → 实验图表兑现（逻辑不闭环不动笔）；由人类预填若干**真实一手工程标识符/样例/失败片段**供正文具象锚定，严禁模型为“生动感”虚构案例。
2. **唯一术语表（供 `--spec` 检查）**：锁定核心概念唯一标准术语、`Forbidden` 禁用同义词，以及 `Allowed` 领域正当术语（如研究多智能体系统时豁免 `main agent`/`sub-agent` 脚手架检查）。
3. **数字账本与分节定量目标**：主表数字绑定原始结果文件、刻度与分母口径；分节实证数对齐中位数目标：`Abstract ≤4`｜`§1 Intro ≤10`（超 P75 `20` 仅 Soft 提示）｜`§Method 0` 个评测结果数｜`§Eval` 细数入表、正文节制单句多组括号｜`§Conclusion ≤4`（超 P75 `6` 仅 Soft 提示，禁复读主表）。
4. **主张边界与 `Decision Log`**：3–4 条核心主张绑定图表号、显式 Non-Goals（集中归入 Limitations / Threats to Validity），以及人类已裁决的 `[WONTFIX]` 项（后续 `E2` 全板块自动豁免，禁止重复质疑）。

## 4. 四大工作模式

- **`draft`（五步倒着写 + 改稿二分法）**：分章独立会话按 `① §Evaluation/Experiments（先锁主表、消融、敏感性、泛化与开销；补跑实验直接按逻辑归位，不留补丁痕迹） → ② §Method/Design（按 Profile 自包含展开核心机制、符号或复杂度，次要细节归附录） → ③ §System/Threat Model（依实测划定假设边界） → ④ §Background/Related Work（直指旧路线机理缺口，期刊按需配 ✓/✗ 对比表） → ⑤ §1 Intro + Title/Abstract + §Conclusion（五点对齐、渐进披露零复读）` 推进。按 Profile 自然轮换 `we + plain verb` 与系统构件主动主语，避免 `V-ing` 句首堆叠与单句 `≥3` 个复合连字符定语；未测数字标 `[TODO: ...]`（严禁编造数字），聚合差值**严禁脑补未实测的子机理**。逻辑或结构调整时先冻结事实与 `\cite{}` 再**整段重写**；`E1` 单个数字/引文/禁词硬错执行**原位精准替换**。
- **`edit`（受保护原位润色与止损）**：严格保护公式、`\cite{}`/`\ref{}`/宏、实测数值、`[TODO]` 与 `Keep List` 限定词。先跑 `prose_lint.py --venue <profile>`：无硬伤且无明显三阶压缩腔或返修痕迹时直接输出 **`0-pass no-op`**；确需修改时上限 **`≤2 pass`**，严禁为刷 Soft 指标机械拆短正常长句；`.tex` 改毕确认编译零新增 undefined 引用。
- **`compress`（保证据瘦身）**：优先砍除教科书背景常识、空洞路标句、跨节重复报数与同义复述，将次要证明与超参详表移入附录/补充材料；严禁删减核心基线、消融/敏感性/开销铁证、威胁模型前提与分母披露，严禁用负 `\vspace`、`savetrees` 或改页边距挤版面。
- **`audit`（`E1` 确定性硬检 + `E2` 顾问式收敛审稿）**：
  - **`E1`（投稿前默认，零上下文单次跑，不打分、清零即停）**：仅传入稿件、原始结果文件与 `PAPER_SPEC.md`，清零四道硬门禁：① *Claim-to-Raw-Data* 数值/算术/分母/摘要边界一致性（表文数字笔误在此原位清零，不留入 `E2` 升格）；② *三轴引用核真*（存在性、正式版元数据、上下文支撑；`.bib` 冻结期启用「引用冻结柔化原则」仅柔化正文表述）；③ `prose_lint.py --venue <profile> --spec PAPER_SPEC.md --stage submit` **`Hard Fail = 0`**；④ *出版商与 CFP 硬合规*（页限、匿名或实名 Author Bio、IEEE vs Elsevier 必需声明、当期 CFP 四模块 GenAI 披露位置、矢量图 `pdf.fonttype=42`、编译零 undefined）。
  - **`E2`（上限 2 轮，永不自动改稿）**：先读 `Decision Log` 豁免全部 `WONTFIX` 项（**第 2 轮严禁递补凑满 5 条新次要意见**）。按序输出：`1. Summary`（2–3 句零形容词）→ `2. Strengths`（≤3 条挂图表）→ `3. Weaknesses`（**≤5 条**，首条裁定新颖性，按 `[致命]→[重要]→[次要]` 附修法；**无真致命伤须显式写 `0 条 [致命]`，禁强凑拒稿点**）→ `4. Questions`（3–5 条）→ `5. Missing Experiments`（**≤3 条**）→ `6. Verdict & Human Decisions`（给出 `Reject / Borderline / Accept / Strong Accept` 四档枚举［含 `[TODO]` 稿件禁打档，改列量化达标门槛］+ **3–5 条 `[ACCEPT / WONTFIX]` 人类决策项**）→ `7. Top-3 Highest-Gain Actions`。`E1` 清零且篇幅达标即锁定交稿。
