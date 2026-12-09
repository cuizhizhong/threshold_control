# NEW-4br 补充图 S6（多权重时间轨迹与数值相图）

基准 `eede3d7`（接在工作树 2026-12-09 已有修订之后）。作者 2026-12-09 审定预览版并授权写入：在补充材料第 S3.2 节新增五面板图 S6（基准参数下五个代表成本权重 $r=1,2,3.17,5,15$ 的时间轨迹与完整模型数值 $(S,I)$ 相图，含常规轨迹全貌小插图），并在正文第 6.3 节末尾补记控制时长与清零时间变化及交叉引用。

## 1 改动

| # | 位置 | 改动 |
|---|---|---|
| 1 | `nr_audit/plot_new4br_s6_trajectories.py` | 复用仓库受保护模块 `params.BASE`、`state_integrals.Policy / arc_integrals` 与 `simulate.run`（DOP853 完整五仓室开环方程），计算并双路径核验 $r=1,2,3.17,5,15$（$w_c=1$）轨迹；按审定版式（`159.8×166.0 mm`，Times New Roman + STIX，(b) 右上角 2×3 图例，(a)(b) 启动前与退出后常规控制用黑色实线并在各退出时刻 $t_2$ 标同色实心圆点，(e) 五色短段交替表示轨道重合 + 常规轨迹全貌小插图）输出 `paper/figures/new4br/S6_weight_trajectories.pdf`、PNG 预览 `paper/tmp/new4br/` 与收据 `nr_audit/results/new4br_s6_trajectories.json`。 |
| 2 | `paper/sections/06_numerics.tex` | 第 6.3 节末段追加两句：说明权重增大使社区易感者下降放慢（式 (4.1)）、$\Delta t$ 由 $r=1$ 时的约 $6.78$ d 增至 $r=15$ 时的约 $24.97$ d、清零时间同步后移（推论 4.4(i)），并引补充材料第 S3.2 节（补充图 S6）。 |
| 3 | `paper/supplement_sections/S5_weight_structure.tex` | 图 S5 后新增一段分析与图 S6（`fig:sup:weight-trajectories`）：交代五个权重的控制时长与清零时间、共同仅隔离前段（约 $1.61$ d，$r=5$ 约 $1.25$ d）、图 S6(b) 同时间交叉与同状态单调（正文命题 5.5(i)）的区分、跳变保持 $c(1-q)$ 不变因而 $I\equiv\eta$ 仅 $S(t)$ 出现折点，以及图 S6(e) 真实数值 $(S,I)$ 轨道重合。 |
| 4 | 测试与受控哈希 | 新增 `nr_audit/tests/test_new4br.py`；刷新 `nr_audit/manuscript_path_migration_NEW4g.json` 中 `current_content_sha256`。 |

## 2 核验要点

- 五个权重的完整五仓室开环方程与状态积分双路径核对：`max|I-\eta| \approx 3.70\times 10^{-11}` 人、`|S(t_2)-S_c| \le 2.04\times 10^{-10}` 人、人口守恒残差 $\le 5.45\times 10^{-11}$ 人、`dt` 相对差 $\le 1.19\times 10^{-12}$、`J` 相对差 $\le 3.12\times 10^{-13}$；$r=2$ 各项指标与正文表 1 完全一致。
- 双文档两轮编译：正文 31 页、补充材料 14 页，均 `undefined 0`、`multiply defined 0`、超过 10pt 的 `Overfull hbox 0`；已肉眼核看正文第 19 页与补充材料第 10–12 页。
- `check_tex.py` 0 悬空引用、0 重复标签；本轮对既有定理/命题陈述与证明 0 改动；`text_identity.py` 10 个受控文件通过；`pytest nr_audit/tests` 504 项全部通过。
