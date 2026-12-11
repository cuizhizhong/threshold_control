"""按日区间右端点重绘西安全过程图。模型轨迹和观测值仅读取既有 CSV。"""
import json

import plot_new4bj_figures as B
import plot_new4w_figures as W
from audit_common import RESULTS, ROOT, dump

NAME = 'xian_strategy_process'
PREVIOUS_RECEIPT = RESULTS / 'new4bp_icum.json'
CSV_INPUTS = (W.XI / 'observed.csv', W.XI / 'timeseries.csv', W.W3 / 'xian_trajectories.csv')


def build_figure(previous):
    """沿用上一版的启动、退出时刻、设计阈值及五面板版式。"""
    markers = previous['checks']
    fig, checks = W.draw_strategy_process(t1=markers['t1'], t2=markers['t2'],
                                          t2_opt=markers['t2_opt'], eta=markers['eta'],
                                          observations_at_day_end=True)
    B.format_fig8(fig)
    label = previous['relabeled']
    hits = B.relabel(fig, label['old'], label['new'])
    assert hits == label['hits']
    return fig, checks


def main():
    previous = json.loads(PREVIOUS_RECEIPT.read_text(encoding='utf-8'))['figures'][NAME]
    old_pdf = previous['output']['pdf']
    assert B.sha(ROOT / old_pdf) == previous['output']['sha256'], old_pdf
    inputs = {}
    for path in CSV_INPUTS:
        rel = path.relative_to(ROOT).as_posix()
        digest = B.text_sha(path)
        assert digest == previous['inputs'][rel]['content_sha256'], rel
        inputs[rel] = dict(sha256=B.sha(path), content_sha256=digest)

    B.apply_style()
    with B.plt.rc_context(W.PC.RC):
        fig, checks = build_figure(previous)
        for field in ('t1', 't2', 't2_opt', 'eta', 'xend', 'q_only', 'cost_optimal'):
            assert checks[field] == previous['checks'][field], field
        points = fig.axes[3].collections[0].get_offsets()
        checks['observations'] = dict(count=len(points), first=points[0].tolist(), last=points[-1].tolist())
        output = B.save(fig, NAME, figure_dir=ROOT / 'paper/figures/new4bu',
                        preview_dir=ROOT / 'paper/tmp/new4bu')

    dump('new4bu_fig8.json', dict(script='nr_audit/plot_new4bu_fig8.py', inputs=inputs,
                                 previous_receipt=PREVIOUS_RECEIPT.relative_to(ROOT).as_posix(),
                                 superseded=dict(path=old_pdf, sha256=previous['output']['sha256']),
                                 checks=checks, output=output,
                                 scientific_activity=dict(ode_solves=0, optimization_solves=0, fits=0)))
    print(output['pdf'], checks['observations'], 't_obs_end =', checks['t_obs_end'])


if __name__ == '__main__':
    main()
