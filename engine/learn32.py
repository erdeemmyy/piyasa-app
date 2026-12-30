"""#32 shadow only. python engine/learn32.py (stdlib).
For each horizon, predict BEFORE updating on outcomes available that day.
Input at AL: trailing 20-session excess return vs SPY, volume/prior
20-session mean, distance from SMA200 as fraction. Freeze until exit.
Only weights persist per horizon. Caller must atomically replace weights,
increment daily aggregates and remove settled rows together exactly once.
No outcome, ticker, price or feature history in model state.
"""
from math import exp, isfinite, log
from unittest import TestCase, main

def features(excess, volume_ratio, trend):
    if not all(isfinite(v) for v in (excess,volume_ratio,trend)) or volume_ratio <= 0:
        raise ValueError("invalid signal")
    return (1., *(max(-1.,min(1.,v)) for v in (5*excess,log(volume_ratio),5*trend)))

def initial():
    return ((0.,)*4,)*3

def predict(w,x):
    logits=[sum(a*b for a,b in zip(row,x,strict=True)) for row in w]
    z=[exp(a-max(logits)) for a in logits]
    return tuple(a/sum(z) for a in z)

def outcome(net, risk):
    # net P&L incl all costs and planned initial stop risk in same currency
    if net is None or risk is None or not isfinite(net) or not isfinite(risk) or risk<=0:
        return None
    return 0 if net<0 else 2 if net>=2*risk else 1

def update(w,settled):
    # One batch per horizon and session. No live trading hook.
    grad=[[0.]*4 for _ in w]
    n=0
    for x,net,risk in settled:
        y=outcome(net,risk)
        if y is None or x is None:
            continue
        n+=1
        for i,p in enumerate(predict(w,x)):
            for j,a in enumerate(x):
                grad[i][j]+=((i==y)-p)*a
    if not n:
        return w
    return tuple(tuple(a+.05*g/n for a,g in zip(row,d)) for row,d in zip(w,grad))

class Checks(TestCase):
    def test_labels(self):
        self.assertEqual([outcome(t,5) for t in [-1,0,9,10,None]],[0,1,1,2,None])
    def test_missing(self):
        self.assertEqual(update(initial(),[(None,1,1),((1,1,1,1),None,5),((1,1,1,1),2,0)]),initial())
    def test_learning(self):
        a,b=features(.2,3,.2),features(-.2,.3,-.2)
        w=initial()
        for _ in range(40):
            w=update(w,[(a,10,5),(b,-5,5)])
        self.assertGreater(predict(w,a)[2],.5)
        self.assertGreater(predict(w,b)[0],.5)
        self.assertAlmostEqual(sum(predict(w,b)),1.)
        self.assertEqual(predict(initial(),a),(1/3,)*3)
    def test_middle(self):
        x=features(0,1,0)
        self.assertGreater(predict(update(initial(),[(x,2,5)]),x)[1],1/3)

if __name__=="__main__":
    main()
