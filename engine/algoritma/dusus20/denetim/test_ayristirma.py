"""ayristirma_kontrol.dusus_isareti testleri (yahoo.csv gerekmez). python3 -I test_ayristirma.py"""
import ast, os, sys
import numpy as np, pandas as pd
yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ayristirma_kontrol.py")
kaynak = open(yol, encoding="utf-8").read()
fn = next(n for n in ast.parse(kaynak).body if isinstance(n, ast.FunctionDef) and n.name == "dusus_isareti")
G = {"np": np, "pd": pd}; exec(compile(ast.Module([fn], []), yol, "exec"), G)
f = G["dusus_isareti"]
fiyat = pd.Series(100 + np.cumsum(np.random.default_rng(7).normal(0, 1, 300)), index=pd.bdate_range("2006-01-03", periods=300))
a = f(fiyat)
assert a.iloc[:20].isna().all() and a.iloc[20:].notna().all()                       # (a) ilk 20 NaN
# (b) son fiyatlar değişince geçmiş sabit
for kes in (1, 20, 100):
    b = fiyat.copy(); b.iloc[-kes:] = b.iloc[-kes:] * 3 + 50
    assert a.iloc[:-kes].equals(f(b).iloc[:-kes]), kes
# eski hata: ilk satırlar sondakilerle karşılaştırılmasın (son 20 seans çok yüksek → eski kod hepsine 1 verirdi)
c = fiyat.copy(); c.iloc[-20:] = 1e6
assert f(c).iloc[:20].isna().all()
# elle değer
assert a.iloc[25] == float(fiyat.iloc[25] < fiyat.iloc[5])
print("4 test geçti")
