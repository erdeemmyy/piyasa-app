"""Uzun vade test planı (22 Ara 2026) · 1. adım: fiyat ve SEC verisini bir kez indirip dondurur.
Kullanım: python engine/sinama_uzun/plan/indir.py VERI_KLASORU
Evren: uygulamanın bugünkü ABD listesi (WL+SCAN, ETF hariç) + S&P 500'ün o günkü üyeleri (sinama_abd/girdi/sp500_uyelik.csv.gz, 2009 sonrası).
Çıktı: fiyat.pkl ({t: ham OHLCV + Adj Close + bölünme}), sec.pkl ({t: süzülmüş companyfacts})."""
import os, sys, time, pickle, concurrent.futures as cf, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, ENG)
import sec_fund as SF
from wl_list import WL, SCAN
VERI = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, 'veri')
SON = '2026-12-19'
ETF = {'DRAM', 'NASA', 'ARKK', 'ARKG', 'GLD'}
ETIKET = set("""RevenueFromContractWithCustomerExcludingAssessedTax Revenues SalesRevenueNet RevenueFromContractWithCustomerIncludingAssessedTax Revenue
GrossProfit OperatingIncomeLoss ProfitLossFromOperatingActivities NetIncomeLoss ProfitLoss ProfitLossAttributableToOwnersOfParent
NetCashProvidedByUsedInOperatingActivities NetCashProvidedByUsedInOperatingActivitiesContinuingOperations CashFlowsFromUsedInOperatingActivities
DepreciationDepletionAndAmortization DepreciationAndAmortization DepreciationAmortizationAndAccretionNet Depreciation
CashAndCashEquivalentsAtCarryingValue CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents CashAndCashEquivalents
ShortTermInvestments MarketableSecuritiesCurrent AvailableForSaleSecuritiesDebtSecuritiesCurrent
LongTermDebtNoncurrent LongTermDebt LongTermDebtCurrent DebtCurrent
StockholdersEquity StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest Equity
WeightedAverageNumberOfDilutedSharesOutstanding InterestExpense InterestExpenseDebt InterestExpenseNonoperating InterestPaidNet""".split()) | set(SF.CAP + SF.CAP_OG + SF.CAP_DIGER + SF.CAP_EK)


def evren():
    U = pd.read_csv(os.path.join(ENG, 'sinama_abd', 'girdi', 'sp500_uyelik.csv.gz'))
    U['end_date'] = pd.to_datetime(U.end_date)
    sp = U[U.end_date.isna() | (U.end_date >= '2009-12-31')].ticker.str.replace('.', '-', regex=False)
    biz = [t for t in dict.fromkeys(WL + SCAN) if t not in ETF]
    return biz, sorted(set(sp) - set(biz))


def fiyat(T):
    import yfinance as yf
    D = {}
    def grup(L):
        for k in range(3):
            try:
                return yf.download(L, start='2007-01-01', end=SON, interval='1d', auto_adjust=False, actions=True, group_by='ticker', progress=False, threads=True)
            except Exception as ex:
                print('indirme hatası', type(ex).__name__, flush=True); time.sleep(5 + 5 * k)
        return None
    for tur in range(2):       # ikinci tur: ilk turda gelmeyenler
        kalan = [t for t in T if t not in D]
        for i in range(0, len(kalan), 50):
            x = grup(kalan[i:i + 50])
            if x is None: continue
            for t in kalan[i:i + 50]:
                try:
                    d = x[t][['Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume', 'Stock Splits']].dropna(subset=['Close'])
                    if len(d) > 60: D[t] = d
                except KeyError: pass
        print('fiyat turu', tur + 1, len(D), '/', len(T), flush=True)
    return D


def sec(T):
    def job(t):
        c = SF.CIK.get(t)
        if not c: return t, None
        time.sleep(0.2); j = SF._get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json')
        if not j: return t, None
        f = j['facts']; g = f.get('us-gaap') or f.get('ifrs-full') or {}
        return t, {k: {'units': {u: [{x: r[x] for x in ('start', 'end', 'val', 'filed', 'form') if x in r} for r in L] for u, L in v['units'].items()}} for k, v in g.items() if k in ETIKET}
    C = {}
    with cf.ThreadPoolExecutor(4) as ex:
        for i, (t, v) in enumerate(ex.map(job, T)):
            if v: C[t] = v
            if i % 200 == 0: print('sec', i, len(C), flush=True)
    return C


if __name__ == '__main__':
    os.makedirs(VERI, exist_ok=True); biz, ek = evren(); T = biz + ek
    print('evren', len(biz), '+ S&P ek', len(ek), flush=True)
    P = fiyat(T + ['SPY', 'QQQ']); pickle.dump(P, open(os.path.join(VERI, 'fiyat.pkl'), 'wb'))
    C = sec([t for t in T if t in P]); pickle.dump(C, open(os.path.join(VERI, 'sec.pkl'), 'wb'))
    print('bitti: fiyat', len(P), 'SEC', len(C), '| listede fiyatsız', len([t for t in biz if t not in P]), '| listede SEC yok', len([t for t in biz if t in P and t not in C]))
