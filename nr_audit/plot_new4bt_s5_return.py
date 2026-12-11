"""NEW-4bt：生成补充 S5 的 2x2 控制轨迹对比图（平均隔离 14 d 后解除隔离情景）。

数据来源：仅读取 nr_audit/results/new4w/return14_summary.json 及
nr_audit/new4w_return14/results/ 下既有且经 DOP853 完整五仓室回放核验的轨迹 JSON，
不启动优化、不重解 ODE，运行前校验所有轨迹的 duration 与 J 与汇总表严格一致。

样式规范：严格对齐 NEW-4bj / NEW-4bl / NEW-4br（Times New Roman + STIX、1:1 版心宽、
与正文图 4 相同的控制配色体系，并在 (b) 右上角放置统一图例）。

运行（仓库根目录）：
  $env:PYTHONIOENCODING='utf-8'; $env:PYTHONUTF8='1'
  E:/anaconda/envs/thesis/python.exe nr_audit/plot_new4bt_s5_return.py

输出：
  paper/figures/new4bt/S5_return_controls.pdf
  paper/tmp/new4bt/S5_return_controls.png
  nr_audit/results/new4bt_s5_return.json
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from matplotlib.lines import Line2D

import params as PR
import plot_new4bj_figures as B
from audit_common import ROOT, dump

F2, plt = B.F2, B.plt

SUMMARY_PATH = ROOT / 'nr_audit/results/new4w/return14_summary.json'
EVAL_DIR = ROOT / 'nr_audit/new4w_return14/results/evaluations'
REF_DIR = ROOT / 'nr_audit/new4w_return14/results/references'

PURPLE = (0.494, 0.184, 0.556)
ORANGE = '#D55E00'
INK = '#222222'
GRAY = '#777777'

LW_MAIN = 1.4
LW_REF = 0.95
LW_VLINE = 0.8
NOTE_PT = 8.5

STYLES = {
    'c_only': dict(
        label='Contact reduction only',
        color=F2.GREEN,
        ls='-',
        lw=LW_MAIN,
        zorder=2.5,
    ),
    'q_only': dict(
        label='Quarantine-only control',
        color=F2.BLUE,
        ls='-',
        lw=LW_MAIN + 0.35,
        zorder=2.8,
    ),
    'cost': dict(
        label='Cost-optimal (re-optimized)',
        color=PURPLE,
        ls='-',
        lw=LW_MAIN,
        zorder=3.6,
    ),
    'opt_noreturn': dict(
        label='No-return cost-optimal law',
        color=ORANGE,
        ls='--',
        lw=LW_MAIN - 0.05,
        zorder=4.2,
    ),
}
ORDER = ('c_only', 'q_only', 'cost', 'opt_noreturn')

AUTH = (
    '作者 2026-12-11 确认采用补充 S5 完整打磨版并新增 2x2 控制轨迹对比图，'
    '基于既有 new4w 14 d 解除隔离正式结果只读回放绘图'
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def find_cost_eval_file(case: str, target: dict) -> Path:
    matches = []
    for f in sorted(EVAL_DIR.glob(f'{case}_*.json')):
        j = json.loads(f.read_text(encoding='utf-8'))
        if (
            j.get('method') == 'DOP853'
            and j.get('feasible') is True
            and abs(float(j.get('duration', -1.0)) - float(target['duration'])) < 1e-12
            and abs(float(j.get('J', -1.0)) - float(target['J'])) < 1e-12
        ):
            matches.append(f)
    if len(matches) != 1:
        raise RuntimeError(f'{case} cost replay JSON 匹配异常: {[m.name for m in matches]}')
    return matches[0]


def load_case_trajectories(summary: dict, case: str, inputs_sha: dict) -> dict:
    c_sum = summary['cases'][case]
    items = {}
    for kind in ORDER:
        if kind == 'cost':
            ref_metrics = c_sum['optimization']['cost']['final_replay']
            path = find_cost_eval_file(case, ref_metrics)
        else:
            ref_metrics = c_sum['references'][kind]
            path = REF_DIR / f'{case}_{kind}.json'
        rel = path.relative_to(ROOT).as_posix()
        inputs_sha[rel] = sha256(path)
        j = json.loads(path.read_text(encoding='utf-8'))
        assert j['feasible'] is True, (case, kind)
        assert abs(float(j['duration']) - float(ref_metrics['duration'])) < 1e-12, (case, kind)
        assert abs(float(j['J']) - float(ref_metrics['J'])) < 1e-12, (case, kind)
        assert abs(float(j['C_Tcut']) - float(ref_metrics['C_Tcut'])) < 1e-9, (case, kind)
        tr = j['trajectory']
        items[kind] = dict(
            path=rel,
            t1=float(j['t1']),
            t2=float(j['t2']),
            duration=float(j['duration']),
            J=float(j['J']),
            C_Tcut=float(j['C_Tcut']),
            t=np.asarray(tr['t_platform'], dtype=float),
            c=np.asarray(tr['c_platform'], dtype=float),
            q=np.asarray(tr['q_platform'], dtype=float),
        )
    return items


def draw_panel(ax, items: dict, col: str, base_val: float, tmax: float, show_t1_vline: bool):
    t1 = items['q_only']['t1']
    t2_min = min(items[k]['t2'] for k in ORDER)

    # 启动前与退出后的常规控制段（黑色实线）
    ax.plot([0.0, t1], [base_val, base_val], color=INK, lw=LW_MAIN, zorder=4.6)
    ax.plot([t2_min, tmax], [base_val, base_val], color=INK, lw=LW_MAIN, zorder=1.8)
    ax.axhline(base_val, color=INK, lw=LW_REF, ls='-.', alpha=0.62, zorder=0.8)
    if show_t1_vline:
        ax.axvline(t1, color=GRAY, lw=LW_VLINE, ls=(0, (1.2, 2.0)), zorder=0.6)

    for kind in ORDER:
        it = items[kind]
        st = STYLES[kind]
        y = it[col]
        t = it['t']
        ax.plot(t, y, color=st['color'], ls=st['ls'], lw=st['lw'], zorder=st['zorder'])
        # 启动处若跳变则补竖点线；多条控制起跳值相同时只画一条（c 画绿线，q 画蓝线），避免多色点线混叠
        if abs(float(y[0]) - base_val) > 1e-4:
            if (col == 'c' and kind == 'c_only') or (col == 'q' and kind == 'q_only'):
                ax.plot(
                    [t1, t1],
                    [base_val, float(y[0])],
                    color=st['color'],
                    lw=LW_VLINE,
                    ls=':',
                    zorder=st['zorder'] - 0.05,
                )
        # 退出时刻 t2 用同色白边圆点标在常规控制线上
        ax.plot(
            it['t2'],
            base_val,
            marker='o',
            ms=4.0,
            mfc=st['color'],
            mec='white',
            mew=0.4,
            zorder=5.5 + 0.05 * ORDER.index(kind),
        )


def draw_figure(base_items: dict, xian_items: dict):
    w_in = B.TW
    h_in = 110.0 * B.MM
    fig, axes = plt.subplots(2, 2, figsize=(w_in, h_in))
    fig.subplots_adjust(left=0.088, right=0.985, top=0.945, bottom=0.095, wspace=0.25, hspace=0.40)

    P_base = PR.BASE
    P_xian = PR.XIAN
    tmax_base = 45.0
    tmax_xian = 1860.0

    ax_bc, ax_bq = axes[0, 0], axes[0, 1]
    ax_xc, ax_xq = axes[1, 0], axes[1, 1]

    draw_panel(ax_bc, base_items, 'c', P_base.c0, tmax_base, show_t1_vline=True)
    draw_panel(ax_bq, base_items, 'q', P_base.q0, tmax_base, show_t1_vline=True)
    draw_panel(ax_xc, xian_items, 'c', P_xian.c0, tmax_xian, show_t1_vline=False)
    draw_panel(ax_xq, xian_items, 'q', P_xian.q0, tmax_xian, show_t1_vline=False)

    # 坐标范围、标题与轴标签
    ax_bc.set_xlim(0.0, tmax_base)
    ax_bc.set_ylim(1.8, 11.2)
    ax_bc.set_ylabel('$c(t)$')
    ax_bc.set_xlabel('$t$ (days)')
    ax_bc.set_title('(a)')

    ax_bq.set_xlim(0.0, tmax_base)
    ax_bq.set_ylim(-0.04, 0.85)
    ax_bq.set_ylabel('$q(t)$')
    ax_bq.set_xlabel('$t$ (days)')
    ax_bq.set_title('(b)')

    ax_xc.set_xlim(0.0, tmax_xian)
    ax_xc.set_ylim(2.0, 14.3)
    ax_xc.set_ylabel('$c(t)$')
    ax_xc.set_xlabel('$t$ (days)')
    ax_xc.set_title('(c)')

    ax_xq.set_xlim(0.0, tmax_xian)
    ax_xq.set_ylim(0.26, 0.92)
    ax_xq.set_ylabel('$q(t)$')
    ax_xq.set_xlabel('$t$ (days)')
    ax_xq.set_title('(d)')

    # 参照水平线标签 c_0, q_0 与启动时刻标注
    ax_bc.annotate('$c_0$', (tmax_base * 0.985, P_base.c0), xytext=(0, 2.8),
                   textcoords='offset points', fontsize=NOTE_PT, ha='right', va='bottom', color=INK)
    ax_bq.annotate('$q_0$', (tmax_base * 0.985, P_base.q0), xytext=(0, 3.0),
                   textcoords='offset points', fontsize=NOTE_PT, ha='right', va='bottom', color=INK)
    ax_xc.annotate('$c_0$', (tmax_xian * 0.985, P_xian.c0), xytext=(0, 2.8),
                   textcoords='offset points', fontsize=NOTE_PT, ha='right', va='bottom', color=INK)
    ax_xq.annotate('$q_0$', (tmax_xian * 0.985, P_xian.q0), xytext=(0, 3.0),
                   textcoords='offset points', fontsize=NOTE_PT, ha='right', va='bottom', color=INK)

    t1_b = base_items['q_only']['t1']
    ax_bc.annotate('$t_1$', (t1_b, 1.8), xytext=(-2.2, 2.5),
                   textcoords='offset points', fontsize=NOTE_PT, ha='right', va='bottom', color=INK)
    ax_bq.annotate('$t_1$', (t1_b, P_base.q0), xytext=(-2.2, 3.0),
                   textcoords='offset points', fontsize=NOTE_PT, ha='right', va='bottom', color=INK)

    # 统一图例放在 (b) 右上角空白处
    handles = [
        Line2D([], [], color=STYLES[k]['color'], ls=STYLES[k]['ls'], lw=STYLES[k]['lw'], label=STYLES[k]['label'])
        for k in ('q_only', 'cost', 'opt_noreturn', 'c_only')
    ]
    ax_bq.legend(
        handles=handles,
        loc='upper right',
        ncol=1,
        handlelength=1.8,
        handletextpad=0.5,
        labelspacing=0.30,
        borderpad=0.45,
        borderaxespad=0.5,
    )

    fig.align_ylabels([ax_bc, ax_xc])
    fig.align_ylabels([ax_bq, ax_xq])
    return fig


def main():
    summary = json.loads(SUMMARY_PATH.read_text(encoding='utf-8'))
    inputs_sha = {SUMMARY_PATH.relative_to(ROOT).as_posix(): sha256(SUMMARY_PATH)}
    base_items = load_case_trajectories(summary, 'base', inputs_sha)
    xian_items = load_case_trajectories(summary, 'xian', inputs_sha)

    B.apply_style()
    B.FIG = ROOT / 'paper/figures/new4bt'
    B.PREVIEW = ROOT / 'paper/tmp/new4bt'
    rc = dict(F2.RC)
    rc.update({
        'xtick.direction': 'in',
        'ytick.direction': 'in',
        'xtick.top': True,
        'ytick.right': True,
        'legend.frameon': True,
        'legend.fancybox': False,
        'legend.edgecolor': 'k',
        'legend.framealpha': 1.0,
        'patch.linewidth': F2.STYLE['lw_axes'],
        'lines.solid_capstyle': 'butt',
    })
    with plt.rc_context(rc):
        fig = draw_figure(base_items, xian_items)
        out = B.save(fig, 'S5_return_controls')

    def summarize(items):
        return {
            k: dict(
                source=v['path'],
                points=int(len(v['t'])),
                t1=v['t1'],
                t2=v['t2'],
                duration=v['duration'],
                J=v['J'],
                C_Tcut=v['C_Tcut'],
                c_min=float(np.min(v['c'])),
                c_max=float(np.max(v['c'])),
                q_min=float(np.min(v['q'])),
                q_max=float(np.max(v['q'])),
            )
            for k, v in items.items()
        }

    receipt = dict(
        script='nr_audit/plot_new4bt_s5_return.py',
        authorization=AUTH,
        omega_inv_days=14.0,
        weights=dict(wc=1.0, wq=2.0),
        scientific_activity=dict(ode_solves=0, optimization_solves=0),
        inputs_sha256=inputs_sha,
        output=out,
        trajectories=dict(base=summarize(base_items), xian=summarize(xian_items)),
    )
    dump('new4bt_s5_return.json', receipt)
    print(json.dumps(receipt['output'], ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
