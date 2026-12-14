> 2026-12-12 整理前的历史快照，仅供追溯。原有相对链接已按归档位置调整。现行规则见[仓库根目录](../../../AGENTS.md)。

# AGENTS.md

本文件是本仓库唯一现行项目规则，供 **Codex、Antigravity、Claude Code**（`CLAUDE.md` 指向本文件）共同遵守。子目录历史 `AGENTS.md` 一律作废。

- **日常配合**：写作习惯与实例见 `ai/AUTHOR_REVISION_PREFERENCES.md`；当前工作树与续做起点见 `ai/SESSION_HANDOFF.md`。
- **历史追溯**：整理前完整规则（含 `N1–N67` 与 R1–R7/NR，供旧收据按条款号查原文）归档于 `ai/archive/20261202_rules_cleanup/AGENTS_before_cleanup.md`；历轮汇总见 `paper/revision_notes/STATUS.md`；110 条历史会话索引见 `.agents/skills/threshold-control-memory/SKILL.md`。

## 1. 稿件结构与文件映射

- **阶段与目标**：分支 `paper/submission-ready`，目标为 *Bulletin of Mathematical Biology* 类英文期刊。当前先完成中文稿逐字定稿；未经作者启动，**不英译、不自动 `git push`、不更新 `main`**。
- **现行题目**：《基于医疗容量的阈值策略下接触与追踪隔离的最优控制》（“医疗容量”仅用于题目及摘要/引言“依据医疗容量选取的阈值”，正文用“医疗资源承载能力”，不写“ICU 约束”）。
- **正文（8 章 + 2 附录）**：主文件 `paper/flatten_curve_analysis_cn.tex`，载入 `sections/01_introduction`（引言）、`02_model`（模型与阈值策略）、`03_single_control`（仅隔离控制）、`04_joint_control`（联合控制）、`05_quadratic_cost`（成本最优控制）、`06_numerics`（联合控制的数值结果）、`07_xian`（西安参数情景）、`08_discussion`（结论与讨论，不分小节）；附录为 `appendices/A_proofs_sensitivity`（证明，按章并成 3 节）与 `B_control_cost`（成本积分）。
- **补充材料（6 节，显示节号与源文件旧编号不同）**：主文件 `paper/flatten_curve_supplement_cn.tex`，载入顺序：S1 `S1_medical`（阈值与医疗需求）、S2 `S2_single_control`（仅隔离控制补充）、S3 `S5_weight_structure`（权重结构补充）、S4 `S6_xian`（西安算例补充）、S5 `S7_return`（隔离易感者解除隔离）、S6 `S8_numerics`（数值方法与核验）。`S3_inflection.tex`、`S4_explicit_control.tex` 仅存档不 `\input`，勿删。

## 2. 可写边界与红线

- **可写**：`paper/`、`nr_audit/`（新核验/绘图入口与测试）、根 `AGENTS.md`、`README.md`、`ai/`。
- **只读**：`reproducibility/`、`r7_return/`、`code/`、`scenario1_*`、`c0_sensitivity/`、`xian_*`、`joint_control/`、`真实数据/`、`refs/`、历史图件与历史收据；不改历史参照数，不放宽容差凑测试。
- **数学与数据锁定**：定理类陈述的**数学含义**（假设、结论、量词、严格与非严格）、证明逻辑、参数、初值与既有表值冻结。遇实质数学疑问或需改含义/新算/重绘/新增文献，停下列出差异、依据与草案交作者裁定。
- **西安阈值防坑**：`nr_audit/params.py` 中 `XIAN.eta` 保持 $0.002N$（历史测试依赖）；现稿设计阈值 $\eta = 0.001N$ 须在脚本中派生使用，勿改 `params.XIAN`。
- **已全删勿重开**：能力约束、显式控制族、人口缩放命题、退出下界命题（第 7.3 节保留简短推导与 TDINN 对比，不单列主线命题）、$J_c, J_q$ 与分项累计感染符号。
- **已确认保留**：3.2 节拐点留正文、图 7（西安相图）留正文、$\Delta S_q$、$\theta = 0.001$ 与 $I + I_q$ 口径、摘要保留“均含有”且不加“不回流”。

## 3. 现行术语与记号

| 现行写法 | 说明 / 不再用 |
|---|---|
| 纳入密切接触者追踪与隔离的 SIR 型模型 | 不用“SIQR 模型” |
| 常规控制 / 加强干预 | 正文、附录、补充统一“常规控制”；“常规措施”仅留摘要、引言与 2.2 定义句；不用“强化干预”“退出强化控制” |
| 临界易感者人数 $S_c$ | 2.2 节定义；不用“常规传播临界值”“群体免疫阈值”（引他人 SIR 除外） |
| 状态反馈函数 $c_c, q_c$ 与取值 $c_c(S), q_c(S)$ | 不简称“状态函数”；函数对象用 $c_c$，状态取值或含 $S$ 式用 $c_c(S)$ |
| 平衡条件 / 几乎处处 | 2.3 节阈值期平衡式称“平衡条件”；控制等式与不等式沿用定义 2.1 的几乎处处约定，涉及积分零集、可测选择或逐点结论时保留必要量词 |
| $q_1$、$r_*(b)$、$c_{\mathrm{D}}, q_{\mathrm{D}}$、$S_{\mathrm{sw}}$ | $q_1$ 替代旧 $q_{\max}$；$r_*$ 替代旧 $r_{\mathrm{cont}}$；$c_{\mathrm{D}}, q_{\mathrm{D}}$ 替代旧 $c_{\mathrm{TDINN}}, q_{\mathrm{TDINN}}$；$S_{\mathrm{sw}}$ 保留 |
| 累计感染 $I_{\mathrm{cum}}(T)$ / 速率 | 含进入 $I, I_q$ 新增感染、不含初始感染者，不用“累计新增感染”；仓室转移统称“速率”不用“流量” |
| 解除隔离（返回社区） | 替代旧词“回流”；退出只恢复 $(c_0, q_0)$，不额外释放隔离易感者 |

## 4. 改稿分寸与双工具协作

- **区分解释与写入**：作者问“为什么 / 对不对”时只对照现稿解释，不改文件；明确要求写入再动笔。逐句审稿先定段落、给“原句/改句/理由”对照表，确认后写入（作者授权整章直写按指示办）。
- **编号与排版**：引用章节、定理、公式、图表编号前**必查最新 `.aux` 或 PDF**，严禁顺数源码。稿件不出现任务号、审稿人或内部审计语；保留机制句，去多余防御词；用 `\label`/`\ref`/`\eqref`，不删被引用标签；推论/注记用 `corollaryn`/`remarkn`；参考文献 `sorting=none`，新增文献须核元数据与原文，优先已发表英文文献。
- **Codex 与 Antigravity 轮流写入**：共用工作树但**禁止同时写入**。交接前保存文件、结束编译测试，有进展则更新 `ai/SESSION_HANDOFF.md`；接手方先看 `git status`、`git diff` 与 `SESSION_HANDOFF.md`，再读目标段落。整章审完按显式路径合并做本地提交（两份 PDF 随 `.tex` 同步编入）；规则整理不与论文改动混提。

## 5. 环境与分级核验

- **Python**：`E:/anaconda/envs/thesis/python.exe`，设 `PYTHONIOENCODING=utf-8`、`PYTHONUTF8=1`（不用 `conda run`）。
- **编译**：PowerShell 运行 `powershell -NoProfile -ExecutionPolicy Bypass -File paper\build.ps1`（不用 Git Bash；Acrobat 锁文件时勿强杀）。
- **按改动规模核验**（`--old` 用上轮提交如 `<commit>:paper/flatten_curve_analysis_cn.tex`）：
  1. **局部措辞**：核对上下文；只检查受控 `.tex` 哈希时运行不带参数的 `nr_audit/text_identity.py`，若改到受控 `.tex`，先核对现有 `git diff`、确认纳入本轮的变更后再跑 `--refresh-current`。
  2. **公式/定理/证明/标签**：跑 `paper/tools/check_tex.py`（双主文件）与 `paper/tools/statement_diff.py`（加 `--proofs`）。
  3. **整章收尾/提交前**：编两份 PDF 至 0 警告并看受影响页，跑 `E:/anaconda/envs/thesis/python.exe -m pytest nr_audit/tests -q -p no:cacheprovider --basetemp=paper/tmp/<本轮独用目录>`（大阶段含 `nr_audit/return_optimal_control_14d`，测试前记录相关跟踪文件状态，测后只撤销本次测试产生的改动，勿盲目 `git restore` 覆盖既有未提交修改）。投稿待定项见 `paper/revision_notes/NEW_author_inputs.md`。
