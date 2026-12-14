# 中文投稿稿件交接

2026-12-14 核对。工作树 `paper/submission-ready`，已完成第 7 章多地区五情景扩展与西安阈值同步（`new4bv`）及全文主线精简、2×2 图 2 重绘、四处硬伤修正、移除附录 B 载入与补充跨文档 `\ref*` 统一（`new4bw`）。接手先核实际分支、工作树及暂存区差异，按[项目规则](../AGENTS.md)执行当前任务。

<a id="resume"></a>

## 待审与待定

| 状态 | 接续位置 |
|---|---|
| 已同步提交推送 | 完成本地排版与术语微调（正文图 6、图 7 合排于第 20 页，补充材料图 S3、表 S1 分别位于第 7、9 页；全稿“允许阈值”“设计阈值”“阈值上界”按量纲统一为“阈值” $\eta$ 与“阈值比例” $\theta$），并精简补充表 S1（删去“总病例相对误差”行、$2b$ 项及对应拐点表注）；已同步两份 PDF、受控哈希与回归测试（535 项全通过）。当前正文 29 页，补充材料 14 页。 |
| 已同步提交推送 | 已完成 `new4bv`（第 7 章多地区五情景与西安阈值同步）及 `new4bw`（全文主线精简、图 2 精简重绘为 2×2、四处实质性硬伤修正、移除附录 B 载入、引理 2.2 证明移回正文、推论 2.3 改随文、删式 (A.3)(A.4)、讨论收紧为 5 段、补充材料跨文档 `\ref*` 清零与 S5 西安长跨度边界说明；保留摘要、式 (3.9)、推论 3.7、图 6–8 与图 S5）。补充材料第 S4 节收录五地区汇总表 S1、西安三种控制表 S2、五地区拟合图 S4 与权重相图 S5。正文 30 页，补充材料 15 页。 |
| 待作者审阅 | [成本最优控制](../paper/sections/05_quadratic_cost.tex)中候选接触率对应的隔离比例，以及 `prop:joint:global-structure` 证明中的左端点判号与两种措施并用区间非空的理由。 |
| 待作者审阅 | [模型](../paper/sections/02_model.tex)中的新增感染速率表述、[医疗需求](../paper/supplement_sections/S1_medical.tex)中的比例近似与分段进入 $I_q$ 的速率界、[实际疫情补充](../paper/supplement_sections/S6_xian.tex)的设计阈值与多地区拟合汇总。核对初值条件 $I_q(0)\le(\kappa_I-1)\eta$。 |
| 待作者确定 | 定稿时机、署名、单位、病例数据分发范围和代码固定版本链接。核对[投稿事项](../paper/revision_notes/NEW_author_inputs.md)与两份主入口，旧页码和编号只作历史线索。 |

## 当前依据

- [文件分工](../README.md)以两份主入口为准。最近的稿件同步提交为 `7c64233`。本地改动包括 `new4bv` 同步脚本与结果、[7 幅入稿图及收据](../nr_audit/results/new4bv/new4bv_figures.json)、第 6/7 章精简及补充 S4/第 8 章联动修改、自动宏、测试集与两份 PDF。保留 `cor:s1:threshold-infections` 与 `tab:sensitivity`。术语和研究范围见[作者偏好](AUTHOR_REVISION_PREFERENCES.md)。
- [补充材料](../paper/flatten_curve_supplement_cn.pdf)第 10 页为 [5×2 五地区拟合图 S4](../paper/figures/new4bv/S4_five_regions_fit.pdf)（`fig:sup:five-regions-fit`）。第 11 页为表 S2 和西安权重相图 S5，下接第 S5 节。第 13 页为表 S3 和解除隔离轨迹图 S6。旧四地区图及 `new4p/new4bj/new4bo/new4bl/new4bs/new4bt/new4bu` 历史图件均保留原字节。
- 重绘时用 [预览脚本](../nr_audit/multi_region_experiment/plot_fit_paper_style_preview.py) 的 `--five-only` 选项。核对后将同目录的 `five_regions_fit_paper_style_preview.pdf` 复制为 `step1_package/figures/figS_five_regions_fit.pdf`，再运行 [同步脚本](../nr_audit/new4bv_sync.py)。面板 (b) 的纵轴上限系数为 1.85，拟合参数 $I_0$ 在图注中说明。历史 `figS_five_regions_fit_ref.pdf` 保持只读。
- 2026-12-14 按[核验指南](VERIFICATION.md)连续构建两轮，两份 `.aux` 逐字节稳定，`.log/.blg` 无警告，正文参考文献保留原有一处 `Underfull \hbox`。已目检图 S4 及受影响页，10 个受控文件通过哈希复查，常规回归 532 项通过。相对合并前工作树，30 条陈述和 22 份证明均未改动。单独核验合图时，`check_tex.py` 直接比较仅报 `fig:xian:observed-fit` 和 `fig:sup:four-regions-fit` 两个旧标签移除，按合并关系映射后通过。同期精简另移除西安阈值扫描小节及其表格（`sec:sup:xian:threshold-scan`、`tab:sup:eta`）。现稿对比合图前快照时因这四个旧标签返回 1，无悬空引用、重复标签或缺失文献键。原西安图注中的观测起日和 40 个日区间仍见第 S4.2 节。
- 2026-12-14 单独核对删表前后快照，原 S4.3 改为 S4.2，表 S1、S2 同排在第 10 页，解除隔离结果改为表 S3。第 7.3 节删去百倍阈值例证，保留退出时累计感染下界。第 8 节改引图 3 和补充材料第 S2.2 节。已同步审计脚本和测试，保留历史扫描数据。排除本轮删除的两个旧标签后，`check_tex.py` 复查通过。两份 PDF 页数不变，已目检所有文字变动页，常规回归 532 项通过。
- 2026-12-14 完成 `new4bw` 全文主线精简、图 2 2×2 重绘与四处硬伤修正：[plot_new4bw_fig2.py](../nr_audit/plot_new4bw_fig2.py) 生成 [Fig2.pdf](../paper/figures/new4bw/Fig2.pdf) 及[收据](../nr_audit/results/new4bw_fig2.json)（原 `new4bj/Fig2.pdf` 只读保留）；主稿移除 `\input{appendices/B_control_cost}`（磁盘文件保留）；并统一补齐补充材料全部 29 处跨文档 `\ref*` 与第 S5.2 节西安长跨度边界说明。连续两轮构建两份 PDF，主稿 30 页、补充材料 15 页，`.log/.blg` 零新警告（保留正文参考文献原有一处 `Underfull \hbox`）；已目检图 2 及受影响页（正文第 1–2、7–8、18–24、28、30 页及补充第 10、14–15 页）；`check_tex.py` 悬空引用 0、重复标签 0、缺失文献键 0；`statement_diff.py` 确认共同 29 条陈述零改动（仅 `cor:model:below-threshold` 改为随文陈述）；10 个受控文件已刷新并复查通过；常规回归 535 项全通过（含新增 [test_new4bw.py](../nr_audit/tests/test_new4bw.py)）。未改动解除隔离计算代码或结果，扩展解除隔离回归未触发。
- 本地分析笔记、图件预览、未跟踪压缩包和 `nr_audit/return_optimal_control_14d/results/evaluations/` 下的已有评估文件均保留。线性成本推导、地区比较与独立核验资料仅作研究参考，未经确认不写入稿件。

## 查历史时

[原规则](archive/20261212_rules_cleanup/AGENTS_before_cleanup.md) · [早期条款与收据编号](archive/20261202_rules_cleanup/AGENTS_before_cleanup.md) · [修订登记](../paper/revision_notes/STATUS.md)。本机如有 `threshold-control-memory`，可按问题查询更早的讨论。旧任务、当时的授权和测试结果不自动延续。
