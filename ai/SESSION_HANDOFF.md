# 新会话接续指引

**更新于 2026-12-02。** 本页只记当前状态、续做清单与近期摘要。项目规则见 [AGENTS.md](../AGENTS.md)，改稿习惯见 [AUTHOR_REVISION_PREFERENCES.md](AUTHOR_REVISION_PREFERENCES.md)；10–11 月旧日志归档于 [SESSION_HANDOFF_before_cleanup.md](archive/20261202_rules_cleanup/SESSION_HANDOFF_before_cleanup.md) 与 [STATUS.md](../paper/revision_notes/STATUS.md)。

## 1. 当前状态

- **分支与提交**：`paper/submission-ready`，最近论文提交与 `origin/paper/submission-ready` 为 `8d90e5b`（2026-12-01 第 5.2 节精简），其上本地有一笔规则整理提交（不涉论文正文）。当前 PDF 为正文 32 页、补充 14 页。
- **接手顺序**：读 [AGENTS.md](../AGENTS.md) → 看 `git status` / 相关 `git diff` → 读本页第 2 节续做清单 → 按主 TeX 实际载入路径进目标章节（首次接手另读 [AUTHOR_REVISION_PREFERENCES.md](AUTHOR_REVISION_PREFERENCES.md)）。

<a id="resume"></a>

## 2. 当前续做清单

以下按 2026-12-02 工作树记录；接手先核最新 `git diff`。“待作者审阅”指技术核验已完成、尚待作者定稿。

| 状态 | 事项 | 证据与接手位置 |
|---|---|---|
| 工作树已有，待作者审阅 | 第 5.1 节补候选接触率对应的隔离比例；命题 5.3 证明补左端点判号（$S>S_c>\bar S$）与两种措施并用区间非空（$S^*>S_c$、$S_{\mathrm{sw}}>S_c$）理由。 | [第五章](../paper/sections/05_quadratic_cost.tex)，`prop:joint:global-structure`；见正文 PDF 第 14、16 页。 |
| 工作树已有，待作者审阅 | 第 2 章统一新增感染速率表述；补充 S1 写明比例近似与分段进入 $I_q$ 速率界；补充 S4.1 删重复折算说明。 | [第二章](../paper/sections/02_model.tex)、[补充 S1](../paper/supplement_sections/S1_medical.tex)、[补充 S4 源文件](../paper/supplement_sections/S6_xian.tex)；引理仍设 $I_q(0)\le(\kappa_I-1)\eta$；见正文第 6 页、补充第 1–2、10 页。 |
| 工作树已核验 | 上述在途改动涉及 4 个 TeX、2 份 PDF、`nr_audit/manuscript_path_migration_NEW4g.json` 与 `test_new4bg.py`。 | 相对 `8d90e5b`：`statement_diff.py` 33 条陈述一致，仅上述两证明变；`check_tex.py` 501 个数值一致、标签引用 0 异常；12 月 2 日 `nr_audit/tests` 491 项通过。 |
| 近期已提交 | 定理 5.1 合并与正文证明、图 5/7 改画法、$c_c/c_c(S)$ 统一（`f36061b`）；删 $J_c, J_q$ 与 $I_{\mathrm{cum}}$ 统一（`d0e1103`）；第 5.2 节精简（`8d90e5b`）。 | `git show 8d90e5b` 等核对；记号记录见 [NEW_fraction_typesetting.md](../paper/revision_notes/NEW_fraction_typesetting.md)。 |
| 保留现状 | 西安权重相图（图 7）、推论 `cor:s1:threshold-infections` 与附录表 `tab:sensitivity` 均保留。 | [第七章](../paper/sections/07_xian.tex)、[第三章](../paper/sections/03_single_control.tex)、[附录 A](../paper/appendices/A_proofs_sensitivity.tex)。 |
| 待作者确定 | 定稿时机、署名与单位、病例数据分发范围、代码仓库固定版本链接。 | 两份主 TeX 仍有占位，见 [NEW_author_inputs.md](../paper/revision_notes/NEW_author_inputs.md)（旧页码须按现稿重定位）。 |
| 留作本地资料 | `nr_audit/fig5_threshold_check/`、`ai/repo_cleanup_candidates_20261118.md` 及 66 个未跟踪 14 d 评估 JSON。 | 图 5/7 正式用 `paper/figures/new4bn/`（[NEW_4bn_fig5.md](../paper/revision_notes/NEW_4bn_fig5.md)）；本地资料暂不清理不提交。 |

## 3. 最近三轮提交摘要

- **2026-12-01（`8d90e5b`，已推）第 5.2 节精简**：定理 5.2 合为两条、$r_*$ 性质移定理后；命题 5.3 改高层陈述、端点导数留证明；491 项测试通过。
- **2026-11-30（`d0e1103`，已推）NEW-4bo/4bp**：统一“累计感染 $I_{\mathrm{cum}}(T)$”（重绘 5 图至 `new4bp/`，修图 6(b) 至 `new4bo/`）；删 $J_c, J_q$，附录 B 改一般权重；“回流”统一改“解除隔离（返回社区）”。见 [NEW_4bp_icum_and_fixes.md](../paper/revision_notes/NEW_4bp_icum_and_fixes.md)。
- **2026-11-29（`f36061b`，已推）NEW-4bm/4bn**：附录 A 并 3 节，定理 4.1/5.1 证明与五次多项式 $\Phi$ 入正文；图 5/7 换 `new4bn/`；分式排版与 `build.ps1` Biber 兼容。见 [NEW_4bm_proofs.md](../paper/revision_notes/NEW_4bm_proofs.md)、[NEW_4bn_fig5.md](../paper/revision_notes/NEW_4bn_fig5.md)。

## 4. 换工具接续提示

> 先读 `AGENTS.md` 与 `ai/SESSION_HANDOFF.md`，再看 `git status` 和目标文件的 `git diff`。用几句话说明当前状态与接手位置，先不改文件，等我下一步指示。
