# NEW-4bs 正文图 5、图 7 加入转折区局部放大插图并退出单独旧图 S5

作者 2026-12-10 审定配套预览方案：在正文图 5(a) 与图 7(a) 的右下角空白“仅隔离”区域内嵌同色标局部放大插图（纵轴以双水平虚线标出 $r_*$ 与 $\hat r$，横轴以三位小数对齐两临界点坐标，亮紫线区分内部跳变分支、红线标出端点跳变分支），同步删去补充材料 S3 中单独的旧图 S5（`S6.pdf`，`fig:sup:phase-detail`），原补充图 S6（五权重时间轨迹与 $(S,I)$ 相图）顺延为图 S5。

## 1 改动

| # | 位置 | 改动 |
|---|---|---|
| 1 | `nr_audit/plot_new4bs_phase_insets.py` | 复用 NEW-4bq 主图与只读缓存，在图 5(a) 与图 7(a) 右下角嵌入同色标 $[0,0.8]$ 局部放大插图；输出 `paper/figures/new4bs/Main6.pdf`、`Main8.pdf` 与收据 `nr_audit/results/new4bs_phase_insets.json`（保留 `new4bq` 与历史 `S6.pdf` 只读）。 |
| 2 | `paper/sections/06_numerics.tex` | 第 6.3 节改引 `figures/new4bs/Main6.pdf`，删去对旧补充图 S5 的指向，图 5 图注补明右下角插图、空心圆与灰色竖直虚线。 |
| 3 | `paper/sections/07_xian.tex` | 第 7.2 节改引 `figures/new4bs/Main8.pdf`，图 7(a) 图注补明“插图同图 5(a)”。 |
| 4 | `paper/supplement_sections/S5_weight_structure.tex` | 删去单独旧图 S5（`fig:sup:phase-detail`、`S6.pdf`），保留几何交汇说明句并改为指向正文图 5(a) 与图 7(a) 的插图；五权重时间轨迹图自动顺延为图 S5。 |
| 5 | 测试与哈希 | 更新 `new4bj_supersede.py` 与 `test_new4ba/bh/bj/bn/bq/t_figures.py`，新增 `test_new4bs.py`，刷新 `manuscript_path_migration_NEW4g.json` 受控文本哈希。 |

作者确认的最终样式在图 5(a)、7(a) 采用相同的白色虚线定位框（纸面宽 10 pt、高 8.4 pt）。定位框标出取景位置，实际放大范围由插图坐标轴确定。上方白色虚线连接定位框右上角与插图左上角，下方白色虚线连接定位框右下角与插图左下角。插图内的黑、紫、红三条分支均去掉浅色描边，两个临界权重仍用白色水平虚线标示。

2026-12-11 按作者要求将两图的主热图、色条和放大图提高到 600 dpi。主热图使用原数据，放大图在原窗口按纸面像素中心逐点计算，网格为 482 × 431 像素，四周按插图边框裁剪。`pdfimages -list` 实测两份原图的三个光栅对象均为 600 × 600 ppi，嵌入正文后均为 602 × 602 ppi。新旧原图的画布尺寸、字体、字号和文字位置逐项一致。
