"""NEW-4bq：正文图 5（Main6）、图 7（Main8）、补充放大图（S6）改画 u_c^*(S)，并去掉四幅热图（含补充图 S4）的色柱顶部标题。

热图底色、基准剖面与跳变边界复用只读缓存，由既有缓存中的
y = (1 - c_c^*(S)/c_0) / (1 - S_c/S) 精确换算 u_c^*(S) = y * (1 - S_c/S)；
西安五条剖面及其跳变位置直接读取经校验的存档；红色等值线按全局最优分支计算。
前三张图统一色标 [0, 0.8] 与 parula 色图，保留 NEW-4bn 的刻度、线型、星号与字体规范；
补充图 S4 复用既有数据与版面，仅去掉四个色柱上方的标题。

运行（仓库根目录）：
  $env:PYTHONIOENCODING='utf-8'; $env:PYTHONUTF8='1'
  E:/anaconda/envs/thesis/python.exe nr_audit/plot_new4bq_phase_uc.py

输出：
  paper/figures/new4bq/Main6.pdf, Main8.pdf, S6.pdf, S4.pdf
  paper/tmp/new4bq/*.png（预览，不入库）
  nr_audit/results/new4bq_phase_uc.json
"""
import json

import numpy as np
from matplotlib.colors import Normalize
from matplotlib.contour import ContourSet
from matplotlib.image import NonUniformImage
from matplotlib.path import Path as PlotPath

import allocation as AL
import params as PR
import plot_figure7 as F7
import plot_new4ap_fig8 as A
import plot_new4bj_figures as B
import preview_style_heatmaps as H
from audit_common import ROOT, RESULTS, dump
from plot_new4bn_fig5 import TICKS

P, F2, PC, plt = B.P, B.F2, B.PC, B.plt

U_MIN, U_MAX = 0.0, 0.8
U_LEVELS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]
PROFILE_RECEIPT = RESULTS / 'new4ap_fig8.json'
AUTH = (
    '作者 2026-12-07 拍板选 A 并要求去掉色柱顶部标题：正文图 5、图 7 及补充放大图 S6 背景改画接触归一化强度 u_c^*(S) 且不加色柱标题，'
    '补充图 S4 同步去掉色柱顶部标题，删除原命题 5.4 及其证明'
)


def _pick_contour_label_pos(cs, z_lo, z_hi, r_lo, r_hi, prefer_z=None):
    """在 (S/S_c, log r) 归一化空间中沿每条等高线最长段选一个避开边缘的内点。"""
    lz_span = max(z_hi - z_lo, 1e-9)
    lr_lo, lr_hi = np.log(r_lo), np.log(r_hi)
    lr_span = max(lr_hi - lr_lo, 1e-9)
    positions = []
    for k, segs in enumerate(cs.allsegs):
        valid = [s for s in segs if len(s) >= 2]
        if not valid:
            continue
        seg = max(
            valid,
            key=lambda s: np.hypot(np.diff(s[:, 0]) / lz_span, np.diff(np.log(s[:, 1])) / lr_span).sum(),
        )
        # 过滤靠近四条边框的点，避开刻度与色界
        in_box = (
            (seg[:, 0] >= z_lo + 0.05 * lz_span)
            & (seg[:, 0] <= z_hi - 0.06 * lz_span)
            & (seg[:, 1] >= np.exp(lr_lo + 0.05 * lr_span))
            & (seg[:, 1] <= np.exp(lr_hi - 0.06 * lr_span))
        )
        cand = seg[in_box] if np.any(in_box) else seg
        if prefer_z is not None and k in prefer_z:
            tz = prefer_z[k]
            idx = int(np.argmin(np.abs(cand[:, 0] - tz)))
            positions.append(tuple(cand[idx]))
        else:
            # 沿弧长取约 48% 处（避开两端与红线交点）
            ds = np.hypot(np.diff(cand[:, 0]) / lz_span, np.diff(np.log(cand[:, 1])) / lr_span)
            arc = np.concatenate(([0.0], np.cumsum(ds)))
            total = arc[-1] if len(arc) else 0.0
            frac = 0.45 if k < 3 else 0.50
            idx = int(np.argmin(np.abs(arc - frac * total))) if total > 0 else len(cand) // 2
            positions.append(tuple(cand[idx]))
    return positions


def contour_segments(b, z_star, level, r_limits):
    """返回固定接触降幅的各段 (S/S_c, r) 等值线，同一段内的驻点都全局最优。"""
    x = 1.0 - level  # 接触率与常规接触率之比

    def weight(z):
        # 将 p=zx 代入附录的驻点方程 E(p;z,r)=0，解出正权重 r。
        p = z * x
        factor = 3 * p - p**2 - 2 * b
        if p <= 1 or factor <= 0:
            return np.nan
        return p**3 * (z - p) * (z + p - 2 * b) / (z**2 * (p - 1) * factor)

    def is_optimal(z):
        r = weight(z)
        if not r_limits[0] <= r <= r_limits[1]:
            return False
        minimum = AL.argmin_state(z, b, 1.0, r)[1]
        cost = AL.objective_x(x, z, b, 1.0, r)
        # 比较成本，以保留跳点处的两个并列最小点。容差只用于浮点舍入。
        return cost - minimum <= 4e-14 * max(1.0, abs(minimum))

    def refine_end(inside, outside):
        for _ in range(40):
            mid = (inside + outside) / 2
            if is_optimal(mid):
                inside = mid
            else:
                outside = mid
        return inside

    z_grid = np.linspace(1.0, z_star, 3001)
    valid = np.array([is_optimal(z) for z in z_grid])
    changes = np.diff(np.r_[False, valid, False].astype(int))
    segments = []
    for start, stop in zip(np.flatnonzero(changes == 1), np.flatnonzero(changes == -1)):
        z = z_grid[start:stop]
        if start > 0:
            z = np.r_[refine_end(z[0], z_grid[start - 1]), z]
        if stop < z_grid.size:
            z = np.r_[z, refine_end(z[-1], z_grid[stop])]
        segments.append(np.column_stack((z, [weight(value) for value in z])))
    return segments


def phase_panel_uc(ax, data, arrays, case, prefer_z=None):
    c = data['cases'][case]
    z, r, Y = (arrays[f'{case}_{v}'] for v in ('z', 'r', 'y'))
    U = Y * (1.0 - 1.0 / z[None, :])
    ax.set(yscale='log', xlim=(1.0, c['z_star']), ylim=(0.92, 20.0))
    ax.autoscale(False)
    pc = ax.pcolormesh(z, r, U, cmap=PC.palette(), vmin=U_MIN, vmax=U_MAX, shading='auto', rasterized=True)
    segments = [contour_segments(c['b'], c['z_star'], level, ax.get_ylim()) for level in U_LEVELS]
    cs = ContourSet(ax, U_LEVELS, segments, colors=[P.RED], linestyles='-.', linewidths=0.7, zorder=1.6)
    pos = _pick_contour_label_pos(cs, 1.0, c['z_star'], 0.92, 20.0, prefer_z=prefer_z)
    ax.clabel(
        cs,
        fmt=lambda v: f'{v:g}',
        fontsize=F2.STYLE['note'],
        inline=True,
        inline_spacing=1.5,
        colors=['black'],
        manual=pos,
    )
    for kind in ('internal', 'endpoint'):
        pts = [(p['z'], p['r']) for p in c['gamma'] if p['kind'] == kind]
        if kind == 'endpoint' and pts:
            pts.append((c['z_star'], c['r_C']))
        if pts:
            ax.plot(*zip(*pts), color=P.JUMP[kind], lw=F2.STYLE['lw_ref'])
    ax.plot([c['z_sw'], c['z_sw']], [0.9, c['r_hat']], color=P.JUMP['continuous'], lw=F2.STYLE['lw_ref'])
    ax.plot(c['z_sw'], c['r_hat'], 'D', ms=2.6, mfc='white', mec=P.BLACK, mew=0.5, zorder=6)
    ax.plot(c['z_star'], c['r_C'], 'v', ms=3.0, color=P.BLACK, zorder=6, clip_on=False)
    ax.set_yticks(TICKS, [str(t) for t in TICKS])
    ax.minorticks_off()
    ax.set_xlabel(B.S_LABEL)
    ax.set_ylabel(r'$r=w_q/w_c$')
    ep = [p for p in c['gamma'] if p['kind'] == 'endpoint']
    slope = (ep[-1]['z'] - ep[-2]['z']) / (ep[-1]['r'] - ep[-2]['r'])
    tail = dict(
        last_sample=dict(z=ep[-1]['z'], r=ep[-1]['r']),
        endpoint=dict(z=c['z_star'], r=c['r_C']),
        z_extrapolated_at_r_C=ep[-1]['z'] + slope * (c['r_C'] - ep[-1]['r']),
    )
    chk = dict(
        r_cont=c['r_cont'],
        r_hat=c['r_hat'],
        r_C=c['r_C'],
        z_sw=c['z_sw'],
        z_star=c['z_star'],
        gamma_points=len(c['gamma']),
        endpoint_tail=tail,
    )
    u_stats = dict(min=float(U.min()), max=float(U.max()), levels=list(U_LEVELS), color_limits=[U_MIN, U_MAX])
    return pc, chk, u_stats


def add_uc_colorbar(fig, pc, cax, ticks=None):
    cb = fig.colorbar(pc, cax=cax)
    if ticks is not None:
        cb.set_ticks(ticks)
    cb.outline.set_linewidth(F2.STYLE['lw_axes'])
    cb.ax.tick_params(labelsize=F2.STYLE['tick'], length=3.5, width=F2.STYLE['lw_axes'], pad=2.5)
    return cb


def draw_main6():
    data, arrays, render = P.load_phase()
    par = json.loads((P.JX / 'input_manifest.json').read_text(encoding='utf-8'))['cases']['baseline']['parameters']
    c = data['cases']['base']
    fig, ax_a, cax, ax_b, ax_c = B.phase_layout()
    pc, chk, u_stats = phase_panel_uc(ax_a, data, arrays, 'base')
    add_uc_colorbar(fig, pc, cax, ticks=[0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
    xs = [arrays[f'profile_{k}_x'] for k in range(len(P.REP))]
    jumps = [next(p['jumps'] for p in render['profile_jumps'] if p['r'] == rv) for rv in P.REP]
    B.profiles_panels(
        ax_b, ax_c, arrays['profile_z'], xs, jumps, P.REP, par['q0'], par['c0'],
        c['z_star'], c['z_sw'], (2.5, 10.4), (-0.02, 1.2), 0.02, -0.15,
    )
    B.s_increasing(ax_a, ax_c)
    ax_a.set_title('(a)')
    ax_b.set_title('(b)')
    ax_c.set_title('(c)')
    ax_b.set_ylabel(r'$c_c^{\ast}(S)$')
    ax_c.set_ylabel(r'$q_c^{\ast}(S)$')
    return fig, chk, u_stats


def draw_main8():
    X = PR.CASES['xian']
    case = json.loads((A.W3 / 'xian_theta001.json').read_text(encoding='utf-8'))['phase']['case']
    with np.load(A.W3 / 'xian_phase.npz') as d:
        arrays = {k: d[k] for k in d.files}
    profile_record = json.loads(PROFILE_RECEIPT.read_text(encoding='utf-8'))
    assert A.sha(A.NPZ_OUT) == profile_record['profiles_npz']['sha256']
    readings = profile_record['readings']
    assert [row['r'] for row in readings] == list(A.REP)
    jumps = [row['jumps'] for row in readings]
    with np.load(A.NPZ_OUT) as d:
        zp = d['profile_z']
        xs = [d[f'profile_{k}_x'] for k in range(len(A.REP))]
    fig, ax_a, cax, ax_b, ax_c = B.phase_layout()
    pc, chk, u_stats = phase_panel_uc(ax_a, dict(cases=dict(xian=case)), arrays, 'xian')
    add_uc_colorbar(fig, pc, cax, ticks=[0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
    B.profiles_panels(
        ax_b, ax_c, zp, xs, jumps, A.REP, X.q0, X.c0,
        case['z_star'], case['z_sw'], (0.2 * X.c0, 1.04 * X.c0), (X.q0 - 0.09, 1.15),
        -0.008, -0.15 * X.c0 / 10,
    )
    ax_b.set_yticks([4, 6, 8, 10, 12])
    B.s_increasing(ax_a, ax_c)
    ax_a.set_title('(a)')
    ax_b.set_title('(b)')
    ax_c.set_title('(c)')
    ax_b.set_ylabel(r'$c_c^{\ast}(S)$')
    ax_c.set_ylabel(r'$q_c^{\ast}(S)$')
    return fig, chk, u_stats


def _s6_branch_layers_uc(ax, z, r, values_u, samples, point, zero_boundary):
    """沿用 preview_style_heatmaps.s6_branch_display_layers 的显示分区逻辑，仅把场量换为 u_c^*(S)。"""
    internal = []
    for row in samples:
        for edge in row['breakpoints']:
            if F7.edge_kind(edge) == 'internal':
                zz = edge['z']
                internal.append([row['r'], zz, 1.0 - edge['x_left'], 1.0 - edge['x_right']])
    internal = np.asarray(sorted(internal, key=lambda row: row[0]))
    assert len(internal) > 1 and np.all(internal[:, 2] >= internal[:, 3])
    rc, rh = point['r_cont'], point['r_hat']
    jump = np.vstack(([point['cusp_state'], rc], internal[:, [1, 0]], [point['z_sw'], rh]))
    jump = jump[np.argsort(jump[:, 1])]
    after_hat = zero_boundary[zero_boundary[:, 1] > rh]
    strong_polygon = np.vstack(([z[0], rc], jump, after_hat, [z[0], r[-1]]))
    weak_outer = zero_boundary[(zero_boundary[:, 1] > rc) & (zero_boundary[:, 1] < rh)]
    weak_polygon = np.vstack((jump, weak_outer[::-1], [point['z_sw'], rc]))
    strong, weak = values_u.copy(), values_u.copy()
    strong_keep = np.ones(values_u.shape, dtype=bool)
    weak_keep = np.ones(values_u.shape, dtype=bool)
    for j, rr in enumerate(r):
        if rr < rc:
            continue
        outer = float(np.interp(rr, zero_boundary[:, 1], zero_boundary[:, 0]))
        jump_at = float(np.interp(rr, jump[:, 1], jump[:, 0])) if rr <= rh else outer
        keep = z <= jump_at
        assert np.any(keep)
        strong_keep[j] = keep
        strong[j, ~keep] = values_u[j, np.flatnonzero(keep)[-1]]
        if rr <= rh:
            keep_weak = (z >= jump_at) & (z < outer)
            weak_keep[j] = keep_weak
            good = np.flatnonzero(keep_weak)
            if len(good):
                weak[j, :good[0]] = values_u[j, good[0]]
                weak[j, good[-1] + 1:] = values_u[j, good[-1]]
            else:
                side_r = np.r_[internal[:, 0], rh]
                side_u = np.r_[internal[:, 3], 0.0]
                weak[j, :] = np.interp(rr, side_r, side_u)
        else:
            weak_keep[j] = False
            weak[j, :] = 0.0
    assert np.array_equal(strong[strong_keep], values_u[strong_keep])
    assert np.array_equal(weak[weak_keep], values_u[weak_keep])
    for displayed, polygon, order in (
        (strong, strong_polygon, 0.2),
        (weak, weak_polygon, 0.3),
    ):
        image = NonUniformImage(
            ax, interpolation='bilinear', cmap=PC.palette(),
            norm=Normalize(U_MIN, U_MAX), origin='lower', zorder=order,
        )
        image.set_data(z, r, displayed)
        ax.add_image(image)
        image.set_clip_path(PlotPath(polygon), ax.transData)
        image.set_clip_box(ax.bbox)


def draw_s6():
    cs_path = RESULTS / 'new4d_cost_structure.json'
    data = json.loads(F7.DATA.read_text(encoding='utf-8'))
    F7.validate_cached_inputs(data)
    arrays = dict(np.load(F7.NPZ, allow_pickle=False))
    closed_form = json.loads(cs_path.read_text(encoding='utf-8'))
    colors = dict(continuous=P.BLACK, endpoint=P.RED, internal=H.PURPLE)
    H_MM = 74
    fig = plt.figure(figsize=(B.TW, H_MM * B.MM))
    left, right, bottom, top, gap_ab, cw = 0.075, 0.935, 12.5 / H_MM, 1.0 - 5.5 / H_MM, 0.075, 0.018
    w = (right - left - gap_ab - cw - 0.03 * 0.5) / 2
    ax_a = fig.add_axes([left, bottom, w, top - bottom])
    ax_b = fig.add_axes([left + w + gap_ab, bottom, w, top - bottom])
    cg = w * 0.06 * (1 + 0.045) / 2
    cax = fig.add_axes([left + 2 * w + gap_ab + cg, bottom, cw, top - bottom])
    axes = [ax_a, ax_b]
    panel_stats = {}
    mesh_last = None
    for k, (case, ax) in enumerate(zip(('base', 'xian'), axes)):
        z, r = arrays[case + '_z'], arrays[case + '_r']
        background_r, background_y = arrays[case + '_background_r'], arrays[case + '_background_y']
        background_u = background_y * (1.0 - 1.0 / z[None, :])
        mesh = NonUniformImage(
            ax, interpolation='bilinear', cmap=PC.palette(),
            norm=Normalize(U_MIN, U_MAX), origin='lower', zorder=0,
        )
        mesh.set_data(z, background_r, background_u)
        ax.add_image(mesh)
        mesh.set_clip_box(ax.bbox)
        mesh_last = mesh
        zero_boundary = []
        boundary_vertices = {}
        for kind, color in colors.items():
            xs = []
            for row in data['cases'][case]['samples']:
                values = [b['z'] for b in row['breakpoints'] if F7.edge_kind(b) == kind]
                xs.append(values[0] if values else np.nan)
            xs = np.asarray(xs)
            ax.plot(xs, r, color=color, lw=F2.STYLE['lw_ref'])
            ax.scatter(xs, r, color=color, s=0.65, zorder=4, linewidths=0)
            boundary_vertices[kind] = np.column_stack((xs, r))
            if kind in ('continuous', 'endpoint'):
                zero_boundary.extend([float(xx), float(rr)] for xx, rr in zip(xs, r) if np.isfinite(xx))
        point = closed_form['cases'][case]
        known_endpoint = [point['z_sw'], point['r_hat']]
        for kind, which in (('endpoint', 'min'), ('continuous', 'max')):
            vertices = boundary_vertices[kind]
            vertices = vertices[np.isfinite(vertices[:, 0])]
            index = int(np.argmin(vertices[:, 1]) if which == 'min' else np.argmax(vertices[:, 1]))
            start = vertices[index].tolist()
            if not np.allclose(start, known_endpoint, rtol=0, atol=1e-14):
                ax.plot([start[0], known_endpoint[0]], [start[1], known_endpoint[1]],
                        color=colors[kind], lw=F2.STYLE['lw_ref'], zorder=2)
        zero_boundary.append([point['z_sw'], point['r_hat']])
        zero_boundary = np.asarray(sorted(zero_boundary, key=lambda row: row[1]))
        assert abs(zero_boundary[0, 1] - r[0]) < 1e-12
        assert abs(zero_boundary[-1, 1] - r[-1]) < 1e-12
        zero_polygon = np.vstack(([z[-1], r[0]], zero_boundary, [z[-1], r[-1]]))
        ax.fill(zero_polygon[:, 0], zero_polygon[:, 1], facecolor=PC.palette()(0),
                edgecolor='none', antialiased=False, zorder=1)
        zero_at_rows = np.interp(background_r, zero_boundary[:, 1], zero_boundary[:, 0])
        zero_nodes = z[None, :] >= zero_at_rows[:, None]
        assert background_u[zero_nodes & (background_u > 1e-12)].size == 0
        _s6_branch_layers_uc(ax, z, background_r, background_u, data['cases'][case]['samples'], point, zero_boundary)
        ax.axvline(point['z_sw'], color=F2.GRAY, ls='--', lw=F2.STYLE['lw_vline'], zorder=1.5)
        ax.plot(point['cusp_state'], point['r_cont'], 'o', ms=4, mfc='none', mec=P.BLACK, mew=0.7, zorder=6)
        ax.plot(point['z_sw'], point['r_hat'], 'D', ms=3.8, mfc='none', mec=P.BLACK, mew=0.7, zorder=6)
        ax.set(xlim=(z[0], z[-1]), ylim=(r[0], r[-1]), xlabel=B.S_LABEL)
        if case == 'base':
            ax.set_xticks([2.255, 2.260, 2.265, 2.270], ['2.255', '2.260', '2.265', '2.270'])
        else:
            ax.set_xticks([2.51, 2.52, 2.53, 2.54, 2.55, 2.56])
        if k == 0:
            ax.set_ylabel(r'$r=w_q/w_c$')
        ax.set_title(f'({chr(97 + k)})')
        panel_stats[case] = dict(
            u_min=float(background_u.min()),
            u_max=float(background_u.max()),
            color_limits=[U_MIN, U_MAX],
            cusp=[point['cusp_state'], point['r_cont']],
            switch=[point['z_sw'], point['r_hat']],
        )
    add_uc_colorbar(fig, mesh_last, cax, ticks=[0.0, 0.2, 0.4, 0.6, 0.8])
    B.polish(fig)
    return fig, panel_stats


def main():
    B.apply_style()
    B.FIG = ROOT / 'paper/figures/new4bq'
    B.PREVIEW = ROOT / 'paper/tmp/new4bq'
    old_bj = json.loads((RESULTS / 'new4bj_figures.json').read_text(encoding='utf-8'))['figures']

    # 输入校验
    m6_inputs = [RESULTS / n for n in ('new4d_figure7.json', 'new4d_figure7.npz', 'new4d_figure7_render.json')]
    m6_inputs.append(P.JX / 'input_manifest.json')
    m8_inputs = A.check_inputs()
    m8_sha = {k: v['sha256'] for k, v in m8_inputs.items()}
    m8_sha[A.NPZ_OUT.relative_to(ROOT).as_posix()] = P.sha(A.NPZ_OUT)
    m8_sha[PROFILE_RECEIPT.relative_to(ROOT).as_posix()] = P.sha(PROFILE_RECEIPT)
    s6_inputs = [F7.DATA, F7.NPZ, RESULTS / 'new4d_cost_structure.json']

    figures_rec = {}
    with plt.rc_context(F2.RC):
        fig, chk6, u6 = draw_main6()
        assert json.loads(json.dumps(chk6)) == old_bj['Main6']['checks']
        out6 = B.save(fig, 'Main6')
        old_m6 = ROOT / 'paper/figures/new4bn/Main6.pdf'
        figures_rec['Main6'] = dict(
            inputs_sha256={p.relative_to(ROOT).as_posix(): P.sha(p) for p in m6_inputs},
            superseded=dict(path=old_m6.relative_to(ROOT).as_posix(), sha256=P.sha(old_m6)),
            superseded_new4bj=dict(path='paper/figures/new4bj/Main6.pdf', sha256=P.sha(ROOT / 'paper/figures/new4bj/Main6.pdf')),
            output=out6,
            u_c_stats=u6,
            checks_equal_new4bj=True,
        )

        fig, chk8, u8 = draw_main8()
        assert json.loads(json.dumps(chk8)) == old_bj['Main8']['checks']
        out8 = B.save(fig, 'Main8')
        old_m8 = ROOT / 'paper/figures/new4bn/Main8.pdf'
        figures_rec['Main8'] = dict(
            inputs_sha256=m8_sha,
            representative_r=list(A.REP),
            superseded=dict(path=old_m8.relative_to(ROOT).as_posix(), sha256=P.sha(old_m8)),
            superseded_new4bj=dict(path='paper/figures/new4bj/Main8.pdf', sha256=P.sha(ROOT / 'paper/figures/new4bj/Main8.pdf')),
            output=out8,
            u_c_stats=u8,
            checks_equal_new4bj=True,
            profiles_equal_new4ap=True,
        )

        fig, s6_stats = draw_s6()
        out_s6 = B.save(fig, 'S6')
        old_s6 = ROOT / 'paper/figures/new4bj/S6.pdf'
        figures_rec['S6'] = dict(
            inputs_sha256={p.relative_to(ROOT).as_posix(): P.sha(p) for p in s6_inputs},
            superseded=dict(path=old_s6.relative_to(ROOT).as_posix(), sha256=P.sha(old_s6)),
            output=out_s6,
            panels=s6_stats,
        )

    # 补充图 S4：复用 plot_new4bj_figures.s4()，仅清空四个色柱顶部标题
    orig_save = B.save
    removed_s4_titles = []

    def wrapped_save_s4(fig, name):
        assert name == 'S4'
        for cax in fig.axes[1::2]:
            removed_s4_titles.append(cax.get_title())
            cax.set_title('')
        assert removed_s4_titles == [r'$t_1$', r'$\Delta t$', r'$t_{\rm end}$', r'$I_{t_{\rm cum}}$'], removed_s4_titles
        return orig_save(fig, name)

    B.save = wrapped_save_s4
    try:
        res_s4 = B.s4()
    finally:
        B.save = orig_save
    old_s4_bp = ROOT / 'paper/figures/new4bp/S4.pdf'
    old_s4_bj = ROOT / 'paper/figures/new4bj/S4.pdf'
    s4_inputs = [
        H.BASELINE / 'landscape_summary.csv',
        ROOT / 'scenario1_threshold_landscape/common/critical_c0_for_eta.m',
        ROOT / 'scenario1_threshold_landscape/scripts/plot_heatmaps.m',
    ]
    figures_rec['S4'] = dict(
        inputs_sha256={p.relative_to(ROOT).as_posix(): P.sha(p) for p in s4_inputs},
        superseded=dict(path=old_s4_bp.relative_to(ROOT).as_posix(), sha256=P.sha(old_s4_bp)),
        superseded_new4bj=dict(path=old_s4_bj.relative_to(ROOT).as_posix(), sha256=P.sha(old_s4_bj)),
        output=res_s4['output'],
        removed_colorbar_titles=removed_s4_titles,
    )

    dump('new4bq_phase_uc.json', dict(
        script='nr_audit/plot_new4bq_phase_uc.py',
        authorization=AUTH,
        color_quantity='u_c^*(S) = 1 - c_c^*(S)/c_0 = y * (1 - S_c/S)',
        color_limits=[U_MIN, U_MAX],
        contour_levels=list(U_LEVELS),
        contour_method='固定 u_c^*，由驻点条件求 r；按全局最小值逐段筛选，二分定位段端点。',
        figures=figures_rec,
        scientific_activity=dict(
            ode_solves=0,
            phase_background_solves=0,
            new_classifications=0,
            fits=0,
            note='全部相图背景由既有只读缓存换算 u_c^* = y*(1-S_c/S)；西安五条剖面及其跳变位置直接读取经校验的存档；红色等值线按全局最优分支计算',
        ),
    ))
    print(json.dumps({k: v['output'] for k, v in figures_rec.items()}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
