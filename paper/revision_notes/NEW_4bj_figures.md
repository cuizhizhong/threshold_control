# NEW-4bj 图件统一：Times New Roman／STIX 与纸面字号（N64）

- 基准 `be9ccc0`（NEW-4bi）。作者 2026-11-19 把 ChatGPT 对图件定稿的两份意见贴入对话（统一字号、记号与图例，字体定为 Times New Roman／STIX）；Claude 核对属实（图内为 Computer Modern，纸面刻度约 5.5 pt、图例约 5 pt，图 2 约 4 pt；图 5、7 右列标题写 $c(t)$、$q(t)$，图 8 写 Routine control），作者回复“按结论开始”，看过图 2、5、7、8 样张后回复“继续批量”。

## 统一规范

| 项目 | 取值（插图按版心宽 1:1 引用，即纸面尺寸） |
|---|---|
| 字体 | 英文与数字 Times New Roman；数学 STIX（matplotlib `mathtext.fontset='stix'`），PDF 嵌入 TrueType |
| 字号 | 刻度、图例 9 pt；轴标签、子图标题、色柱标签 10 pt；图内标注与等高线数字 8.5 pt |
| 线宽 | 主曲线 1.4 pt，参照线 1.0 pt，辅助竖线 0.8 pt，坐标框 0.65 pt；刻度长 3.5 pt |
| 宽度 | 13 幅图都按 `\textwidth` 引用（原图 2 为 0.7、图 3 为 0.9、图 4 为 0.85、图 8 为 135 mm、S4 为 0.8） |
| 时间轴 | 统一写 $t$ (days) |
| $S$ 轴 | 图 5、图 7 三幅面板与补充图 S5 按作者要求改为 $S/S_c$ 自左向右增大（与图 1(b) 一致），轴标签只写 $S/S_c$（作者 2026-11-22 要求去掉“(← time)”），三处图注改为“$S$ 从右向左减小”；$c_0$、$q_0$ 标注移到右端，(c) 图例移到左上 |

## 做法

新入口 `nr_audit/plot_new4bj_figures.py`：就地改写各旧入口共用的样式对象（`plot_xian_fig2_style` 的 `STYLE`、`RC`），再调用原绘图函数；需要时在保存前调整版面、标题与图例。输入按原收据核对 SHA-256，原函数的检查量与原收据逐字段相同（图 3、4、6），图 7 的剖面与 NEW-4ap 存下的剖面逐点相同。不重算相图背景、优化、拟合或分类。输出 `paper/figures/new4bj/`，收据 `nr_audit/results/new4bj_figures.json`（每图的 SHA-256、尺寸、嵌入字体与各字号计数）。此前入稿的图件与收据只读保留。

| 图 | 来源 | 本轮改动（数据、坐标范围不变） |
|---|---|---|
| 图 1 | `plot_fig1_combined` 的示意曲线 | 只重画 (b)；(a) 仍为作者的 `Fig1.pdf` 原样裁边；(a)(b) 标签改由 xelatex 以 Times New Roman 排；“Threshold-control phase”分两行 |
| 图 2 | `code/scenario1_q_control_with_quarantine_panels.m` | 本机无 MATLAB、原轨迹未存，按脚本逐步移植为 Python（Lambert W 求 $S^*$、积分求 $t_1$、闭式 $t_2$、时间开环 $q_c(t)$、三段积分，DOP853，rtol $10^{-11}$）；脚本断言 $t_1,q_1,\Delta t$、常规峰值与正文 3.175、0.7565、5.903、300.4 一致，阈值控制期 $|I/\eta-1|<10^{-6}$。面板 (a)–(f) 编号，只在 (a)(c) 保留图例 |
| 图 3 | `plot_new4r_tradeoff` | 标记放大 |
| 图 4 | `plot_new4s_figures.joint_compare`（去掉 $\alpha=0.5$） | 线型、配色不变（仅减少接触仍为绿色） |
| 图 5、图 7 | `plot_new4p_figures.phase_panel` 与 NEW-4t 的相图画法 | 右列标题只留 (b)(c)；(c) 纵轴上方留白放三列图例；图 7 的 $q_0$ 标注移到参照线下方；按作者要求 (b) 直接画接触率 $c_c^*$（原为 $c_c^*/c_0$，只乘 $c_0$），加 $c_0$ 点划参照线，图注同步；加宽左右两列间距，色柱标签 $y$ 不再与 (c) 纵轴标签相叠 |
| 图 6 | `plot_new4p_figures.observed_fit` | 观测点放大；(b) 纵轴上端放宽到 170，图例落在观测峰值之上（作者看过后要求） |
| 图 8 | `plot_new4w_figures.strategy_process` | 图例 Routine control → Baseline control，按作者要求放在 (a) 右上角（(a) 纵轴上端放宽到 $2	imes10^7$ 留出位置）；(b) 纵轴刻度取 4–12 的偶数；面板标题只留编号；(c) 的 $t_1,t_2$ 标注上移 |
| S1、S2 | `preview_style_curves.metric_summaries` | (d) 纵轴沿用 NEW-4al 的 $q_1$ |
| S3 | `preview_style_curves.quarantine_trajectories` | 标记放大 |
| S4 | `preview_style_heatmaps.preview_s4` | 版心宽；(c) 中 180 的等高线数字改标在同一等值线上 $c_0=9$ 处，避免与 120 相叠 |
| S5 | `preview_style_heatmaps.preview_s6` | 作者 2026-11-22 决定删去图例（线型与标记由图注说明，与正文图 5、图 7(a) 一致；图注不改），图高 88→74 mm，面板尺寸不变 |

## 稿件与核验

- 稿件只改 13 处 `\includegraphics` 的路径与宽度，图 2 图注补一句面板与线型说明。`check_tex` 报告 `NEW_4bj_check.md`：标签缺失 0，悬空引用 0，数字缺 0、增 0。定理类陈述、参数、初值、表值与宏不变。
- 两份 PDF：undefined 0，超过 10 pt 的 Overfull 0；正文 33→35 页、补充 12→13 页（图放大所致）。
- 测试：新增 `test_new4bj.py`（13 幅图的字体、最小字号 8.5 pt、版心宽与引用，图 2 移植数值）与 `new4bj_supersede.py`；`test_new4ap/at/bi/p_figures/r_tradeoff/t_figures/w` 中的入稿路径断言增加被 NEW-4bj 取代的分支；`text_identity.py --refresh-current`。全量 476 项通过。

## 未纳入本轮

- 图 1(a) 的仓室图（作者 PowerPoint 导出）字号不变，其中箭头上的公式偏小。
- 可选项未做：图 4 仅减少接触改橙色、S5 图例改称 continuous transition 等、S4 等高线数字加白底、EPS 导出。

待作者决定：图 1(a) 是否另行处理；横轴“$t$ (days)”的写法。

## 作者追加（2026-11-22）

- 第 6.3 节定义 $y$ 之后补一句：由命题 `prop:joint:global-structure`(i)，成本最优控制从不单独减少接触，所以对任何权重都有 $y<1$，图中没有 $y=1$ 的等高线；$r$ 增大时 $y$ 向 $1$ 靠近（后半句为图中所见，文中无 $r\to\infty$ 的命题，故写“靠近”）。只是对已有命题的说明，不改定理类陈述。
