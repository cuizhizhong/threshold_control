"""NEW-4bs（2026-12-10 作者确认写入）：正文图 5、图 7 加入右下角放大插图，删去单独旧图 S5（S6.pdf）。"""
import hashlib
import json
import re
import subprocess

import pytest

from conftest import SRC
import new4bj_supersede as NB

ROOT = SRC.ROOT
RECEIPT = SRC.HERE / 'results/new4bs_phase_insets.json'
TEXT_WIDTH_MM = 452.9679 / 72 * 25.4


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


@pytest.mark.parametrize('name', ['Main6', 'Main8'])
def test_receipt_and_outputs(name):
    rec = json.loads(RECEIPT.read_text(encoding='utf-8'))
    item = rec['figures'][name]
    for p, h in [
        *item['inputs_sha256'].items(),
        (item['output']['pdf'], item['output']['sha256']),
        (item['superseded']['path'], item['superseded']['sha256']),
        (item['superseded_new4bj']['path'], item['superseded_new4bj']['sha256']),
    ]:
        assert sha(p) == h, p
    out = item['output']
    assert abs(out['size_mm'][0] - TEXT_WIDTH_MM) < 0.05
    assert out['fonts'] and all(re.search(r'TimesNewRoman|STIXGeneral', f) for f in out['fonts']), out['fonts']
    assert min(float(s) for s in out['text_sizes_pt']) >= 8.5, out['text_sizes_pt']
    listing = subprocess.check_output(['pdfimages', '-list', str(ROOT / out['pdf'])], text=True)
    images = [line.split() for line in listing.splitlines() if line.lstrip()[:1].isdigit()]
    assert out['raster_dpi'] == 600 and len(images) == 3
    assert all(row[2] == 'image' and row[12:14] == ['600', '600'] for row in images), images
    # 插图的每个像素对应一次实际采样。
    assert item['inset']['grid_shape'] in [[int(row[4]), int(row[3])] for row in images]
    act = rec['scientific_activity']
    assert act['ode_solves'] == act['phase_background_solves'] == act['new_classifications'] == act['fits'] == 0


def test_inset_geometry_and_ticks():
    rec = json.loads(RECEIPT.read_text(encoding='utf-8'))
    in5 = rec['figures']['Main6']['inset']
    in7 = rec['figures']['Main8']['inset']
    assert in5['inset_rect_axes'] == in7['inset_rect_axes']
    assert in5['xticks'] == ['2.259', '2.265']
    assert in7['xticks'] == ['2.506', '2.548']
    assert in5['yticks'] == in7['yticks'] == ['r_*', 'r_hat']
    assert in5['z_lim'][0] < in5['z_cusp'] < in5['z_sw'] < in5['z_lim'][1]
    assert in5['r_lim'][0] < in5['r_star'] < in5['r_hat'] < in5['r_lim'][1]
    assert in7['z_lim'][0] < in7['z_cusp'] < in7['z_sw'] < in7['z_lim'][1]
    assert in7['r_lim'][0] < in7['r_star'] < in7['r_hat'] < in7['r_lim'][1]


@pytest.mark.parametrize('name,case', [('Main6', 'base'), ('Main8', 'xian')])
def test_locator_and_inset_artists(name, case, monkeypatch):
    import numpy as np
    from matplotlib.colors import same_color
    import plot_new4bs_phase_insets as plot

    # 此处检验绘图对象与坐标映射；正式网格的结果由收据和图件哈希核对。
    item = json.loads(RECEIPT.read_text(encoding='utf-8'))['figures'][name]
    monkeypatch.setattr(plot.AL, 'argmin_state', lambda *args: (1., 0., None))
    fig, ax, *_ = plot.B.phase_layout()
    try:
        ax.set(xlim=(1, item['checks']['z_star']), ylim=(.92, 20), yscale='log')
        plot.add_phase_inset(ax, case)
        inset, = ax.child_axes
        image, = inset.images
        assert image.get_interpolation() == 'none' and image.get_clip_on()
        assert image.get_array().shape == tuple(item['inset']['grid_shape'])
        assert not any(same_color(line.get_color(), plot.HALO_COLOR) for line in inset.lines)

        box, = ax.patches
        axes_pt = ax.get_window_extent().size * 72 / fig.dpi
        np.testing.assert_allclose(box.get_bbox().size * axes_pt, (10, 8.4))
        guides = [line for line in ax.lines if line.is_dashed() and same_color(line.get_color(), 'white')]
        assert len(guides) == 2
        x, y, _, height = plot.INSET_RECT
        bounds = box.get_bbox()
        starts = [(bounds.x1, bounds.y1), (bounds.x1, bounds.y0)]
        ends = [(x, y + height), (x, y)]
        for line, start, end in zip(guides, starts, ends):
            np.testing.assert_allclose(line.get_xydata(), [start, end])
    finally:
        plot.plt.close(fig)


def test_manuscript_uses_new4bs_and_retires_s6():
    rec = json.loads(RECEIPT.read_text(encoding='utf-8'))
    ret = rec['retired_figures']['S6']
    for p, h in ret['archived_pdfs'].items():
        assert sha(p) == h, p

    num = text('paper/sections/06_numerics.tex')
    assert '{figures/new4bs/Main6.pdf}' in num and '{figures/new4bq/Main6.pdf}' not in num
    bw = (SRC.HERE / 'results/new4bw_fig2.json').exists()
    assert ('右下角插图放大过渡区附近' if bw else '右下角插图放大 $(S_{\\rm sw}/S_c,\\hat r)$ 附近区域') in num
    assert 'fig:sup:phase-detail' not in num

    s6 = text('paper/supplement_sections/S6_xian.tex')
    assert ('{figures/new4bs/Main8.pdf}' in s6 or NB.fig_superseded_by_new4bv('Main8', s6)) and '{figures/new4bq/Main8.pdf}' not in s6
    assert '实线、标记与插图同正文图~\\ref*{fig:joint:phase}(a)' in s6

    s5 = text('paper/supplement_sections/S5_weight_structure.tex')
    assert 'fig:sup:phase-detail' not in s5 and 'S6.pdf' not in s5
    assert '在正文图~\\ref*{fig:joint:phase}(a) 与图~\\ref{fig:xian:joint}(a) 的转折区插图中' in s5
    assert '{figures/new4br/S6_weight_trajectories.pdf}' in s5
