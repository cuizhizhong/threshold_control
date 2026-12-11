"""阈值问题的启动、独立初猜与完整五仓室回放。时间单位为天。"""
import json
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent
OUT = HERE / "results"
sys.dont_write_bytecode = True
sys.path.insert(0, str(AUDIT))
from params import BASE, XIAN


def parameters(case, model):
    p = BASE if case == "base" else XIAN.with_(eta=.001*XIAN.N)
    return dict(**asdict(p), sc=p.sc_N, theta=p.eta_N,
                omega=(1/14 if model == "return14" else 0))


def controls(p, s, lam):
    a = p['sc']/s
    x = a+(1-a)*lam
    return p['c0']*x, 1-(1-p['q0'])*a/x


def rhs(p,y,c,q):
    s,logi,sq,iq = y[:4]
    i = np.exp(logi)
    exposure = c*s*i
    inf = p['beta']*exposure
    iso = (1-p['beta'])*q*exposure
    uc,uq = 1-c/p['c0'], (q-p['q0'])/(1-p['q0'])
    return [-inf-iso+p['omega']*sq, p['beta']*c*(1-q)*s-p['gamma'],
            iso-p['omega']*sq, q*inf-p['delta_q']*iq, p['gamma']*i+p['delta_q']*iq,
            uc+uq, uc**2+p['wq']*uq**2]


def integrate(fun,span,y,**kw):
    sol = solve_ivp(fun,span,y,method='DOP853',rtol=2e-12,atol=2e-14,dense_output=True,**kw)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol


def start(p):
    y0 = [p['S0']/p['N'],np.log(p['I0']/p['N']),p['Sq0']/p['N'],
          p['Iq0']/p['N'],p['R0']/p['N'],0.,0.]
    def hit(t,y):
        return y[1]-np.log(p['theta'])
    hit.terminal,hit.direction=True,1
    sol=integrate(lambda t,y: rhs(p,y,p['c0'],p['q0']),[0,2000],y0,events=hit,max_step=.5)
    if not sol.t_events[0].size:
        raise ValueError("常规轨迹未触及阈值")
    return sol


def prepare(case,model):
    p = parameters(case,model)
    pre = start(p)
    y1 = pre.y[:,-1]
    def exit_event(t,y):
        return y[0]-p['sc']
    exit_event.terminal,exit_event.direction=True,-1
    seeds=[]
    for lam in [1.,.5,0.]:
        sol=integrate(lambda t,y: rhs(p,y,*controls(p,y[0],lam)),[0,10000],y1,
                      events=exit_event,max_step=2.)
        assert sol.t_events[0].size
        mesh=np.linspace(0,1,101)
        seeds.append(dict(lam=lam,duration=sol.t[-1],s=sol.sol(mesh*sol.t[-1])[0].tolist(),
                          sq=sol.sol(mesh*sol.t[-1])[2].tolist()))
    OUT.mkdir(exist_ok=True)
    data=dict(p=p,t1=pre.t[-1],y1=y1.tolist(),seeds=seeds)
    (OUT/f'{case}_{model}_input.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    return data
