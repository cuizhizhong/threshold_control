# 新会话接续指引

**更新于 2026-12-07。** 本页只记当前状态、续做清单与近期摘要。项目规则见 [AGENTS.md](../AGENTS.md)，改稿习惯见 [AUTHOR_REVISION_PREFERENCES.md](AUTHOR_REVISION_PREFERENCES.md)；10–11 月旧日志归档于 [SESSION_HANDOFF_before_cleanup.md](archive/20261202_rules_cleanup/SESSION_HANDOFF_before_cleanup.md) 与 [STATUS.md](../paper/revision_notes/STATUS.md)。

## 1. 当前状态

- **分支与提交**：`paper/submission-ready`，最近论文提交与 `origin/paper/submission-ready` 为 `8d90e5b`（2026-12-01 第 5.2 节精简），其上本地有一笔规则整理提交（不涉论文正文）。当前工作树含 12-03/04 修订与 12-07 NEW-4bq 改动（未提交）。当前 PDF 为正文 31 页、补充 14 页。
- **接手顺序**：读 [AGENTS.md](../AGENTS.md) → 看 `git status` / 相关 `git diff` → 读本页第 2 节续做清单 → 按主 TeX 实际载入路径进目标章节（首次接手另读 [AUTHOR_REVISION_PREFERENCES.md](AUTHOR_REVISION_PREFERENCES.md)）。

<a id="resume"></a>

## 2. 当前续做清单

以下按 2026-12-07 工作树记录；接手先核最新 `git diff`。“待作者审阅”指技术核验已完成、尚待作者定稿。

| 状态 | 事项 | 证据与接手位置 |
|---|---|---|
| 工作树已有，作者已确认（12-07） | **第 5.3 节命题 5.5 精简**：删去命题 5.5（`prop:joint:weight-monotone`）原 (iii) 及附录 A.3 对应证明；命题改按 $r=w_q/w_c>0$ 仅陈述两条（保留“固定 $r$ 时”与“在允许区间上”），命题后解释段拆准式 (4.1) 与定理 4.3 依据；同步删去第 6.3、7.2 节中 $r=1$ 节省百分比及 $r\le 1$ 成本外推句，更新 `test_new4az.py`、`test_new4bk.py`、`test_new4ba.py` 与受控哈希。 | [第五章](../paper/sections/05_quadratic_cost.tex)、[附录 A.3](../paper/appendices/A_proofs_sensitivity.tex)、[第六章](../paper/sections/06_numerics.tex)、[第七章](../paper/sections/07_xian.tex)、[test_new4az.py](../nr_audit/tests/test_new4az.py)、[test_new4bk.py](../nr_audit/tests/test_new4bk.py)、[test_new4ba.py](../nr_audit/tests/test_new4ba.py)；双份 PDF 两轮编译均 0 警告 0 溢出（正文 31 页、补充 14 页）；`nr_audit/tests` 501 项通过。 |
| 工作树已有，作者已拍板（选 A） | **NEW-4bq（12-07）**：正文图 5（`Main6`）、图 7（`Main8`）及补充图 S5（`S6`）背景统一改画接触归一化强度 $u_c^*(S)=1-c_c^*(S)/c_0$（色标 $[0,0.8]$，由既有只读缓存换算，不加色柱顶部标题；红色等值线按全局最优分支计算，西安剖面与跳变直接读取经校验存档），补充图 S4（`S4`）同步去掉色柱顶部标题并在图注标明 `(a)–(d)`、$I_{\mathrm{cum}}(t_{\mathrm{end}})$ 与单位，输出 `paper/figures/new4bq/`；删去原命题 5.4（`prop:joint:terminal-allocation`）及其附录 A.3 证明，更新第 6.3（含 $S>S_c$、随 $r$ 不减、退出恢复 $c_0$ 与“以下讨论 $r\ge1$”）、7.2、8 章与补充 S2/S3 文字/图注及回归测试。5.3 节两命题顺延为命题 5.4、5.5。 | [plot_new4bq_phase_uc.py](../nr_audit/plot_new4bq_phase_uc.py)、[new4bq_phase_uc.json](../nr_audit/results/new4bq_phase_uc.json)、[NEW_4bq_phase_uc.md](../paper/revision_notes/NEW_4bq_phase_uc.md)、[test_new4bq.py](../nr_audit/tests/test_new4bq.py)；正文 31 页、补充 14 页（均 0 警告 0 溢出，已核看正式第 18、19 页与补充第 6 页）；`nr_audit/tests` 501 项通过（含按跳变分支绘制等值线的 4 项回归）。 |
| 工作树已有，作者已定稿 | 附录 A.3 连续结构定理（现定理 5.3，原定理 5.2）换用“固定 $S$、$\widehat\zeta=4/\sqrt r$ 分段导数法”（删引理 A.2 `lem:proof:fold-free` 及旧驻点曲线法，结尾引定理 4.1(i) 闭环唯一性）；12 月 4 日按审定意见润色第一步 $\widehat\zeta$ 引入顺序、情形二参考状态动机与后置二次式判号、一二步衔接，同步更新 `test_new4bd.py` 措辞断言与补充 S6 第 9 行。 | [附录 A.3](../paper/appendices/A_proofs_sensitivity.tex)、[test_new4bd.py](../nr_audit/tests/test_new4bd.py)、[补充 S6](../paper/supplement_sections/S8_numerics.tex)；见正文 PDF 第 29–30 页、补充第 13 页。 |
| 工作树已有，作者已确认 | 第 5.2 节对调原命题 5.3 与原定理 5.2（现为**命题 5.2** `prop:joint:global-structure` → **定理 5.3** `thm:joint:cost-structure`），两条陈述及命题证明逐字不变；节首由 $\Phi(S,c_0)$ 零点引出切换状态 $S_{\mathrm{sw}}$，合并两端点一阶机制，定理前过渡区分控制几乎处处唯一与逐状态最小点唯一且连续；补充命题 S3.4 一段紧随定理 5.3（12 月 4 日改明 $r_*$ 为状态反馈函数在 $(S_c,\infty)$ 上连续的最大权重比，且跳变仅在 $S^*$ 高于跳变状态时落入阈值控制期内部）；同步更新 `test_new4bi.py` 的 `r_*`（32）与 `S_{\rm sw}`（67）次数下限。 | [第五章](../paper/sections/05_quadratic_cost.tex)、[test_new4bi.py](../nr_audit/tests/test_new4bi.py)；两轮编译同步双文档编号，见正文 PDF 第 15–17、29 页及补充第 7–8 页。 |
| 工作树已有，待作者审阅 | 第 5.1 节补候选接触率对应的隔离比例；现命题 5.2 证明补左端点判号（$S>S_c>\bar S$）与两种措施并用区间非空（$S^*>S_c$、$S_{\mathrm{sw}}>S_c$）理由。 | [第五章](../paper/sections/05_quadratic_cost.tex)，`prop:joint:global-structure`；见正文 PDF 第 14–15 页。 |
| 工作树已有，待作者审阅 | 第 2 章统一新增感染速率表述；补充 S1 写明比例近似与分段进入 $I_q$ 速率界；补充 S4.1 删重复折算说明。 | [第二章](../paper/sections/02_model.tex)、[补充 S1](../paper/supplement_sections/S1_medical.tex)、[补充 S4 源文件](../paper/supplement_sections/S6_xian.tex)；引理仍设 $I_q(0)\le(\kappa_I-1)\eta$；见正文第 6 页、补充第 1–2、10 页。 |
| 工作树已核验 | 上述在途改动涉及 6 个 TeX、2 份 PDF、`nr_audit/manuscript_path_migration_NEW4g.json` 与 4 个测试文件（`test_new4bd/bf/bg/bi.py`）。 | 相对 `8d90e5b`：两份 PDF 均为 0 警告 0 溢出（正文 32 页、补充 14 页）；`statement_diff.py` 共同 32 条陈述 0 变化（仅有意删 `lem:proof:fold-free`）；`check_tex.py` 悬空引用 0、重复标签 0；`text_identity.py` 10 文件通过；12 月 4 日 `nr_audit/tests` 491 项通过。 |
| 近期已提交 | 定理 5.1 合并与正文证明、图 5/7 改画法、$c_c/c_c(S)$ 统一（`f36061b`）；删 $J_c, J_q$ 与 $I_{\mathrm{cum}}$ 统一（`d0e1103`）；第 5.2 节精简（`8d90e5b`）。 | `git show 8d90e5b` 等核对；记号记录见 [NEW_fraction_typesetting.md](../paper/revision_notes/NEW_fraction_typesetting.md)。 |
| 保留现状 | 西安权重相图（图 7）、推论 `cor:s1:threshold-infections` 与附录表 `tab:sensitivity` 均保留。 | [第七章](../paper/sections/07_xian.tex)、[第三章](../paper/sections/03_single_control.tex)、[附录 A](../paper/appendices/A_proofs_sensitivity.tex)。 |
| 待作者确定 | 定稿时机、署名与单位、病例数据分发范围、代码仓库固定版本链接。 | 两份主 TeX 仍有占位，见 [NEW_author_inputs.md](../paper/revision_notes/NEW_author_inputs.md)（旧页码须按现稿重定位）。 |
| 留作本地资料 | `nr_audit/fig5_threshold_check/`、`ai/repo_cleanup_candidates_20261118.md` 及 66 个未跟踪 14 d 评估 JSON。 | 图 5/7 正式用 `paper/figures/new4bq/`，两图的红色等值线已按跳变两侧的最优分支分别绘制，核验见[本轮记录](../paper/revision_notes/NEW_4bq_phase_uc.md)。本地资料暂不清理不提交。 |

## 3. 最近三轮提交摘要

- **2026-12-01（`8d90e5b`，已推）第 5.2 节精简**：定理 5.2 合为两条、$r_*$ 性质移定理后；命题 5.3 改高层陈述、端点导数留证明；491 项测试通过。
- **2026-11-30（`d0e1103`，已推）NEW-4bo/4bp**：统一“累计感染 $I_{\mathrm{cum}}(T)$”（重绘 5 图至 `new4bp/`，修图 6(b) 至 `new4bo/`）；删 $J_c, J_q$，附录 B 改一般权重；“回流”统一改“解除隔离（返回社区）”。见 [NEW_4bp_icum_and_fixes.md](../paper/revision_notes/NEW_4bp_icum_and_fixes.md)。
- **2026-11-29（`f36061b`，已推）NEW-4bm/4bn**：附录 A 并 3 节，定理 4.1/5.1 证明与五次多项式 $\Phi$ 入正文；图 5/7 换 `new4bn/`；分式排版与 `build.ps1` Biber 兼容。见 [NEW_4bm_proofs.md](../paper/revision_notes/NEW_4bm_proofs.md)、[NEW_4bn_fig5.md](../paper/revision_notes/NEW_4bn_fig5.md)。

## 4. 换工具接续提示

> 先读 `AGENTS.md` 与 `ai/SESSION_HANDOFF.md`，再看 `git status` 和目标文件的 `git diff`。用几句话说明当前状态与接手位置，先不改文件，等我下一步指示。
