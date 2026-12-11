# NEW-4bt 补充材料 S5 完整打磨与 2×2 控制轨迹对比图

接在工作树 2026-12-10 既有修订之后。作者 2026-12-11 确认采用补充材料第 S5 节完整打磨版并新增 2×2 控制轨迹对比图（图 S6，`fig:sup:return-controls`），在保持注记 S5.1、既有数值表 S2 与正文第 8 节完全一致的前提下，精简求解器工程细节、补齐两处机理衔接与正文对照闭环，并配图直观展示四种控制在平均隔离 14 d 后解除隔离情景下的轨迹差异。

## 1 改动

| # | 位置 | 改动 |
|---|---|---|
| 1 | `nr_audit/plot_new4bt_s5_return.py` | 只读读取 `nr_audit/results/new4w/return14_summary.json` 及 `nr_audit/new4w_return14/results/` 中已通过 DOP853 完整五仓室回放核验的 8 条轨迹 JSON（0 次新增优化、0 次新增 ODE 求解，校验 SHA-256 及 `duration`、`J`、`C_Tcut` 与汇总完全一致）；按 `NEW-4bj / NEW-4bl / NEW-4br` 统一规范（`159.8×110.0 mm`，Times New Roman + STIX，与正文图 4 同配色体系，(b) 右上角图例，黑实线常规控制段、彩色圆点标退出时刻 $t_2$）输出 `paper/figures/new4bt/S5_return_controls.pdf`、PNG 预览 `paper/tmp/new4bt/` 与收据 `nr_audit/results/new4bt_s5_return.json`。 |
| 2 | `paper/supplement_sections/S7_return.tex` | S5.1 补两句机理衔接（退出后 $\omega S_q$ 仍向 $S$ 补充易感者，故须额外要求 $I\le\eta$；$\omega>0$ 时 $\dot S$ 依赖 $S_q$ 且 $S$ 未必单调递减，无法再按正文第 4、5 节逐状态最小化，须在时间区间上重新优化），压掉“20 到 160、十组初始猜测、按降幅 1% 定位”等工程细节；S5.2 新增图 S6（`fig:sup:return-controls`）并改写分析为两段，补齐与正文表 1、表 3 及第 8 节的定量对照（时长延长、仅隔离短约一半、累计感染差距由 $120\%\to 7.5\%$ 与 $65\%\to 0.01\%$），点明基准与西安两情景下重新优化轨迹相对无解除隔离反馈律的相反偏移及沿用成本特征；节尾补 `\FloatBarrier`。注记 S5.1 陈述与表 S2 数值零改动。 |
| 3 | 测试 | 新增 `nr_audit/tests/test_new4bt.py`；同步 `nr_audit/tests/test_new4w.py`、`test_new4bg.py`、`test_new4bh.py` 中与 S5 精简措辞及补入 `\nrRwBaseDiffPct` 相关的断言。 |

## 2 核验要点

- 零新增求解与数据一致性：`new4bt_s5_return.json` 记录 `ode_solves = 0`、`optimization_solves = 0`，全部 9 个只读输入 JSON 的 SHA-256 与 `duration`、`J`、`C_Tcut` 均经断言核对。
- 双文档编译：正文 32 页、补充材料 15 页，均 `undefined 0`、`multiply defined 0`、超过 10pt 的 `Overfull hbox 0`；已肉眼逐页核看补充材料第 12–15 页（第 14 页排表 S2 与图 S6，无拆行与溢出）。
- `check_tex.py` 0 悬空引用、0 重复标签；`statement_diff.py --proofs` 确认 S5 既有陈述（注记 S5.1）0 变化；`text_identity.py` 10 个受控文件通过。
- 回归测试：`test_new4bt.py`、`test_new4w.py`、`test_new4bg.py`、`test_new4bh.py`、`test_new4as.py` 共 17/17 全部通过；全量 `pytest nr_audit/tests` 512/513 通过（唯一失败项仍为工作树既有未同步的第 6.3 节旧措辞断言 `test_new4ba.py::test_ch6_wording`）。
