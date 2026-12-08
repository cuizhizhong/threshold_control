# 新会话接续指引

**更新于 2026-12-08。** 本页只记当前状态、续做清单与近期摘要。项目规则见 [AGENTS.md](../AGENTS.md)，改稿习惯见 [AUTHOR_REVISION_PREFERENCES.md](AUTHOR_REVISION_PREFERENCES.md)；10–11 月旧日志归档于 [SESSION_HANDOFF_before_cleanup.md](archive/20261202_rules_cleanup/SESSION_HANDOFF_before_cleanup.md) 与 [STATUS.md](../paper/revision_notes/STATUS.md)。

## 1. 当前状态

- **分支与提交**：`paper/submission-ready`，已同步推送至 `origin/paper/submission-ready`（前序论文提交为 `d530773`，本轮提交覆盖 12-07/08 补充 S3 精简与 S3.1 润色）。当前 PDF 为正文 31 页、补充 14 页。
- **接手顺序**：读 [AGENTS.md](../AGENTS.md) → 看 `git status` / 相关 `git diff` → 读本页第 2 节续做清单 → 按主 TeX 实际载入路径进目标章节（首次接手另读 [AUTHOR_REVISION_PREFERENCES.md](AUTHOR_REVISION_PREFERENCES.md)）。

<a id="resume"></a>

## 2. 当前续做清单

以下按 2026-12-08 状态记录；接手先核最新 `git status` / `git diff`。“待作者审阅”指技术核验已完成、尚待作者定稿。

| 状态 | 事项 | 证据与接手位置 |
|---|---|---|
| 已提交（12-08），作者已确认 | **补充 S3.1 命题 S3.2 精简与证明润色**：删去命题 S3.2（`prop:sup:rhat`）原第 `(iii)` 条（去掉无引用的 $9/4<\hat r<4$），将 $r_*<\hat r$ 移至命题后改用唯一性概念两句推出（$r=\hat r$ 在 $S=S_{\mathrm{sw}}$ 处有两个全局最小点，对比正文定理 5.3 的证明）；统一 `(i)(ii)` 术语（“恰有两个全局最小点”）；证明统一记号 $\zeta_{\mathrm{sw}}$、用 $a=1+\frac{1}{\zeta_{\mathrm{sw}}-1}\in(3/2,2)$ 直接得 $1<a<\zeta_{\mathrm{sw}}$，并在 `(i)` 处补明 $a\in(1,\zeta)$ 与存在 $\delta>0$ 的连续性论证；保留命题后“在 $S_{\mathrm{sw}}$ 稍上方”的邻域解释。同步更新 `test_new4bg.py`、`test_new4bh.py` 与受控哈希。 | [补充 S3](../paper/supplement_sections/S5_weight_structure.tex)、[test_new4bg.py](../nr_audit/tests/test_new4bg.py)、[test_new4bh.py](../nr_audit/tests/test_new4bh.py)；双份 PDF 两轮编译均 0 警告 0 溢出（正文 31 页、补充 14 页，S3.1 整节恰好完整排在第 7 页、S3.2 自第 8 页起）；`check_tex.py` 0 悬空引用，`text_identity.py` 通过，`nr_audit/tests` 501 项通过。 |
| 已提交（12-08），作者已确认 | **补充 S3.1 节首与引理 S3.1 证明润色**：S3.1 节首改从正文定理 5.3（$0<r\le r_*$）衔接，指明 $r>r_*$ 时定理 5.3 不再保证状态反馈函数连续（第 S3.2 节将证明其出现跳变），但仅隔离控制在 $S>S_{\mathrm{sw}}$ 上仍可保持唯一全局最优，引出最大权重比 $\hat r$ 及引理 S3.1（边界 $S=S_{\mathrm{sw}}$ 全局最优推出所有 $S>S_{\mathrm{sw}}$ 唯一最优）；引理陈述不变，证明中补明 $G=A+rB$、$A(p;\zeta)$ 表达，用 $0\le 1-p/\zeta<1-p/\zeta'$ 严密覆盖 $p=\zeta$ 并分原区间 $[1,\zeta]$ 与新增区间 $(\zeta,\zeta')$ 两段比较。 | [补充 S3](../paper/supplement_sections/S5_weight_structure.tex)；双份 PDF 两轮编译均 0 警告 0 溢出（正文 31 页、补充 14 页，已核看补充第 7 页）；`statement_diff.py --proofs` 仅 `lem:sup:upper-set` 证明变化、8 条陈述 0 变化，`text_identity.py` 与相关 16 项回归测试全部通过。 |
| 已提交（12-08），作者已确认 | **补充 S3 精简（删原表 S1 与 S3.3）**：删去 `S5_weight_structure.tex` 中原表 S1（`tab:joint:weight-transitions`）及 A/A$'$/B/C 字母代号、S3.3《网格与分类》整小节，清理图 S5 图注中的加密点/离散节点工程描述；同步删去正文 6.3 节“各转折权重的数值范围”并在首次引入 $\hat r$ 处补引补充命题 S3.2，清理补充 S6 表 S3（原表 S4）对原表 S1 的引用；更新 `test_new4ao/ba/bg/bh/bi.py` 与受控哈希。补充表编号顺延为表 S1–S3（原表 S2–S4）。 | [补充 S3](../paper/supplement_sections/S5_weight_structure.tex)、[第六章](../paper/sections/06_numerics.tex)、[补充 S6](../paper/supplement_sections/S8_numerics.tex)、`test_new4ao/ba/bg/bh/bi.py`；双份 PDF 两轮编译均 0 警告 0 溢出（正文 31 页、补充 14 页）；`check_tex.py` 0 悬空引用，`text_identity.py` 通过，`nr_audit/tests` 501 项通过。 |
| 已提交（`d530773`），待作者审阅 | 第 5.1 节补候选接触率对应的隔离比例；现命题 5.2 证明补左端点判号（$S>S_c>\bar S$）与两种措施并用区间非空（$S^*>S_c$、$S_{\mathrm{sw}}>S_c$）理由。 | [第五章](../paper/sections/05_quadratic_cost.tex)，`prop:joint:global-structure`；见正文 PDF 第 14–15 页。 |
| 已提交（`d530773`），待作者审阅 | 第 2 章统一新增感染速率表述；补充 S1 写明比例近似与分段进入 $I_q$ 速率界；补充 S4.1 删重复折算说明。 | [第二章](../paper/sections/02_model.tex)、[补充 S1](../paper/supplement_sections/S1_medical.tex)、[补充 S4 源文件](../paper/supplement_sections/S6_xian.tex)；引理仍设 $I_q(0)\le(\kappa_I-1)\eta$；见正文第 6 页、补充第 1–2、10 页。 |
| 保留现状 | 西安权重相图（图 7）、推论 `cor:s1:threshold-infections` 与附录表 `tab:sensitivity` 均保留。 | [第七章](../paper/sections/07_xian.tex)、[第三章](../paper/sections/03_single_control.tex)、[附录 A](../paper/appendices/A_proofs_sensitivity.tex)。 |
| 待作者确定 | 定稿时机、署名与单位、病例数据分发范围、代码仓库固定版本链接。 | 两份主 TeX 仍有占位，见 [NEW_author_inputs.md](../paper/revision_notes/NEW_author_inputs.md)（旧页码须按现稿重定位）。 |
| 留作本地资料 | `nr_audit/fig5_threshold_check/`、`ai/repo_cleanup_candidates_20261118.md`、`ai/成本最优/` 及 66 个未跟踪 14 d 评估 JSON。 | 图 5/7 正式用 `paper/figures/new4bq/`，两图的红色等值线已按跳变两侧的最优分支分别绘制，核验见[本轮记录](../paper/revision_notes/NEW_4bq_phase_uc.md)。本地资料暂不清理不提交。 |

## 3. 最近三轮提交摘要

- **2026-12-08（本轮，已推）补充 S3 精简与 S3.1 润色**：删原表 S1（`tab:joint:weight-transitions`）与 S3.3《网格与分类》、清理图 S5 图注与正文 6.3/补充 S6 引用（6.3 补引补充命题 S3.2）；润色 S3.1 节首与引理 S3.1 证明；精简命题 S3.2（删原 `(iii)`，改用唯一性两句推 $r_*<\hat r$）并润色证明；更新两份 PDF、受控哈希与 5 个回归测试。
- **2026-12-07（`d530773`，已推）第 5 章修订与 NEW-4bq 同步**：重排 5.2 节（命题 5.2 → 定理 5.3）并换用附录 A.3 固定 $S$ 分段导数法；删旧命题 5.4 与命题 5.5(iii)；图 5/7/S5 改画 $u_c^*(S)$（`new4bq/`）；同步第 2、6–8 章与补充材料及两份 PDF。见 [NEW_4bq_phase_uc.md](../paper/revision_notes/NEW_4bq_phase_uc.md)。
- **2026-12-01（`8d90e5b`，已推）第 5.2 节精简**：定理 5.2 合为两条、$r_*$ 性质移定理后；命题 5.3 改高层陈述、端点导数留证明；491 项测试通过。

## 4. 换工具接续提示

> 先读 `AGENTS.md` 与 `ai/SESSION_HANDOFF.md`，再看 `git status` 和目标文件的 `git diff`。用几句话说明当前状态与接手位置，先不改文件，等我下一步指示。
