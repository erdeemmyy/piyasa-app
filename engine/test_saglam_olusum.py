import unittest
import pandas as pd
import abd_liste as rules


class TestSetup(unittest.TestCase):
    def setUp(self):
        self.d=pd.DataFrame(dict(High=[100]*20+[102], Low=[94]*15+[98]*5+[99],
                                 Close=[97]*15+[99]*5+[101], Volume=[500000]*21, ATR=[2]*21),
                            index=pd.bdate_range('2025-01-02',periods=21))

    def test_volume_and_targets(self):
        a=rules.saglam_olusum(self.d)[0]
        self.d.loc[self.d.index[-1],'Volume']=100
        self.assertEqual(a,rules.saglam_olusum(self.d)[0])
        self.assertTrue(a['stop']<a['entry']<a['t1']<a['t2'])
        self.assertTrue(rules.kirilim_mi(a))

    def test_rejections(self):
        for field,row,value in [('Close',-1,100),('Low',-3,93),('High',-3,150),
                                ('Volume',0,float('nan')),('ATR',-1,0),('Low',0,-1)]:
            d=self.d.copy()
            d.loc[d.index[row],field]=value
            self.assertEqual([],rules.saglam_olusum(d))
        self.assertEqual([],rules.saglam_olusum(self.d.assign(Volume=100)))
        self.assertEqual([],rules.saglam_olusum(self.d.iloc[1:]))
        d=self.d.copy()
        d.loc[d.index[:15],'Low']=96
        d.loc[d.index[:15],'High']=97
        self.assertEqual([],rules.saglam_olusum(d))

    def test_both_lists(self):
        a=dict(rules.saglam_olusum(self.d)[0],src='tarama',t='A',hacim_kat=.1)
        b=dict(a,t='B',hacim_kat=8,olusum_puan=1)
        self.assertEqual(sorted([b,a],key=rules.sira)[0],a)
        self.assertEqual('A',rules.odak_isaretle({'aylik':{'long':[b,a]}},{'spy200':True}))
        self.assertTrue(b['izleme'])
        self.assertFalse(a['izleme'])


if __name__=='__main__':
    unittest.main()
