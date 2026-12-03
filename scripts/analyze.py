"""大乐透历史开奖数据：随机性检验 + 冷热统计 + 彩民选号偏好（分奖）估计。

用法:
    python scripts/analyze.py [data/dlt_draws.csv] [results/dlt_results.json]
"""
import csv, json, os, sys, math, itertools
import numpy as np
from scipy import stats
import statsmodels.api as sm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'data', 'dlt_draws.csv')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'results', 'dlt_results.json')
rng = np.random.default_rng(20261204)  # 固定随机种子，保证蒙特卡洛与回测可复现

# ---------- 载入 ----------
def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None

draws = []
with open(DATA, newline='') as fh:
    for r in csv.DictReader(fh):
        uns = [int(x) for x in r['出球顺序'].split()] if r['出球顺序'] else None
        draws.append(dict(no=r['期号'], date=r['开奖日期'],
                          F=sorted(int(r[f'前{i}']) for i in range(1, 6)),
                          B=sorted(int(r[f'后{i}']) for i in range(1, 3)),
                          Fu=uns[:5] if uns else None, Bu=uns[5:7] if uns else None,
                          sales=num(r['销售额']), p1=num(r['一等奖注数']), p2=num(r['二等奖注数'])))
draws.sort(key=lambda d: (d['date'], d['no']))
N = len(draws)
F = np.zeros((N, 36), int); B = np.zeros((N, 13), int)
for t, d in enumerate(draws):
    F[t, d['F']] = 1; B[t, d['B']] = 1
F = F[:, 1:]; B = B[:, 1:]  # 列 0 -> 号码 1
res = dict(N=N, first=draws[0]['date'], last=draws[-1]['date'],
           last_no=draws[-1]['no'], last_draw=draws[-1])

# ---------- 1. 卡方检验（频率均匀性） ----------
def chi_uniform(counts, k_per_draw, n_balls, n_draws, sims=20000):
    exp = n_draws * k_per_draw / n_balls
    stat = float(((counts - exp) ** 2 / exp).sum())
    p_asym = float(stats.chi2.sf(stat, n_balls - 1))
    # 蒙特卡洛：不放回抽取，严格对应开奖机制
    sim = np.empty(sims)
    for s in range(sims):
        c = np.zeros(n_balls)
        idx = np.argsort(rng.random((n_draws, n_balls)), axis=1)[:, :k_per_draw]
        np.add.at(c, idx.ravel(), 1)
        sim[s] = ((c - exp) ** 2 / exp).sum()
    p_mc = float((sim >= stat).mean())
    return dict(stat=stat, df=n_balls - 1, p=p_asym, p_mc=p_mc, expected=exp)

fc, bc = F.sum(0), B.sum(0)
res['chi_front'] = chi_uniform(fc, 5, 35, N, sims=4000)
res['chi_back'] = chi_uniform(bc, 2, 12, N, sims=4000)
res['freq_front'] = fc.tolist(); res['freq_back'] = bc.tolist()

# 分时段（4 段）
seg = []
for part in np.array_split(np.arange(N), 4):
    a, b = int(part[0]), int(part[-1])
    seg.append(dict(range=f"{draws[a]['date']} ~ {draws[b]['date']}", n=len(part),
                    p_front=float(stats.chisquare(F[part].sum(0)).pvalue),
                    p_back=float(stats.chisquare(B[part].sum(0)).pvalue)))
res['chi_segments'] = seg

# 按年代：2007-2012 vs 2013 至今
i13 = next(i for i, d in enumerate(draws) if d['date'] >= '2013')
res['i2013'] = i13
res['chi_front_2013'] = chi_uniform(F[i13:].sum(0), 5, 35, N - i13, sims=4000)
res['chi_back_2013'] = chi_uniform(B[i13:].sum(0), 2, 12, N - i13, sims=4000)
res['chi_front_pre2013'] = chi_uniform(F[:i13].sum(0), 5, 35, i13, sims=2000)
res['freq_front_pre2013'] = F[:i13].sum(0).tolist(); res['freq_front_2013'] = F[i13:].sum(0).tolist()
res['n_pre2013'] = i13; res['n_2013'] = N - i13

# 第一个摇出的球（出球顺序）
first_ball = [d['Fu'][0] for d in draws if d['Fu']]
fb = np.bincount(first_ball, minlength=36)[1:]
res['chi_first_ball'] = dict(n=len(first_ball), stat=float(stats.chisquare(fb).statistic),
                             p=float(stats.chisquare(fb).pvalue))

# 前区和值分布 vs 理论分布（模拟）
sums = F @ np.arange(1, 36)
sim_sums = np.sort(rng.random((200000, 35)).argsort(1)[:, :5] + 1, 1).sum(1)
edges = np.arange(15, 166, 10)
o, _ = np.histogram(sums, edges); e, _ = np.histogram(sim_sums, edges)
e = e / e.sum() * o.sum(); m = e >= 5
res['chi_sum'] = dict(stat=float(((o[m] - e[m]) ** 2 / e[m]).sum()), df=int(m.sum() - 1),
                      p=float(stats.chi2.sf(((o[m] - e[m]) ** 2 / e[m]).sum(), m.sum() - 1)),
                      mean_obs=float(sums.mean()), mean_theory=90.0)

# 相邻两期重号个数分布 vs 超几何分布
rep = (F[1:] & F[:-1]).sum(1)
ok = np.bincount(rep, minlength=6)[:6]
pk = np.array([stats.hypergeom.pmf(k, 35, 5, 5) for k in range(6)])
ek = pk * len(rep)
ok2 = np.array([ok[0], ok[1], ok[2], ok[3:].sum()]); ek2 = np.array([ek[0], ek[1], ek[2], ek[3:].sum()])
res['repeat'] = dict(obs=ok.tolist(), exp=ek.round(1).tolist(), mean_obs=float(rep.mean()),
                     mean_exp=25 / 35, p=float(stats.chisquare(ok2, ek2).pvalue))

# ---------- 2. 游程检验 ----------
def runs_test(x):
    x = np.asarray(x, bool); n1 = x.sum(); n2 = len(x) - n1
    r = 1 + int((x[1:] != x[:-1]).sum())
    mu = 2 * n1 * n2 / (n1 + n2) + 1
    var = 2 * n1 * n2 * (2 * n1 * n2 - n1 - n2) / ((n1 + n2) ** 2 * (n1 + n2 - 1))
    z = (r - mu) / math.sqrt(var)
    return dict(runs=r, expected=mu, z=z, p=float(2 * stats.norm.sf(abs(z))))

per_num = []
for i in range(35):
    per_num.append(dict(zone='前', n=i + 1, **runs_test(F[:, i])))
for j in range(12):
    per_num.append(dict(zone='后', n=j + 1, **runs_test(B[:, j])))
ps = np.array([x['p'] for x in per_num])
res['runs_per_number'] = per_num
res['runs_summary'] = dict(k=len(ps), sig05=int((ps < .05).sum()), expected_sig05=len(ps) * .05,
                           min_p=float(ps.min()), bonferroni_min=float(min(1, ps.min() * len(ps))),
                           ks_uniform_p=float(stats.kstest(ps, 'uniform').pvalue))
odd = np.array([sum(x % 2 for x in d['F']) for d in draws])
big = np.array([sum(x > 17 for x in d['F']) for d in draws])
res['runs_series'] = {
    '前区和值 高/低（以中位数分）': runs_test(sums > np.median(sums)),
    '前区奇数个数 ≥3 / ≤2': runs_test(odd >= 3),
    '前区大号(18-35)个数 ≥3 / ≤2': runs_test(big >= 3),
    '后区和值 高/低': runs_test(B @ np.arange(1, 13) > np.median(B @ np.arange(1, 13))),
}
# 一阶自相关（和值）
res['autocorr_sum_lag1'] = float(np.corrcoef(sums[1:], sums[:-1])[0, 1])

# ---------- 3. 冷热统计 ----------
def window(n):
    return dict(front=F[-n:].sum(0).tolist(), back=B[-n:].sum(0).tolist())
def omission(M):
    out = []
    for c in range(M.shape[1]):
        idx = np.nonzero(M[:, c])[0]
        cur = int(len(M) - 1 - idx[-1]) if len(idx) else len(M)
        gaps = np.diff(np.concatenate([[-1], idx])) - 1
        out.append(dict(current=cur, max=int(max(gaps.max(), cur)), mean=float(gaps.mean())))
    return out
res['hot'] = {str(n): window(n) for n in (30, 50, 100)}
res['omission_front'] = omission(F); res['omission_back'] = omission(B)

# 回测：冷/热/遗漏/重号 选号策略对下一期的命中数
def backtest(M, k, lookback, start=200):
    nb = M.shape[1]; exp = k * k / nb  # 选 k 个、开 k 个
    strat = {'热号（近期出现最多）': [], '冷号（近期出现最少）': [], '遗漏最久': [], '上期号码': [], '随机': []}
    for t in range(start, len(M)):
        w = M[t - lookback:t].sum(0)
        tie = rng.random(nb) * 1e-3
        last_seen = np.array([t - 1 - np.nonzero(M[:t, c])[0][-1] if M[:t, c].any() else t for c in range(nb)])
        picks = {
            '热号（近期出现最多）': np.argsort(-(w + tie))[:k],
            '冷号（近期出现最少）': np.argsort(w + tie)[:k],
            '遗漏最久': np.argsort(-(last_seen + tie))[:k],
            '上期号码': np.nonzero(M[t - 1])[0],
            '随机': rng.choice(nb, k, replace=False),
        }
        for s, p in picks.items():
            strat[s].append(int(M[t, p].sum()))
    out = {}
    for s, h in strat.items():
        h = np.array(h)
        tt = stats.ttest_1samp(h, exp)
        out[s] = dict(mean=float(h.mean()), expected=exp, n=len(h), p=float(tt.pvalue),
                      ci=[float(h.mean() - 1.96 * h.std(ddof=1) / math.sqrt(len(h))),
                          float(h.mean() + 1.96 * h.std(ddof=1) / math.sqrt(len(h)))])
    return out
res['backtest_front'] = {str(lb): backtest(F, 5, lb) for lb in (30, 100)}
res['backtest_front_pre2013'] = backtest(F[:i13], 5, 100, start=100)
res['backtest_front_2013'] = backtest(F[i13 - 100:], 5, 100, start=100)
res['backtest_back'] = {str(lb): backtest(B, 2, lb) for lb in (30, 100)}

# ---------- 4. 彩民选号偏好：用二等奖注数 / 销量 估计号码"热门度" ----------
# 二等奖 = 前区5个全中 + 后区1个。若彩民均匀选号，期望注数 ∝ 销售注数。
# 偏离 = 这一组号码被彩民"扎堆"选择的程度（Simon 1998; Farrell et al. 2000 的思路）。
use = [t for t, d in enumerate(draws) if d['sales'] and d['sales'] > 0 and d['p2'] is not None]
y = np.array([draws[t]['p2'] for t in use]); y1 = np.array([draws[t]['p1'] or 0 for t in use])
off = np.log(np.array([draws[t]['sales'] for t in use]))
years = sorted({draws[t]['date'][:4] for t in use})
Xy = np.array([[draws[t]['date'][:4] == yr for yr in years[1:]] for t in use], float)
Xf = F[use][:, 1:].astype(float)   # 前区以 1 号为基准
Xb = B[use][:, 1:].astype(float)   # 后区以 1 号为基准
X = sm.add_constant(np.hstack([Xy, Xf, Xb]))
glm = sm.GLM(y, X, family=sm.families.NegativeBinomial(alpha=0.2), offset=off).fit()
ny = len(years) - 1
bf = np.concatenate([[0], glm.params[1 + ny:1 + ny + 34]]); bb = np.concatenate([[0], glm.params[1 + ny + 34:]])
bf -= bf.mean(); bb -= bb.mean()
sef = np.concatenate([[np.nan], glm.bse[1 + ny:1 + ny + 34]])
res['popularity'] = dict(n_draws=len(use), front=bf.tolist(), back=bb.tolist(),
                         front_se=[None if np.isnan(s) else float(s) for s in sef],
                         years=years, total_p2=int(y.sum()))

# 组合特征回归：哪些模式让二等奖注数暴增
def feats(d):
    f = d['F']
    cons = sum(1 for a, b in zip(f, f[1:]) if b - a == 1)
    diffs = {b - a for a, b in zip(f, f[1:])}
    return [sum(x <= 12 for x in f), sum(x >= 32 for x in f), cons,
            sum(x in (6, 7, 8, 9, 16, 18, 28) for x in f)]
fn = ['前区≤12（月份数字）个数', '前区32-35（非日期数字）个数', '相邻连号对数', '6/7/8/9/16/18/28 吉利数个数']
Xc = sm.add_constant(np.hstack([Xy, np.array([feats(draws[t]) for t in use], float)]))
glm2 = sm.GLM(y, Xc, family=sm.families.NegativeBinomial(alpha=0.2), offset=off).fit()
res['pattern_effects'] = [dict(feature=fn[i], coef=float(glm2.params[1 + ny + i]),
                               mult=float(math.exp(glm2.params[1 + ny + i])),
                               p=float(glm2.pvalues[1 + ny + i])) for i in range(len(fn))]

def predicted_mult(f, b):
    return float(math.exp(sum(bf[x - 1] for x in f) + sum(bb[x - 1] for x in b)))

# 历史上二等奖注数相对期望最离谱的几期（拟合后残差）
mu = glm.predict(X, offset=off)
ratio = y / mu
top = np.argsort(-ratio)[:8]
res['crowded_draws'] = [dict(no=draws[use[i]]['no'], date=draws[use[i]]['date'],
                             F=draws[use[i]]['F'], B=draws[use[i]]['B'], p1=int(y1[i]), p2=int(y[i]),
                             sales=draws[use[i]]['sales'], mult=float(predicted_mult(draws[use[i]]['F'], draws[use[i]]['B'])))
                        for i in top]
# 简单比值：每亿元销量的二等奖注数，按组合"全在 1-31"与否
in31 = np.array([max(draws[t]['F']) <= 31 for t in use])
rate = y / np.exp(off) * 1e8
res['rate_split'] = dict(all_le31=float(np.median(rate[in31])), has_32plus=float(np.median(rate[~in31])),
                         n_le31=int(in31.sum()), n_32plus=int((~in31).sum()))

# ---------- 5. 依据论文结论给出号码：中奖概率不变，只追求"中了少分奖" ----------
recent = [set(d['F']) for d in draws[-20:]]
def ok(f):
    f = sorted(f)
    if any(len(set(f) & r) >= 3 for r in recent): return False     # 避免照抄近期开奖号（Simon 1998）
    if sum(1 for a, b in zip(f, f[1:]) if b - a == 1) >= 2: return False
    if len({b - a for a, b in zip(f, f[1:])}) == 1: return False
    return True
front_rank = np.argsort(bf) + 1  # 最冷门 -> 最热门
pool = [int(x) for x in front_rank[:18]]
cands = []
for c in itertools.combinations(sorted(pool), 5):
    if ok(c): cands.append((sum(bf[x - 1] for x in c), c))
cands.sort()
back_pairs = sorted(((bb[a - 1] + bb[b - 1], (a, b)) for a, b in itertools.combinations(range(1, 13), 2)))
picks, used = [], set()
for s, c in cands:
    if len(set(c) & used) > 2: continue
    bp = back_pairs[len(picks) % 3][1]
    picks.append(dict(F=list(c), B=list(bp), mult=predicted_mult(c, bp)))
    used |= set(c)
    if len(picks) == 5: break
res['picks'] = picks
refs = {f"最新一期 {draws[-1]['no']} 开奖号（{int(draws[-1]['p1'] or 0)} 注一等奖）": (draws[-1]['F'], draws[-1]['B']),
        '01 02 03 04 05 + 01 02': ([1, 2, 3, 4, 5], [1, 2]),
        '生日式 03 08 12 19 26 + 06 08': ([3, 8, 12, 19, 26], [6, 8])}
res['ref_mult'] = {k: predicted_mult(*v) for k, v in refs.items()}
res['avg_mult_random'] = float(np.mean([predicted_mult(sorted(rng.choice(35, 5, replace=False) + 1),
                                                       sorted(rng.choice(12, 2, replace=False) + 1)) for _ in range(20000)]))
json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1, default=float)
print('done', N)
