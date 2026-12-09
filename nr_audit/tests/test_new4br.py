"""NEW-4br（2026-12-09 作者确认写入）：补充图 S6（五个成本权重的时间轨迹与 (S, I) 数值相图）及正文/补充文字核验。"""
import hashlib
import json
import re

import pytest

from conftest import SRC

ROOT = SRC.ROOT
RECEIPT = SRC.HERE / 'results/new4br_s6_trajectories.json'


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def test_receipt_and_figure_identity():
    rec = json.loads(RECEIPT.read_text(encoding='utf-8'))
    out = rec['output']
    assert out['pdf'] == 'paper/figures/new4br/S6_weight_trajectories.pdf'
    assert sha(out['pdf']) == out['sha256']
    assert out['size_mm'][0] == pytest.approx(159.8, abs=0.1)
    assert out['size_mm'][1] == pytest.approx(166.0, abs=0.1)
    fonts = out['fonts']
    assert fonts and all(re.search(r'TimesNewRoman|STIXGeneral', f) for f in fonts), fonts


def test_trajectories_accuracy_and_table1_match():
    rec = json.loads(RECEIPT.read_text(encoding='utf-8'))
    rows = rec['trajectories']
    assert [row['r'] for row in rows] == [1.0, 2.0, 3.17, 5.0, 15.0]
    md = rec['max_diagnostics']
    assert md['plateau_abs_dev'] < 1e-9
    assert md['exit_S_error_abs'] < 1e-9
    assert md['mass_residual_persons'] < 1e-9
    assert md['dt_sim_vs_state_rel'] < 1e-11
    assert md['J_sim_vs_state_rel'] < 1e-11

    # 控制时长与清零时间随权重严格递增，且 t_end - dt 对全部权重相同（推论 4.4(i)）
    dts = [row['dt'] for row in rows]
    tends = [row['t_end'] for row in rows]
    assert dts == sorted(dts) and len(set(dts)) == 5
    assert tends == sorted(tends) and len(set(tends)) == 5
    offsets = [row['t_end'] - row['dt'] for row in rows]
    for off in offsets[1:]:
        assert off == pytest.approx(offsets[0], abs=1e-9)

    # r=2 核对表 1 指标
    r2 = rows[1]
    assert f"{r2['dt']:.2f}" == '7.75'
    assert f"{r2['t_end']:.2f}" == '35.62'
    assert f"{r2['total_infections_to_clearance']:.1f}" == '306.6'
    assert f"{r2['arc_Sq_new']:.1f}" == '363.0'
    assert f"{r2['J']:.2f}" == '2.12'


def test_manuscript_text_and_numbers_match_receipt():
    rec = json.loads(RECEIPT.read_text(encoding='utf-8'))
    by_r = {row['r']: row for row in rec['trajectories']}

    ch6 = text('paper/sections/06_numerics.tex')
    s5 = text('paper/supplement_sections/S5_weight_structure.tex')

    dt_r1 = f"{by_r[1.0]['dt']:.2f}"
    dt_r15 = f"{by_r[15.0]['dt']:.2f}"
    tend_r1 = f"{by_r[1.0]['t_end']:.2f}"
    tend_r15 = f"{by_r[15.0]['t_end']:.2f}"
    qonly_common = f"{by_r[1.0]['q_only_duration']:.2f}"
    qonly_r5 = f"{by_r[5.0]['q_only_duration']:.2f}"
    ipeak = f"{by_r[1.0]['I_peak_routine']:.1f}"

    assert by_r[2.0]['q_only_duration'] == pytest.approx(by_r[1.0]['q_only_duration'], abs=1e-12)
    assert by_r[3.17]['q_only_duration'] == pytest.approx(by_r[1.0]['q_only_duration'], abs=1e-12)
    assert by_r[15.0]['q_only_duration'] == 0.0

    for snippet in (
        f'由 $r=1$ 时的约 ${dt_r1}$ d 增至 $r=15$ 时的约 ${dt_r15}$ d',
        r'推论~\ref{cor:joint:whole-epidemic}(i)',
        r'补充材料第~\ref{sec:sup:weight-jumps}~节（补充图~\ref*{fig:sup:weight-trajectories}）',
    ):
        assert snippet in ch6, snippet

    for snippet in (
        '{figures/new4br/S6_weight_trajectories.pdf}',
        r'\label{fig:sup:weight-trajectories}',
        f'由 $r=1$ 时的约 ${dt_r1}$ d 增至 $r=15$ 时的约 ${dt_r15}$ d',
        f'由约 ${tend_r1}$ d 同步后移至约 ${tend_r15}$ d',
        f'仅约 ${qonly_common}$ d',
        f'缩短至约 ${qonly_r5}$ d',
        f'约 ${ipeak}$ 人',
        '彩色圆点标出各权重的退出时刻 $t_2$',
    ):
        assert snippet in s5, snippet
