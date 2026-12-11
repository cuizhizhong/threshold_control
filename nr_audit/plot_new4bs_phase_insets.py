r"""NEW-4bs：为正文图 5（Main6）与图 7（Main8）的 (a) 面板右下角加入转折区局部放大插图，取代单独的补充图 S5（S6.pdf）。

主图底色、等值线、剖面曲线与色柱完全复用 NEW-4bq（plot_new4bq_phase_uc.draw_main6 / draw_main8）及其只读缓存；
右下角插图在 (S/S_c, r) 放大窗口内与主图共用 [0, 0.8] parula 色标，绘出连续切换边界（黑）、内部跳变闭式曲线（亮紫）
与端点跳变分支（红），纵轴以双水平虚线标出 r_* 与 \hat{r}，横轴以三位小数对齐两临界点坐标。

运行（仓库根目录）：
  $env:PYTHONIOENCODING='utf-8'; $env:PYTHONUTF8='1'
  E:/anaconda/envs/thesis/python.exe nr_audit/plot_new4bs_phase_insets.py

输出：
  paper/figures/new4bs/Main6.pdf, Main8.pdf
  paper/tmp/new4bs/Main6.png, Main8.png（预览，不入库）
  nr_audit/results/new4bs_phase_insets.json
"""
import json
import math
from pathlib import Path

import numpy as np
from matplotlib.patches import Rectangle
from scipy.optimize import brentq

import allocation as AL
import params as PR
import plot_new4bj_figures as B
import plot_new4bq_phase_uc as BQ
from audit_common import ROOT, RESULTS, dump

P, F2, PC, plt = B.P, B.F2, B.PC, B.plt

AUTH = (
    '作者 2026-12-10 审定配套预览方案：在正文图 5(a) 与图 7(a) 右下角内嵌同色标局部放大插图'
    '（双水平虚线标 r_* 与 r_hat、横轴三位小数对齐临界点），并删去补充材料中单独的旧图 S5（S6.pdf）。'
    '作者 2026-12-11 指定主热图、色条与放大插图均按 600 dpi 导出。'
)

PDF_RASTER_DPI = 600

# 插图在 ax_a 中的统一归一化位置与样式（对齐审定配套预览）
INSET_RECT = (0.6238, 0.1103, 0.3310, 0.2288)
LOCATOR_SIZE_PT = (10.0, 8.4)
FRAME_COLOR = (0.77, 0.78, 0.90)
HALO_COLOR = (0.94, 0.91, 0.99)
PURPLE_INSET = (0.607843, 0.427451, 0.964706)   # #9B6DF6，与红色端点跳变分支拉开色相
RED_INSET = (1.0, 0.0, 0.0)
VLINE_COLOR = (0.77, 0.78, 0.85)
EDGE_DARK = (0.025, 0.025, 0.025)

# 两算例插图窗口范围（空心圆位于左 18%、下 15%，与审定预览一致）
INSET_WINDOWS = {
    'base': dict(z_lim=(2.25653, 2.26903), r_lim=(3.11949, 3.22802)),
    'xian': dict(z_lim=(2.49365, 2.56205), r_lim=(2.51434, 2.73698)),
}


def case_points(P_case):
    b = P_case.z_bar
    z_sw = AL.z_sw_formula(b)
    z_cusp = b + math.sqrt(b * b - 8.0 * b + 8.0)
    r_star = 16.0 / (z_cusp ** 2)
    r_hat = (z_sw / (z_sw - 1.0)) ** 2
    return dict(b=b, z_sw=z_sw, z_cusp=z_cusp, r_star=r_star, r_hat=r_hat)


def z0_of_r(r, b, z_sw):
    """r >= r_hat 时仅隔离控制跳入两者并用的状态 zeta_0(r)。"""
    r_hat = (z_sw / (z_sw - 1.0)) ** 2
    if r <= r_hat + 1e-14:
        return z_sw

    def diff(z):
        v_end = AL.objective_x(1.0, float(z), b, 1.0, float(r))
        coeffs = AL.stationary_poly_x(float(z), b, 1.0, float(r))
        roots = np.roots(coeffs)
        cands = [rt.real for rt in roots if abs(rt.imag) < 1e-8 and 1.0 / z < rt.real < 1.0 - 1e-10]
        if not cands:
            return -1.0
        v_int = min(AL.objective_x(float(xx), float(z), b, 1.0, float(r)) for xx in cands)
        return v_end - v_int

    lo = z_sw
    hi = max(b + r * (1.0 - b), z_sw) + 0.05
    while diff(hi) > 0:
        hi = z_sw + 2.0 * (hi - z_sw)
    return brentq(diff, lo, hi, xtol=1e-13, rtol=1e-13)


def add_inset_locator(ax, z_lim, r_lim):
    """在对数纵轴上定位取景中心，用纸面可辨的小框和两条引线连接插图。"""
    data_to_axes = ax.transData + ax.transAxes.inverted()
    corners = data_to_axes.transform([(z_lim[0], r_lim[0]), (z_lim[1], r_lim[1])])
    axis_size_pt = ax.get_window_extent().size * 72 / ax.figure.dpi
    width, height = LOCATOR_SIZE_PT / axis_size_pt
    left, bottom = corners.mean(axis=0) - np.array([width, height]) / 2
    ax.add_patch(Rectangle(
        (left, bottom), width, height, transform=ax.transAxes, fill=False,
        edgecolor='white', alpha=.95, linewidth=.58, linestyle=(0, (3.5, 1.9)),
        joinstyle='miter', zorder=6.18,
    ))
    x_start = left + width
    x_end, y_low, _, inset_height = INSET_RECT
    for y_start, y_end in ((bottom + height, y_low + inset_height), (bottom, y_low)):
        # 两端均落在实线段上，使虚线与框角相接；端点距离按纸面 pt 计。
        length = np.linalg.norm(np.array([x_end - x_start, y_end - y_start]) * axis_size_pt)
        dash, linewidth = 1.9, .45
        count = max(2, round((length + 1.5) / (dash + 1.5)))
        gap = (length - count * dash) / (count - 1)
        ax.plot([x_start, x_end], [y_start, y_end], transform=ax.transAxes,
                color='white', lw=linewidth, linestyle=(0, (dash / linewidth, gap / linewidth)),
                dash_capstyle='butt', scalex=False, scaley=False, zorder=6.2)


def inset_axis_samples(limits, length_inches):
    """按成图像素中心采样，多出的不足一个像素对称分在两端，由插图边框裁剪。"""
    pixel_span = length_inches * PDF_RASTER_DPI
    count = math.ceil(pixel_span)
    step = (limits[1] - limits[0]) / pixel_span
    start = (limits[0] + limits[1] - count * step) / 2
    return start + (np.arange(count) + 0.5) * step, (start, start + count * step)


def add_phase_inset(ax_a, case_name):
    """在相图面板 ax_a 右下角嵌入同色标转折区局部放大插图。"""
    P_case = PR.CASES[case_name]
    pts = case_points(P_case)
    b, z_sw, z_cusp, r_star, r_hat = pts['b'], pts['z_sw'], pts['z_cusp'], pts['r_star'], pts['r_hat']
    z_lim = INSET_WINDOWS[case_name]['z_lim']
    r_lim = INSET_WINDOWS[case_name]['r_lim']

    # 1. 主图上缩小菱形标记并给极短内部跳变段加轻浅紫边，使引线落点利落
    for line in list(ax_a.lines):
        if line.get_marker() == 'D':
            line.set_markersize(1.55)
            line.set_markeredgewidth(0.32)
            line.set_zorder(6.5)

    r_int_main = np.linspace(r_star, r_hat, 80)
    z_int_main = 2.0 * (b + (1.0 - b) * np.sqrt(r_int_main))
    ax_a.plot(z_int_main, r_int_main, color=HALO_COLOR, lw=1.35, solid_capstyle='round', zorder=4.8)
    ax_a.plot(z_int_main, r_int_main, color=PURPLE_INSET, lw=0.85, solid_capstyle='round', zorder=5.2)

    # 2. 创建插图坐标轴
    ax_in = ax_a.inset_axes(list(INSET_RECT), zorder=7.0)
    ax_in.set_xlim(z_lim)
    ax_in.set_ylim(r_lim)

    # 3. 与主图完全一致的 [0, 0.8] parula 背景场（高密网格确保跳变线两侧色彩边界锐利）
    inset_inches = ax_in.get_window_extent().transformed(ax_in.figure.dpi_scale_trans.inverted())
    zg, z_extent = inset_axis_samples(z_lim, inset_inches.width)
    rg, r_extent = inset_axis_samples(r_lim, inset_inches.height)
    U = np.zeros((rg.size, zg.size), dtype=float)
    for j, rr in enumerate(rg):
        for i, zz in enumerate(zg):
            x_opt, _, _ = AL.argmin_state(float(zz), b, 1.0, float(rr))
            U[j, i] = 1.0 - x_opt
    field = ax_in.imshow(
        U, extent=(*z_extent, *r_extent), origin='lower', aspect='auto', interpolation='none',
        cmap=PC.palette(), vmin=BQ.U_MIN, vmax=BQ.U_MAX, zorder=0.5,
    )
    field.set_clip_path(ax_in.patch)

    # 4. 辅助虚线（菱形上方竖直灰虚线 + 双白色水平虚线对齐 r_* 与 r_hat）
    ax_in.plot([z_sw, z_sw], [r_hat, r_lim[1]], color=VLINE_COLOR, ls=(0, (3.2, 2.8)),
               lw=0.48, alpha=0.85, zorder=2.2)
    ax_in.plot([z_lim[0], z_cusp], [r_star, r_star], color='white', ls=(0, (2.4, 2.0)),
               lw=0.50, alpha=0.93, zorder=2.5)
    ax_in.plot([z_lim[0], z_sw], [r_hat, r_hat], color='white', ls=(0, (2.4, 2.0)),
               lw=0.50, alpha=0.93, zorder=2.5)

    # 5. 三条结构分界线（黑：连续切换；亮紫：内部跳变；红：由仅隔离跳入两者并用）
    r_int = np.linspace(r_star, r_hat, 200)
    z_int = 2.0 * (b + (1.0 - b) * np.sqrt(r_int))
    r_end = np.linspace(r_hat, r_lim[1], 120)
    z_end = np.array([z0_of_r(rr, b, z_sw) for rr in r_end])

    ax_in.plot([z_sw, z_sw], [r_lim[0], r_hat], color=P.BLACK, lw=0.78, zorder=3.2)
    ax_in.plot(z_int, r_int, color=PURPLE_INSET, lw=1.05, zorder=3.6)
    ax_in.plot(z_end, r_end, color=RED_INSET, lw=0.92, zorder=3.6)

    # 6. 两个临界点标记（白底深边空心圆与空心菱形）
    ax_in.plot(z_cusp, r_star, 'o', ms=3.4, mfc='white', mec=EDGE_DARK, mew=0.58, zorder=5.0)
    ax_in.plot(z_sw, r_hat, 'D', ms=3.2, mfc='white', mec=EDGE_DARK, mew=0.60, zorder=5.0)

    # 7. 细边框与白色 9 pt 刻度（横轴三位小数对齐两临界点，纵轴标 r_* 与 r_hat）
    for sp in ax_in.spines.values():
        sp.set_color(FRAME_COLOR)
        sp.set_linewidth(0.45)
        sp.set_zorder(5.9)

    ax_in.set_xticks([z_cusp, z_sw])
    ax_in.set_xticklabels([f'{z_cusp:.3f}', f'{z_sw:.3f}'], color='white', fontsize=9.0)
    ax_in.set_yticks([r_star, r_hat])
    ax_in.set_yticklabels([r'$r_*$', r'$\hat{r}$'], color='white', fontsize=9.0)
    ax_in.tick_params(axis='x', which='both', direction='out', top=False, bottom=True,
                      length=2.1, width=0.45, color=FRAME_COLOR, labelcolor='white', pad=2.0)
    ax_in.tick_params(axis='y', which='both', direction='out', right=False, left=True,
                      length=2.1, width=0.45, color='white', labelcolor='white', pad=2.0)
    ax_in.minorticks_off()

    add_inset_locator(ax_a, z_lim, r_lim)

    return dict(
        case=case_name,
        inset_rect_axes=list(INSET_RECT),
        locator_size_pt=list(LOCATOR_SIZE_PT),
        z_lim=list(z_lim),
        r_lim=list(r_lim),
        z_cusp=float(z_cusp),
        z_sw=float(z_sw),
        r_star=float(r_star),
        r_hat=float(r_hat),
        xticks=[f'{z_cusp:.3f}', f'{z_sw:.3f}'],
        yticks=['r_*', 'r_hat'],
        u_min=float(U.min()),
        u_max=float(U.max()),
        grid_shape=[int(rg.size), int(zg.size)],
    )


def save_new4bs(fig, stem):
    fig_dir = ROOT / 'paper/figures/new4bs'
    prev_dir = ROOT / 'paper/tmp/new4bs'
    fig_dir.mkdir(parents=True, exist_ok=True)
    prev_dir.mkdir(parents=True, exist_ok=True)
    sizes = B.text_sizes(fig)
    pdf = fig_dir / f'{stem}.pdf'
    png = prev_dir / f'{stem}.png'
    fig.savefig(pdf, dpi=PDF_RASTER_DPI)
    fig.savefig(png, dpi=300)
    plt.close(fig)
    w_in, h_in = fig.get_size_inches()
    return dict(
        pdf=pdf.relative_to(ROOT).as_posix(),
        sha256=B.sha(pdf),
        raster_dpi=PDF_RASTER_DPI,
        size_mm=[round(float(w_in) * 25.4, 3), round(float(h_in) * 25.4, 3)],
        fonts=B.fonts_of(pdf),
        text_sizes_pt=sizes,
    )


def main():
    B.apply_style()
    bq_rec = json.loads((RESULTS / 'new4bq_phase_uc.json').read_text(encoding='utf-8'))
    bj_rec = json.loads((RESULTS / 'new4bj_figures.json').read_text(encoding='utf-8'))

    figures_rec = {}
    with plt.rc_context(F2.RC):
        # 图 5（Main6）：基准参数
        fig5, chk5, u5 = BQ.draw_main6()
        inset5 = add_phase_inset(fig5.axes[0], 'base')
        out5 = save_new4bs(fig5, 'Main6')
        figures_rec['Main6'] = dict(
            inputs_sha256=bq_rec['figures']['Main6']['inputs_sha256'],
            superseded=dict(
                path=bq_rec['figures']['Main6']['output']['pdf'],
                sha256=bq_rec['figures']['Main6']['output']['sha256'],
            ),
            superseded_new4bj=dict(
                path=bj_rec['figures']['Main6']['output']['pdf'],
                sha256=bj_rec['figures']['Main6']['output']['sha256'],
            ),
            output=out5,
            checks=chk5,
            u_stats=u5,
            inset=inset5,
        )

        # 图 7（Main8）：西安参数
        fig7, chk7, u7 = BQ.draw_main8()
        inset7 = add_phase_inset(fig7.axes[0], 'xian')
        out7 = save_new4bs(fig7, 'Main8')
        figures_rec['Main8'] = dict(
            inputs_sha256=bq_rec['figures']['Main8']['inputs_sha256'],
            superseded=dict(
                path=bq_rec['figures']['Main8']['output']['pdf'],
                sha256=bq_rec['figures']['Main8']['output']['sha256'],
            ),
            superseded_new4bj=dict(
                path=bj_rec['figures']['Main8']['output']['pdf'],
                sha256=bj_rec['figures']['Main8']['output']['sha256'],
            ),
            output=out7,
            checks=chk7,
            u_stats=u7,
            inset=inset7,
        )

    # 登记被退出的单独补充图 S5（原 S6.pdf，历史文件只读保留）
    retired_s6 = dict(
        label='fig:sup:phase-detail',
        tex='paper/supplement_sections/S5_weight_structure.tex',
        reason='转折区局部放大已直接内嵌于正文图 5(a) 与图 7(a) 右下角插图，不再单列补充图 S5',
        archived_pdfs={
            p: B.sha(ROOT / p) for p in (
                'paper/figures/new4bq/S6.pdf',
                'paper/figures/new4bj/S6.pdf',
                'paper/figures/new4bi/S6.pdf',
                'paper/figures/new4t/S6.pdf',
            )
        },
    )

    receipt = dict(
        task='NEW-4bs',
        authorization=AUTH,
        script='nr_audit/plot_new4bs_phase_insets.py',
        scientific_activity=dict(
            ode_solves=0,
            phase_background_solves=0,
            new_classifications=0,
            fits=0,
            inset_state_argmin_evals=sum(math.prod(item['inset']['grid_shape']) for item in figures_rec.values()),
        ),
        figures=figures_rec,
        retired_figures=dict(S6=retired_s6),
    )
    dump(RESULTS / 'new4bs_phase_insets.json', receipt)
    for k, v in figures_rec.items():
        print(f"{k}: {v['output']['pdf']} size={v['output']['size_mm']} "
              f"min_pt={min(float(s) for s in v['output']['text_sizes_pt'])} fonts={v['output']['fonts']}")


if __name__ == '__main__':
    main()
