# NEW-4bq 相图改画 $u_c^*(S)$ 并删去原命题 5.4

作者 2026-12-07 拍板选 A（接在 12-04 工作树在途改动之后）：正文图 5、图 7 及补充图 S5 的背景统一改画接触归一化强度 $u_c^*(S)=1-c_c^*(S)/c_0$，同步删除原命题 5.4（退出附近两种归一化强度的渐近比例，`prop:joint:terminal-allocation`）及其附录证明。

## 1 改动

| # | 位置 | 改动 |
|---|---|---|
| 1 | `nr_audit/plot_new4bq_phase_uc.py` | 由只读缓存按 $u_c^*(S)=y(1-S_c/S)$ 换算图 5、图 7 和补充放大图的底色（统一色标 $[0,0.8]$）。红色等值线按全局最优分支计算（由驻点条件求得，逐点与全局最小值比较，仅连接同一最优分支的点，二分定位分段端点）。基准剖面与跳变边界复用存档，西安五条剖面及其跳变位置直接读取经校验的存档。四张图均去掉色柱顶部标题；正式图件在 `paper/figures/new4bq/`，收据在 `nr_audit/results/new4bq_phase_uc.json`。 |
| 2 | `paper/sections/05_quadratic_cost.tex` | 删去原命题 5.4（`prop:joint:terminal-allocation`、式 `eq:joint:terminal-ratio`）及前后解释段；5.3 节两命题顺延为命题 5.4、5.5 |
| 3 | `paper/appendices/A_proofs_sensitivity.tex` | 删去原命题 5.4 的证明及标签 `sec:proof:terminal-allocation` |
| 4 | `paper/sections/06_numerics.tex`、`07_xian.tex`、`supplement_sections/S5_weight_structure.tex`、`S2_single_control.tex` | 图 5、图 7、补充图 S5、补充图 S4 改引 `figures/new4bq/`；图 5/7/S5 正文与图注改为直接解读 $u_c^*(S)$（第 6.3 节写明 $S>S_c$、固定 $S$ 时随 $r$ 不减、退出状态 $S_c$ 恢复 $c_0$ 及“以下讨论 $r\ge1$ 的情形”），图 S4 图注写明 `(a)–(d)` 对应指标 |
| 5 | `paper/sections/08_discussion.tex` | 删去原命题 5.4 对应的“临近退出时……”一句 |
| 6 | 测试与内容哈希 | `new4bj_supersede.py` 新增 NEW-4bq 取代分支；同步 `test_new4az/ba/bb/bc/bj/bk/bm/bn.py` 并新增 `test_new4bq.py`；刷新 `manuscript_path_migration_NEW4g.json` 中 `current_content_sha256` |

## 2 检查

- 双文档两轮编译同步跨引编号：正文 31 页、补充材料 14 页，均 `undefined 0`、`multiply defined 0`、超过 10pt 的 `Overfull hbox 0`。
- `check_tex.py`：新稿悬空引用 0、重复标签 0；相对 `8d90e5b` 仅缺有意删除的 4 个标签（本轮 3 个 + 上轮 `lem:proof:fold-free`）。
- `statement_diff.py --proofs`：相对 `8d90e5b`，共同 23 条陈述 0 变化。
- `text_identity.py`：10 个现稿文件通过。
- `pytest nr_audit/tests`：501 项全部通过，其中 4 项分支等值线回归覆盖基准与西安的内部跳变和端点跳变。
- 独立核对两图的 14 个等值线右端点，$S/S_c$ 与独立计算值（保留六位小数）之差均小于 $5\times10^{-7}$。与分支修正前逐页渲染对比，仅正文第 19 页与第 22 页的热图区域有变化。
- 正文第 16、18、19、22、24、29 页与补充第 6、9、10 页已逐页肉眼核验。
