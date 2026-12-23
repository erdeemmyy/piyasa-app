"""Rehber puanı · 1. adım: SEC kayıtlarını eksik borç etiketleriyle yeniden indirir, sektör kodunu ekler.
Kullanım: python indir.py VERI_KLASORU   → rehber_sec.pkl ({t: dict(g=kayıtlar, sic=kod)})"""
import os, sys, ast, json, time, subprocess, concurrent.futures as cf, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [ENG, os.path.join(ENG, 'sinama_uzun', 'plan')]
import importlib.util
import sec_fund as SF
_s = importlib.util.spec_from_file_location('plan_indir', os.path.join(ENG, 'sinama_uzun', 'plan', 'indir.py')); PI = importlib.util.module_from_spec(_s); _s.loader.exec_module(PI)
EK = {'LongTermDebtAndCapitalLeaseObligations', 'LongTermDebtAndCapitalLeaseObligationsCurrent', 'LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities',
      'DebtLongtermAndShorttermCombinedAmount', 'DebtInstrumentCarryingAmount', 'DebtSecuritiesAvailableForSaleExcludingAccruedInterestCurrent'}


def listeler():
    """origin/main'deki Haftalık öneriler ve Ana liste."""
    oku = lambda p: subprocess.check_output(['git', 'show', f'origin/main:engine/{p}'], text=True, cwd=ENG)
    h = next(ast.literal_eval(next(k.value for k in n.value.keywords if k.arg == 'liste')) for n in ast.parse(oku('uzun_otuz.py')).body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'SECIM')
    return [x if isinstance(x, str) else x[0] for x in h], list(json.loads(oku('longterm.json'))['members'])


def cek(t):
    c = SF.CIK.get(t)
    if not c: return t, None
    time.sleep(0.25); j = SF._get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json'); s = SF._get(f'https://data.sec.gov/submissions/CIK{c:010d}.json')
    if not j or 'facts' not in j: return t, None
    f = j['facts']; g = f.get('us-gaap') or f.get('ifrs-full') or {}; istenen = PI.ETIKET | EK
    return t, dict(sic=int((s or {}).get('sic') or 0), g={k: {'units': {u: [{x: r[x] for x in ('start', 'end', 'val', 'filed', 'form') if x in r} for r in L] for u, L in v['units'].items()}} for k, v in g.items() if k in istenen})


if __name__ == '__main__':
    V = os.path.abspath(sys.argv[1]); h, a = listeler(); T = sorted(set(pd.read_pickle(f'{V}/sec.pkl')) | set(h) | set(a)); C = {}
    with cf.ThreadPoolExecutor(4) as ex:
        for i, (t, v) in enumerate(ex.map(cek, T)):
            if v: C[t] = v
            if i % 200 == 0: print(i, len(C), flush=True)
    pd.to_pickle(C, f'{V}/rehber_sec.pkl'); print('bitti', len(C), '/', len(T), '| haftalık', len(h), '| ana', len(a), '| kayıtsız', [t for t in T if t not in C], '| sektör kodsuz', [t for t in C if not C[t]['sic']])
