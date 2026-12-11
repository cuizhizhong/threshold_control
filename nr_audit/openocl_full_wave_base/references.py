"""按现稿的阈值策略生成初猜、比较轨迹与两种成本的可行上界。"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parent
AUDIT = ROOT.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(AUDIT))
from params import BASE as P
from state_integrals import Policy

RESULTS = ROOT / 'results'
ETA = P.eta
SC = P.S_c
INITIAL = [P.S0, P.I0, P.Sq0, P.Iq0, P.R0, 0., 0.]
COLUMNS = 't,S,I,Sq,Iq,R,J1,J2,uc,uq'


def save_trajectory(path,rows):
    values = np.asarray(rows)
    c = P.c0*(1-values[:,8])
    q = P.q0+(1-P.q0)*values[:,9]
    np.savetxt(path,np.column_stack((values,c,q)),delimiter=',',header=COLUMNS+',c,q',
               comments='',fmt='%.16g')


def rates(y, uc, uq, omega):
    s, i, sq, iq = y[:4]
    c = P.c0 * (1 - uc)
    q = P.q0 + (1 - P.q0) * uq
    contacts = c * s * i / P.N
    infected = P.beta * contacts
    traced = (1 - P.beta) * q * contacts
    return [-infected - traced + omega * sq, (1-q)*infected - P.gamma*i,
            traced - omega*sq, q*infected - P.delta_q*iq, P.gamma*i + P.delta_q*iq,
            uc + uq, uc**2 + 2*uq**2]


def make_reference(model):
    omega = 0 if model == 'main' else 1/14
    def hit(t, y):
        return y[1] - ETA
    hit.terminal = True
    hit.direction = 1
    routine = lambda t, y: (0., 0.)
    opts = dict(method='DOP853', rtol=2e-12, atol=2e-13, dense_output=True)
    pre = solve_ivp(lambda t,y: rates(y,0,0,omega), [0,60], INITIAL, events=hit, **opts)
    t1 = float(pre.t_events[0][0])
    if model == 'main':
        source = json.loads((AUDIT/'results/new4br_s6_trajectories.json').read_text())
        ref = next(item for item in source['trajectories'] if item['r'] == 2)
        t2 = ref['t2']
        policy = Policy(P, 'opt', wc=1, wq=2)
        bounds = [t1, t1 + ref['q_only_duration'], t2]
        expected = ref['J']
        def active(t, y):
            z = max(1., min(policy.z_star, y[0]/SC))
            x = float(policy.x(z))
            return 1-x, 1-1/(x*z)
    else:
        source = AUDIT/'return_optimal_control_14d/results/collocation/base_cost_best.json'
        ref = json.loads(source.read_text())
        t2 = t1 + ref['duration']
        values = np.array(ref['lambda_values'])
        assert ref.get('interpolation', 'linear') == 'linear'
        bounds = np.linspace(t1, t2, len(values))
        expected = 2.7647035865453056
        def active(t, y):
            z = y[0]/SC
            lam = np.interp(t, bounds, values)
            x = 1/z + lam*(1-1/z)
            return 1-x, 1-1/(x*z)
    segments = [(pre, routine)]
    state = pre.y[:, -1]
    for a,b,ctrl in [(a,b,active) for a,b in zip(bounds[:-1],bounds[1:])] + [(t2,120.,routine)]:
        sol = solve_ivp(lambda t,y: rates(y,*ctrl(t,y),omega), (a,b), state,
                        max_step=1.0, **opts)
        assert sol.success
        state = sol.y[:, -1]
        segments.append((sol,ctrl))
    rows = []
    for sol,ctrl in segments:
        ts = np.linspace(sol.t[0], sol.t[-1], max(2,int(np.ceil((sol.t[-1]-sol.t[0])/.025))+1))
        ys = sol.sol(ts)
        rows.extend([t,*y,*ctrl(t,y)] for t,y in zip(ts,ys.T))
    assert abs(state[-1] - expected) < 3e-7, (model, state[-1], expected)
    save_trajectory(RESULTS/f'{model}_reference.csv',rows)
    # 等权线性目标另与较便宜的仅隔离阈值策略比较。
    def exit_event(t,y):
        return y[0]-SC
    exit_event.terminal = True
    exit_event.direction = -1
    single = solve_ivp(lambda t,y: rates(y,0.,1-SC/y[0],omega),[t1,120.],pre.y[:,-1],
                       events=exit_event,max_step=.25,**opts)
    off = single.y[:,-1]
    def crest(t,y):
        return y[0]-SC
    post = solve_ivp(lambda t,y: rates(y,0.,0.,omega),[single.t[-1],120.],off,
                     max_step=.15,events=crest,**opts)
    assert single.t_events[0].size and post.success
    qpeak = max(single.y[1].max(), post.y[1].max())
    if post.t_events[0].size:
        qpeak = max(qpeak, post.sol(post.t_events[0])[1].max())
    assert qpeak<ETA+1e-8 and post.y[0,-1]+(post.y[2,-1] if omega else 0) <= SC
    return dict(t1=t1,t2=t2,J1=state[-2],J2=state[-1],peak=max(r[2] for r in rows),
                q_only=dict(t1=t1,t2=single.t[-1],J1=off[-2],J2=off[-1],peak=qpeak))


if __name__ == '__main__':
    RESULTS.mkdir(exist_ok=True)
    (RESULTS/'parameters.json').write_text(json.dumps(vars(P),indent=2))
    data = {m:make_reference(m) for m in ('main','return14')}
    (RESULTS/'references.json').write_text(json.dumps(data,indent=2))
    print(data)
