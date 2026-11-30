# NEW-4bo / NEW-4bp：中文稿封版收尾与累计感染记号统一

- **日期**：2026-11-30
- **基准提交**：`bf387552bb99e8dada71a62e1bcf4e555d5feb9d`
- **范围**：正文主稿、附录 A–B、补充材料、受影响图件（`new4bo` / `new4bp`）、术语表（`AGENTS.md`）及回归测试。不重算任何模型轨迹、优化、拟合或相图网格。

## 1. 主要改动

1. **累计感染术语与记号统一（NEW-4bp）**
   - 正文、附录与补充材料将“累计新增感染 / 总累计新增感染”统一改为“累计感染 / 总累计感染”（保留确指瞬时速率或阶段增量的“新增感染”）。
   - 删去导言区 `\Itcum` 宏及全稿仅在 2.4 节出现一次的分项符号，在 2.4 节直接定义总累计感染（不含初始感染者）为 $I_{\mathrm{cum}}(T)=\int_0^T\frac{\beta c}{N}SI\,dt$。
   - 经 `nr_audit/plot_new4bp_icum.py` 复用既有数据与样式重绘 5 幅图件至 `paper/figures/new4bp/`：`threshold_tradeoff.pdf`、`xian_strategy_process.pdf`、`S1.pdf`、`S2.pdf`、`S4.pdf`，收据 `nr_audit/results/new4bp_icum.json`，回归测试 `nr_audit/tests/test_new4bp.py`。

2. **图 6 裁切修复（NEW-4bo）**
   - 经 `nr_audit/plot_new4bo_fig6.py` 将 `subplots_adjust(right=...)` 由 `0.985` 微调为 `0.965`，消除图 6(b) 右下角 `Jan 17` 轻微裁切，输出 `paper/figures/new4bo/xian_observed_fit.pdf`，收据 `nr_audit/results/new4bo_fig6.json`。

3. **中文稿封版收尾**
   - **清理孤儿符号与一般权重化**：删去 2.4 节、命题 3.7(ii)、附录 A 与附录 B 中未再引用的 $J_c,J_q$ 及两个废弃标签 `eq:cost:linear`、`eq:cost:closed-linear`；附录 B 两种单控制成本公式统一改写为一般权重 $w_c,w_q>0$。
   - **定理 4.1 证明补严**：明确 $S(t)$ 及其反函数 $t(S)$ 均为 Lipschitz 函数，把零测集映为零测集，从而复合保持可测性与几乎处处相等。
   - **术语与细节统一**：全稿“回流”统一改称“解除隔离（返回社区）”；第 7.1 节补无潜伏期模型初期增长较快的说明；同步 `AGENTS.md` 术语表与受影响的回归测试及内容哈希（`nr_audit/manuscript_path_migration_NEW4g.json`）。

## 2. 核验结果

- **编译**：`paper/flatten_curve_analysis_cn.pdf`（32 页）、`paper/flatten_curve_supplement_cn.pdf`（13 页），两份 `.log` 均 0 警告、0 未定义引用。
- **`check_tex.py`**：仅删去经授权清理的 2 个废弃标签 `eq:cost:linear`、`eq:cost:closed-linear`，悬空引用 0、重复标签 0。
- **`statement_diff.py`**：6 条陈述（`thm:s1:Itcum`、`cor:s1:threshold-infections`、`prop:threshold-tradeoff`、`thm:joint:comparison`、`cor:joint:whole-epidemic`、`prop:joint:weight-monotone`）仅含预期内术语/记号同步及删去 $J_q$，数学含义不变；3 条证明同步对应措辞与可测性补步。
- **测试**：`pytest nr_audit/tests` 491 项全部通过。
