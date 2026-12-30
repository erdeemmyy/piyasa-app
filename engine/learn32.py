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
    return ((0.,)*4,)*2

def predict(w,x):
    logits=[sum(a*b for a,b in zip(row,x,strict=True)) for row in w]
    # Independent P(net loss), P(original H1 reached), not complements.
    return tuple(1/(1+exp(-max(-500,min(500,a)))) for a in logits)

def outcome(net, hit_h1):
    # True if verified touch of original target before or at exit.
    # False only with complete non-hit evidence, None if ambiguous.
    if type(hit_h1) not in (bool,type(None)):
        raise ValueError("use True, False or None")
    loss=None if net is None or not isfinite(net) else net<0
    return loss,hit_h1

def update(w,settled):
    grad=[[0.]*4 for _ in w]
    n=[0,0]
    for x,net,hit in settled:
        if x is None:
            continue
        for i,(p,y) in enumerate(zip(predict(w,x),outcome(net,hit))):
            if y is None:
                continue
            n[i]+=1
            for j,a in enumerate(x):
                grad[i][j]+=(y-p)*a
    return tuple(tuple(a+.05*g/max(1,count) for a,g in zip(row,d))
                 for row,d,count in zip(w,grad,n))

class Checks(TestCase):
    x=features(.2,3,.2)
    def test_loss_after_hit(self):
        w=update(initial(),[(self.x,-1,True)])
        self.assertTrue(all(p>.5 for p in predict(w,self.x)))
    def test_profit_without_hit(self):
        w=update(initial(),[(self.x,1,False)])
        self.assertTrue(all(p<.5 for p in predict(w,self.x)))
    def test_missing(self):
        self.assertEqual(update(initial(),[(None,1,True),(self.x,None,None)]),initial())
        self.assertEqual(update(initial(),[(self.x,-1,None)])[1],initial()[1])
        self.assertEqual(update(initial(),[(self.x,None,True)])[0],initial()[0])
    def test_no_return_threshold(self):
        self.assertEqual(outcome(.01,True),(False,True))
        self.assertEqual(outcome(100,False),(False,False))
        with self.assertRaises(ValueError):
            outcome(1,2)
    def test_learning(self):
        a,b=self.x,features(-.2,.3,-.2)
        w=initial()
        for _ in range(40):
            w=update(w,[(a,10,True),(b,-5,False)])
        self.assertGreater(predict(w,a)[1],.5)
        self.assertGreater(predict(w,b)[0],.5)
        self.assertEqual(predict(initial(),a),(.5,.5))

if __name__=="__main__":
    main()
