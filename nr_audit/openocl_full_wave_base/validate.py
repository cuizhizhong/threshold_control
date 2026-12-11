"""独立回放 OpenOCL 的区间常值控制。每段重新启动积分器，并定位区间内极值。"""
import csv
import json

import numpy as np
from scipy.integrate import solve_ivp
from scipy.io import loadmat
from scipy.optimize import brentq

from references import ETA, INITIAL, P, RESULTS, SC, rates, save_trajectory


def blocks(mask):
    ends = np.flatnonzero(np.diff(np.r_[False,mask,False]))
    return ends.reshape(-1,2)


def dump_csv(path, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def replay(r, u, method='DOP853', detailed=False):
    w = 0 if r['model'] == 'main' else 1/14
    t = np.asarray(r['t'])
    y = np.array(INITIAL,float)
    points, intervals = [], []
    peak, peak_t = 0., 0.
    mass_error, min_state = 0., 0.
    mesh_error = 0.
    threshold_tail = None
    last_plus = int(np.flatnonzero(np.any(u>0,axis=1))[-1])+1
    t_off = float(t[last_plus])
    t_on = float(t[np.flatnonzero(np.any(u>0,axis=1))[0]])
    off_state = None
    post_peak, post_peak_t = 0., 0.

    def step(a,b,uc,uq):
        nonlocal y, peak, peak_t, mass_error, min_state, post_peak, post_peak_t
        def change(time, value):
            return P.beta*P.c0*(1-uc)*(1-P.q0)*(1-uq)*value[0]/P.N - P.gamma
        sol = solve_ivp(lambda time,value: rates(value,uc,uq,w),(a,b),y,
                        method=method,rtol=2e-11,atol=2e-13,events=change,
                        max_step=min(.25,b-a),dense_output=True)
        if not sol.success:
            raise ArithmeticError(sol.message)
        # 控制切换点两侧都纳入检查。一段内 I 的所有驻点由增长率过零给出。
        roots = sol.t_events[0]
        ts = np.unique(np.r_[a,roots,b])
        vals = sol.sol(ts)[1]
        imax = int(vals.argmax())
        high, where = float(vals[imax]),float(ts[imax])
        if high > peak:
            peak,peak_t = high,where
        if a >= t_off and high > post_peak:
            post_peak,post_peak_t = high,where
        sample = np.unique(np.r_[sol.t,ts,(a+b)/2])
        ys = sol.sol(sample)
        mass_error = max(mass_error,float(np.max(abs(ys[:5].sum(axis=0)-P.N))))
        min_state = min(min_state,float(ys[:5].min()))
        if detailed:
            # 每个驻点与阈值邻域的入口、出口都保留在导出轨迹内。
            band_pts = []
            for band in [.01,.001]:
                for left,right,vl,vr in zip(ts,ts[1:],vals,vals[1:]):
                    target = ETA-band
                    if (vl-target)*(vr-target)<0:
                        band_pts.append(brentq(lambda d: sol.sol(d)[1]-target,left,right))
            draw_t = np.unique(np.r_[np.linspace(a,b,max(2,int(np.ceil((b-a)/.05))+1)),ts,band_pts])
            yy = sol.sol(draw_t).T
            points.extend([tt,*row,uc,uq] for tt,row in zip(draw_t,yy))
        intervals.append((a,b,high,float(vals.min()),where,y[0],y[1],uc,uq))
        y = sol.y[:,-1]

    for k,(a,b) in enumerate(zip(t,t[1:])):
        if a == t_off:
            off_state = y.copy()
        step(a,b,*u[k])
        mesh_error = max(mesh_error,abs(y[1]-ETA*np.exp(r['li'][k+1])))
    if t_off == t[-1]:
        off_state = y.copy()
    susceptible = lambda: y[0] + (y[2] if w else 0.)
    at_T = float(susceptible())
    clock = float(t[-1])
    if at_T <= SC:
        threshold_tail = clock
    # 从窗口末端严格恢复常规。直至不可再增长，继续画出衰减轨迹。
    while clock < t[-1]+10 or threshold_tail is None:
        if clock > t[-1]+2000:
            raise ArithmeticError('尚未进入可核验的常规衰减区')
        step(clock,clock+5,0.,0.)
        clock += 5
        if threshold_tail is None and susceptible() <= SC:
            threshold_tail = clock
    j1,j2 = y[-2:]
    costs = np.array([np.dot(np.diff(t),u.sum(axis=1)),
                      np.dot(np.diff(t),u[:,0]**2+2*u[:,1]**2)])
    cost_error = float(np.max(np.abs(costs-y[-2:])))
    feasible = bool(r['success'] and peak <= ETA and mass_error < 1e-7
                    and min_state >= -1e-9 and cost_error < 2e-8
                    and u.min() >= 0 and u.max() <= 1 and threshold_tail is not None)
    result = dict(peak=peak,peak_t=peak_t,excess=max(0.,peak-ETA),margin_people=ETA-peak,
                  J1=float(j1),J2=float(j2),t_on=t_on,t_off=t_off,
                  off_S=float(off_state[0]),off_I=float(off_state[1]),post_peak=post_peak,
                  post_peak_t=post_peak_t,mass_error=mass_error,min_compartment=min_state,
                  cost_error=cost_error,mesh_I_difference=mesh_error,tail_test_start=threshold_tail,
                  S_or_U_at_T=at_T,feasible=feasible)
    return result,np.array(points),np.array(intervals)


def remove_barrier_tails(u,eps):
    # IPOPT 的内点解会留下微弱干预。只改首尾或整条可忽略的通道，再完整回放。
    out = u.copy()
    mask = np.any(out>eps,axis=1)
    idx = np.flatnonzero(mask)
    out[:idx[0]] = 0.
    out[idx[-1]+1:] = 0.
    out[:,np.max(out,axis=0)<1e-8] = 0.
    return out


def classify_arcs(r, intervals):
    a,b,high,low,where,s,i,uc,uq = intervals.T
    h = float(r['h'])
    cap = ETA*(1-r['margin'])
    # 平台上常值控制近似连续反馈，每一短段内的峰谷差为 O(h^2)。
    flat = (low > cap-ETA*.14*h*h) & (high > cap-ETA*.01*h*h) & (np.maximum(uc,uq)>1e-4)
    arcs = []
    for left,right in blocks(flat):
        if b[right-1]-a[left] >= 4*h:
            arcs.append(dict(start=a[left],end=b[right-1],S_start=s[left],S_end=s[right]))
    return arcs


def describe(r, points, intervals):
    a,b,_,_,_,_,_,uc,uq = intervals.T
    near = {}
    for band in [.01,.001]:
        periods = []
        for left,right in blocks(points[:,2] >= ETA-band-2e-11):
            periods.append([points[left,0],points[right-1,0]])
        near[str(band)] = periods
    full_q = [[a[left],b[right-1]] for left,right in blocks(uq>.999)]
    return dict(flat_arcs=classify_arcs(r,intervals),near_threshold=near,full_q=full_q,max_uc=float(uc.max()),
                max_uq=float(uq.max()),first_uc=float(uc[0]),first_uq=float(uq[0]))


def main():
    references = json.loads((RESULTS/'references.json').read_text())
    evidence,summary = [],{}
    base = RESULTS/'mesh'
    for model in ('main','return14'):
        for objective in ('linear','quadratic'):
            key = f'{model}_{objective}'
            metric = 'J1' if objective=='linear' else 'J2'
            candidates = []
            for f in sorted(base.glob(f'{key}_*.mat')):
                r = loadmat(f,simplify_cells=True)['run']
                u = np.column_stack((r['uc'],r['uq']))
                res,_,intervals = replay(r,u)
                assert max(abs(res['J1']-r['J1']),abs(res['J2']-r['J2']))<2e-8
                dist = np.where(np.max(u,axis=1)>1e-4)[0]
                arcs = classify_arcs(r,intervals)
                evidence.append(dict(model=model,objective=objective,level=r['level'],seed=r['seed'],
                    T=r['T'],h=r['h'],status=r['status'],iteration=r['iter'],
                    cap_margin_fraction=r['margin'],on_at_1e4=r['t'][dist[0]],off_at_1e4=r['t'][dist[-1]+1],
                    platform_intervals=json.dumps([[arc['start'],arc['end']] for arc in arcs]),**res))
                if res['feasible']:
                    candidates.append((res[metric],r,u))
            if not candidates:
                raise ArithmeticError(f'{key} 的全部网格均未通过')
            _,r,original = min(candidates,key=lambda v:v[0])
            for eps in (1e-4,1e-5,1e-6,0.):
                u = remove_barrier_tails(original,eps) if eps else original.copy()
                v,points,intervals = replay(r,u,detailed=True)
                if v['feasible']:
                    break
            if not v['feasible'] or v[metric] > references[model][metric]:
                raise ArithmeticError(f'{key} 最终候选未通过可行性或成本上界检查')
            if v[metric] > references[model]['q_only'][metric]:
                raise ArithmeticError(f'{key} 成本超过仅隔离阈值策略')
            check,_,_ = replay(r,u,method='RK45')
            peak_difference = abs(v['peak']-check['peak'])
            if not check['feasible'] or peak_difference>1e-7:
                raise ArithmeticError(f'{key} 两次独立回放不一致')
            s = dict(**v,**describe(r,points,intervals),level=r['level'],h=r['h'],
                     zero_tail_eps=eps,raw_J1=r['J1'],raw_J2=r['J2'],peak_method_difference=peak_difference,
                     threshold_reference=references[model][metric],
                     saving_percent=100*(1-v[metric]/references[model][metric]))
            summary[key]=s
            if model == 'main':
                S,I = v['off_S'],v['off_I']
                expected = I if S <= SC else I+P.kappa0*(S-SC)+P.rho1*np.log(SC/S)
                s['post_peak_analytic_difference'] = abs(v['post_peak']-expected)
                assert s['post_peak_analytic_difference'] < 1e-7
            save_trajectory(RESULTS/f'{key}_trajectory.csv',points)
            c = P.c0*(1-u[:,0])
            q = P.q0+(1-P.q0)*u[:,1]
            np.savetxt(RESULTS/f'{key}_controls.csv',np.c_[r['t'][:-1],r['t'][1:],u,c,q],
                       delimiter=',',header='t_start,t_end,uc,uq,c,q',comments='',fmt='%.17g')
            print(key,json.dumps(s),flush=True)
    dump_csv(RESULTS/'convergence.csv',evidence)
    table = []
    for key,res in summary.items():
        model,objective = key.split('_')
        arc = res['flat_arcs'][0]
        table.append(dict(model=model,objective=objective,
            J1_days=res['J1'],J2_days=res['J2'],peak_people=res['peak'],
            maximum_excess_people=res['excess'],literal_hit=bool(res['peak']>=ETA),
            first_within_0p001_days=res['near_threshold']['0.001'][0][0],
            onset_days=res['t_on'],plateau_start_days=arc['start'],plateau_end_days=arc['end'],
            plateau_end_S=arc['S_end'],exit_days=res['t_off'],exit_S=res['off_S'],exit_I=res['off_I'],
            post_exit_peak_days=res['post_peak_t'],post_exit_peak_people=res['post_peak']))
    dump_csv(RESULTS/'summary.csv',table)
    (RESULTS/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')


if __name__=='__main__':
    main()
