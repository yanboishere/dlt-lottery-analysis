"""把 results/dlt_results.json 渲染成单文件 HTML 报告（内联 SVG，悬停显示数值）。

用法:
    python scripts/build_report.py [results/dlt_results.json] [report/index.html]
"""
import json, math, os, sys, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'results', 'dlt_results.json')))
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'report', 'index.html')
esc = html.escape

def fmt_p(p):
    if p is None or (isinstance(p, float) and math.isnan(p)): return '—'
    if p < 1e-4: return f'{p:.1e}'
    return f'{p:.3f}'

def verdict(p):
    return '<span class="tag bad">显著偏离</span>' if p < 0.05 else '<span class="tag ok">符合随机</span>'

def balls(F, B):
    return ''.join(f'<span class="ball f">{x:02d}</span>' for x in F) + \
           ''.join(f'<span class="ball b">{x:02d}</span>' for x in B)

# ---------- SVG：带 0 基线的竖条（z 分数），±1.96 参考带 ----------
def zbar_svg(counts, n_draws, k, n_balls, title, w=760, h=220):
    p = k / n_balls; e = n_draws * p; sd = math.sqrt(n_draws * p * (1 - p))
    z = [(c - e) / sd for c in counts]
    lim = max(4.0, math.ceil(max(abs(v) for v in z)))
    pl, pr, pt, pb = 36, 8, 10, 26
    iw, ih = w - pl - pr, h - pt - pb
    y = lambda v: pt + ih / 2 - v / lim * ih / 2
    bw = iw / n_balls
    s = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">']
    s.append(f'<rect x="{pl}" y="{y(1.96):.1f}" width="{iw}" height="{y(-1.96)-y(1.96):.1f}" class="band"/>')
    for v in range(-int(lim), int(lim) + 1, 2):
        s.append(f'<line x1="{pl}" x2="{w-pr}" y1="{y(v):.1f}" y2="{y(v):.1f}" class="grid"/>'
                 f'<text x="{pl-6}" y="{y(v)+4:.1f}" class="ax" text-anchor="end">{v:+d}</text>')
    for i, v in enumerate(z):
        x = pl + i * bw + 1; bh = abs(y(v) - y(0)); top = min(y(v), y(0))
        cls = 'pos' if v > 0 else 'neg'
        s.append(f'<g class="hit"><rect x="{pl+i*bw:.1f}" y="{pt}" width="{bw:.1f}" height="{ih}" fill="transparent"/>'
                 f'<rect x="{x:.1f}" y="{top:.1f}" width="{bw-2:.1f}" height="{max(bh,0.5):.1f}" rx="2" class="{cls}"/>'
                 f'<title>号码 {i+1:02d}：出现 {counts[i]} 次，期望 {e:.1f}，z = {v:+.2f}</title></g>')
        s.append(f'<text x="{pl+i*bw+bw/2:.1f}" y="{h-8}" class="ax" text-anchor="middle">{i+1:02d}</text>')
    s.append(f'<line x1="{pl}" x2="{w-pr}" y1="{y(0):.1f}" y2="{y(0):.1f}" class="base"/>')
    s.append('</svg>')
    return ''.join(s)

# ---------- SVG：回测点 + 95% 置信区间，两个年代 ----------
def backtest_svg(a, b, exp, w=760, h=250):
    names = list(a.keys())
    lo = min(min(v['ci'][0] for v in a.values()), min(v['ci'][0] for v in b.values())) - 0.03
    hi = max(max(v['ci'][1] for v in a.values()), max(v['ci'][1] for v in b.values())) + 0.03
    pl, pr, pt, pb = 150, 20, 14, 30
    iw, ih = w - pl - pr, h - pt - pb
    x = lambda v: pl + (v - lo) / (hi - lo) * iw
    row = ih / len(names)
    s = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="冷热号回测">']
    t = math.floor(lo * 20) / 20
    while t <= hi:
        s.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{pt}" y2="{pt+ih}" class="grid"/>'
                 f'<text x="{x(t):.1f}" y="{h-10}" class="ax" text-anchor="middle">{t:.2f}</text>')
        t += 0.05
    s.append(f'<line x1="{x(exp):.1f}" x2="{x(exp):.1f}" y1="{pt}" y2="{pt+ih}" class="ref"/>'
             f'<text x="{x(exp)+4:.1f}" y="{pt+10}" class="ax">纯随机期望 {exp:.3f}</text>')
    for i, n in enumerate(names):
        cy = pt + row * i + row / 2
        s.append(f'<text x="{pl-10}" y="{cy+4:.1f}" class="lab" text-anchor="end">{esc(n)}</text>')
        for off, d, cls, era in ((-7, a[n], 's1', '2007–2012'), (7, b[n], 's2', '2013 至今')):
            yy = cy + off
            s.append(f'<g class="hit"><line x1="{x(d["ci"][0]):.1f}" x2="{x(d["ci"][1]):.1f}" y1="{yy:.1f}" y2="{yy:.1f}" class="ci {cls}"/>'
                     f'<circle cx="{x(d["mean"]):.1f}" cy="{yy:.1f}" r="5" class="dot {cls}"/>'
                     f'<rect x="{pl}" y="{yy-7:.1f}" width="{iw}" height="14" fill="transparent"/>'
                     f'<title>{esc(n)}｜{era}：平均每期命中 {d["mean"]:.3f} 个（95% CI {d["ci"][0]:.3f}–{d["ci"][1]:.3f}），p = {fmt_p(d["p"])}，n = {d["n"]} 期</title></g>')
    s.append('</svg>')
    return ''.join(s)

# ---------- SVG：彩民热门度（相对平均的分奖倍数），发散色 ----------
def pop_svg(beta, se, n_balls, w=760, h=230):
    m = [math.exp(b) - 1 for b in beta]
    lim = max(0.25, max(abs(v) for v in m) + 0.05)
    pl, pr, pt, pb = 44, 8, 10, 26
    iw, ih = w - pl - pr, h - pt - pb
    y = lambda v: pt + ih / 2 - v / lim * ih / 2
    bw = iw / n_balls
    s = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="号码热门度">']
    for v in (-0.2, -0.1, 0, 0.1, 0.2):
        if abs(v) <= lim:
            s.append(f'<line x1="{pl}" x2="{w-pr}" y1="{y(v):.1f}" y2="{y(v):.1f}" class="grid"/>'
                     f'<text x="{pl-6}" y="{y(v)+4:.1f}" class="ax" text-anchor="end">{v*100:+.0f}%</text>')
    for i, v in enumerate(m):
        top = min(y(v), y(0)); bh = abs(y(v) - y(0)); cls = 'hot' if v > 0 else 'cold'
        sei = se[i] if se and se[i] else None
        tip = f'号码 {i+1:02d}：被选择程度比平均 {"高" if v>0 else "低"} {abs(v)*100:.1f}%' + (f'（标准误约 ±{sei*100:.1f}%）' if sei else '（基准号，误差见其他号码）')
        s.append(f'<g class="hit"><rect x="{pl+i*bw:.1f}" y="{pt}" width="{bw:.1f}" height="{ih}" fill="transparent"/>'
                 f'<rect x="{pl+i*bw+1:.1f}" y="{top:.1f}" width="{bw-2:.1f}" height="{max(bh,0.5):.1f}" rx="2" class="{cls}"/>'
                 f'<title>{tip}</title></g>'
                 f'<text x="{pl+i*bw+bw/2:.1f}" y="{h-8}" class="ax" text-anchor="middle">{i+1:02d}</text>')
    s.append(f'<line x1="{pl}" x2="{w-pr}" y1="{y(0):.1f}" y2="{y(0):.1f}" class="base"/></svg>')
    return ''.join(s)

# ---------- 冷热表 ----------
def hot_table(zone, n_balls, k):
    hot = R['hot']; om = R['omission_front'] if zone == 'front' else R['omission_back']
    exp30 = 30 * k / n_balls; exp100 = 100 * k / n_balls
    rows = []
    for i in range(n_balls):
        c30, c100 = hot['30'][zone][i], hot['100'][zone][i]
        cur = om[i]['current']; mx = om[i]['max']; mean = om[i]['mean']
        shade = min(1, cur / max(1, mx))
        rows.append(f'<tr><td><span class="ball {"f" if zone=="front" else "b"}">{i+1:02d}</span></td>'
                    f'<td class="num">{c30} <small>({c30-exp30:+.1f})</small></td>'
                    f'<td class="num">{c100} <small>({c100-exp100:+.1f})</small></td>'
                    f'<td class="num" style="--s:{shade:.2f}"><span class="heat">{cur}</span></td>'
                    f'<td class="num">{mean:.1f}</td><td class="num">{mx}</td></tr>')
    return ('<table class="data"><thead><tr><th>号码</th><th>近30期次数 (比期望)</th><th>近100期次数 (比期望)</th>'
            '<th>当前遗漏</th><th>历史平均遗漏</th><th>历史最大遗漏</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table>')

pop = R['popularity']
front_rank = sorted(range(35), key=lambda i: pop['front'][i])
back_rank = sorted(range(12), key=lambda i: pop['back'][i])
pct = lambda b: f'{(math.exp(b)-1)*100:+.0f}%'
cold_list = '、'.join(f'{i+1:02d}（{pct(pop["front"][i])}）' for i in front_rank[:8])
hot_list = '、'.join(f'{i+1:02d}（{pct(pop["front"][i])}）' for i in front_rank[::-1][:8])
bcold = '、'.join(f'{i+1:02d}（{pct(pop["back"][i])}）' for i in back_rank[:3])
bhot = '、'.join(f'{i+1:02d}（{pct(pop["back"][i])}）' for i in back_rank[::-1][:3])
ld = R['last_draw']
rs = R['runs_summary']

runs_rows = ''.join(f'<tr><td>{esc(k)}</td><td class="num">{v["runs"]}</td><td class="num">{v["expected"]:.1f}</td>'
                    f'<td class="num">{v["z"]:+.2f}</td><td class="num">{fmt_p(v["p"])}</td><td>{verdict(v["p"])}</td></tr>'
                    for k, v in R['runs_series'].items())
pat_rows = ''.join(f'<tr><td>{esc(x["feature"])}</td><td class="num">{(x["mult"]-1)*100:+.1f}%</td><td class="num">{fmt_p(x["p"])}</td></tr>'
                   for x in R['pattern_effects'])
crowd_rows = ''.join(f'<tr><td>{d["no"]}</td><td>{d["date"]}</td><td>{balls(d["F"], d["B"])}</td><td class="num">{d["p1"]}</td>'
                     f'<td class="num">{d["p2"]}</td><td class="num">{d["sales"]/1e8:.2f}</td></tr>' for d in R['crowded_draws'][:6])
pick_rows = ''.join(f'<tr><td>第 {i+1} 注</td><td>{balls(p["F"], p["B"])}</td><td class="num">{p["mult"]:.2f}×</td>'
                    f'<td class="num">≈{1/p["mult"]:.1f} 倍</td></tr>' for i, p in enumerate(R['picks']))
ref_rows = ''.join(f'<tr><td>{esc(k)}</td><td class="num">{v:.2f}×</td></tr>' for k, v in R['ref_mult'].items())
seg_rows = ''.join(f'<tr><td>{s["range"]}</td><td class="num">{s["n"]}</td><td class="num">{fmt_p(s["p_front"])}</td><td>{verdict(s["p_front"])}</td>'
                   f'<td class="num">{fmt_p(s["p_back"])}</td><td>{verdict(s["p_back"])}</td></tr>' for s in R['chi_segments'])
rep = R['repeat']

def chi_row(name, c, n):
    return (f'<tr><td>{name}</td><td class="num">{n}</td><td class="num">{c["stat"]:.1f}</td><td class="num">{c["df"]}</td>'
            f'<td class="num">{fmt_p(c["p"])}</td><td class="num">{fmt_p(c["p_mc"]) if c["p_mc"]>0 else "&lt;0.001"}</td><td>{verdict(c["p"])}</td></tr>')

CSS = """
.viz-root{color-scheme:light;--surface-1:#fff;--surface-2:#f6f6f4;--text-primary:#191919;--text-secondary:#666;--grid:#e6e6e6;
--series-1:#257de0;--series-2:#f47230;--div-pos:#ec4647;--div-neg:#257de0;--band:#efefef;--front:#dc3c3d;--back:#257de0}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;--surface-1:#191919;--surface-2:#222;
--text-primary:#efefef;--text-secondary:#9c9c9c;--grid:#333;--series-1:#338ced;--series-2:#e76624;--div-pos:#eb6263;--div-neg:#338ced;--band:#2a2a2a;--front:#eb6263;--back:#338ced}}
*{box-sizing:border-box}body{margin:0;background:var(--surface-1)}
.viz-root{font-family:-apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;color:var(--text-primary);background:var(--surface-1);
max-width:880px;margin:0 auto;padding:32px 20px 80px;line-height:1.65;font-size:15px}
h1{font-size:26px;margin:0 0 4px}h2{font-size:20px;margin:40px 0 8px;padding-top:12px;border-top:1px solid var(--grid)}h3{font-size:16px;margin:24px 0 6px}
.sub{color:var(--text-secondary);margin:0 0 20px}
.callout{background:var(--surface-2);border-radius:10px;padding:14px 18px;margin:14px 0}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin:16px 0}
.kpi{background:var(--surface-2);border-radius:10px;padding:12px 14px}.kpi b{display:block;font-size:22px}.kpi span{color:var(--text-secondary);font-size:13px}
table.data{border-collapse:collapse;width:100%;font-size:13.5px;margin:8px 0 4px}
table.data th,table.data td{padding:6px 8px;border-bottom:1px solid var(--grid);text-align:left;vertical-align:middle}
table.data th{color:var(--text-secondary);font-weight:500}td.num{text-align:right;font-variant-numeric:tabular-nums}
small{color:var(--text-secondary)}
.tag{font-size:12px;padding:1px 7px;border-radius:9px;white-space:nowrap}.tag.ok{background:rgba(10,172,35,.14)}.tag.bad{background:rgba(220,60,61,.16)}
.tag.ok::before{content:"✓ "}.tag.bad::before{content:"! "}
.ball{display:inline-block;width:24px;height:24px;line-height:24px;border-radius:50%;text-align:center;font-size:12px;color:#fff;margin:1px;font-variant-numeric:tabular-nums}
.ball.f{background:var(--front)}.ball.b{background:var(--back)}
svg{width:100%;height:auto;display:block;margin:6px 0}
svg .grid{stroke:var(--grid);stroke-width:1}svg .base{stroke:var(--text-secondary);stroke-width:1}
svg .ax{fill:var(--text-secondary);font-size:10px}svg .lab{fill:var(--text-primary);font-size:12px}
svg .band{fill:var(--band)}svg .pos,svg .hot{fill:var(--div-pos)}svg .neg,svg .cold{fill:var(--div-neg)}
svg .ref{stroke:var(--text-secondary);stroke-dasharray:4 3}
svg .ci{stroke-width:2}svg .ci.s1{stroke:var(--series-1)}svg .ci.s2{stroke:var(--series-2)}
svg .dot{stroke:var(--surface-1);stroke-width:2}svg .dot.s1{fill:var(--series-1)}svg .dot.s2{fill:var(--series-2)}
svg .hit:hover rect:not([fill=transparent]),svg .hit:hover circle{opacity:.75}
.legend{display:flex;gap:16px;font-size:13px;color:var(--text-secondary);flex-wrap:wrap}.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
.heat{display:inline-block;min-width:30px;padding:0 6px;border-radius:4px;background:color-mix(in srgb,var(--series-1) calc(var(--s)*70%),transparent)}
details{margin:8px 0}summary{cursor:pointer;color:var(--text-secondary)}
.warn{border-left:3px solid var(--div-pos);padding-left:12px}
"""

body = f"""
<h1>超级大乐透历史开奖数据：随机性检验与选号分析</h1>
<p class="sub">数据：中国体育彩票官网（webapi.sporttery.cn）全部 {R['N']} 期开奖（{R['first']} 至 {R['last']}，第 {R['last_no']} 期）</p>

<div class="callout warn"><b>先说结论：</b>
2013 年以来，开奖号码与「完全随机」<b>没有统计差异</b>。冷号、热号、遗漏、重号都<b>不能预测下一期</b>，任何一注的一等奖概率都是 <b>1 / 21,425,712</b>。
论文和数据唯一支持的做法是：<b>避开大家都爱选的号码</b>。这样<b>中奖概率不变</b>，但万一中了，和你平分奖金的人更少。
</div>

<div class="kpis">
<div class="kpi"><b>{R['N']}</b><span>分析期数（2007–2026）</span></div>
<div class="kpi"><b>p = {fmt_p(R['chi_front_2013']['p'])}</b><span>2013 年后前区卡方检验（&gt;0.05 即随机）</span></div>
<div class="kpi"><b>{rs['sig05']} / {rs['k']}</b><span>游程检验显著的号码（随机情况下应有约 {rs['expected_sig05']:.1f} 个）</span></div>
<div class="kpi"><b>{ld['p1']:.0f} 注</b><span>最新一期（{R['last_no']}）一等奖注数，号码 {' '.join(f'{x:02d}' for x in ld['F'])} + {' '.join(f'{x:02d}' for x in ld['B'])}</span></div>
</div>

<h2>1. 卡方检验：每个号码出现的频率是否均匀</h2>
<p>前区每期开 5 个（35 选 5），后区每期开 2 个（12 选 2）。如果完全随机，每个号码长期出现的次数应接近期望值。
p 值同时给了两种：卡方分布近似，以及按「不放回抽取」模拟 4,000 次得到的蒙特卡洛 p 值。</p>
<table class="data"><thead><tr><th>检验</th><th>期数</th><th>χ²</th><th>自由度</th><th>p</th><th>蒙特卡洛 p</th><th>结论</th></tr></thead><tbody>
{chi_row('前区·全部年份', R['chi_front'], R['N'])}
{chi_row('前区·2007–2012', R['chi_front_pre2013'], R['n_pre2013'])}
{chi_row('<b>前区·2013 至今</b>', R['chi_front_2013'], R['n_2013'])}
{chi_row('后区·全部年份', R['chi_back'], R['N'])}
{chi_row('后区·2013 至今', R['chi_back_2013'], R['n_2013'])}
</tbody></table>
<details><summary>按四个时间段等分的卡方检验</summary>
<table class="data"><thead><tr><th>时间段</th><th>期数</th><th>前区 p</th><th></th><th>后区 p</th><th></th></tr></thead><tbody>{seg_rows}</tbody></table></details>

<h3>前区各号码出现次数偏离（z 分数），2007–2012</h3>
<div class="legend"><span><i style="background:var(--div-pos)"></i>多于期望</span><span><i style="background:var(--div-neg)"></i>少于期望</span><span><i style="background:var(--band)"></i>±1.96 随机波动范围</span></div>
{zbar_svg(R['freq_front_pre2013'], R['n_pre2013'], 5, 35, '2007-2012 前区偏离')}
<h3>前区各号码出现次数偏离（z 分数），2013 至今</h3>
{zbar_svg(R['freq_front_2013'], R['n_2013'], 5, 35, '2013 至今 前区偏离')}
<p><b>发现：</b>2007–2012 年，大号 29–35 明显开得偏多，15、16 偏少（p≈10⁻²⁹）。这是真实存在的物理偏差，很可能来自早期的摇奖设备或球组（我没有找到官方说明，属于推测）。
<b>2013 年起偏差消失</b>，各号码都落在随机波动范围内。这和文献里多次出现的情形一致：机械偏差一旦被发现就会被修正，所以「历史偏差」到今天已经不能利用。</p>

<h3>其他分布检验</h3>
<ul>
<li>前区和值的分布与理论分布对比：χ² p = {fmt_p(R['chi_sum']['p'])}（全部年份；平均和值 {R['chi_sum']['mean_obs']:.1f}，理论值 90）。偏差同样来自早期大号偏多。</li>
<li>每期第一个摇出的前区球（按出球顺序，{R['chi_first_ball']['n']} 期）：p = {fmt_p(R['chi_first_ball']['p'])}，{'符合随机' if R['chi_first_ball']['p']>=0.05 else '偏离'}。</li>
<li>相邻两期的前区重号个数：平均 {rep['mean_obs']:.3f} 个，超几何分布期望 {rep['mean_exp']:.3f}；分布检验 p = {fmt_p(rep['p'])}，符合随机。</li>
</ul>

<h2>2. 游程检验：号码出现的先后顺序是否随机</h2>
<p>游程检验看的是序列有没有「扎堆」或「交替」，即连续出现、连续不出的段落是不是比随机情况更多或更少。</p>
<p><b>逐号检验：</b>对 47 个号码（前区 35 + 后区 12）各自的「出现/未出现」序列做 Wald–Wolfowitz 游程检验。
p&lt;0.05 的有 <b>{rs['sig05']}</b> 个，随机情况下期望约 {rs['expected_sig05']:.1f} 个。最小 p = {fmt_p(rs['min_p'])}，经多重比较（Bonferroni）校正后为 {fmt_p(rs['bonferroni_min'])}。
47 个 p 值整体是否服从均匀分布，KS 检验 p = {fmt_p(rs['ks_uniform_p'])}。<b>结论：没有号码表现出「惯性」或「轮换」规律。</b></p>
<table class="data"><thead><tr><th>序列</th><th>游程数</th><th>期望</th><th>z</th><th>p</th><th>结论</th></tr></thead><tbody>{runs_rows}</tbody></table>
<p>前区和值的一阶自相关系数为 {R['autocorr_sum_lag1']:+.3f}，接近 0，说明上一期的和值对下一期没有可用信息。</p>

<h2>3. 冷热号统计，以及它们到底有没有用</h2>
<p>下面的表照常统计近期冷热和遗漏期数，<b>但真正的问题是：按冷热选号，下一期能多中吗？</b>
回测方法：每一期都用之前 100 期的数据选出 5 个前区号，统计下一期命中几个。纯随机情况下的期望是 5×5/35 = 0.714 个。</p>
<div class="legend"><span><i style="background:var(--series-1)"></i>2007–2012</span><span><i style="background:var(--series-2)"></i>2013 至今</span><span>横线为 95% 置信区间</span></div>
{backtest_svg(R['backtest_front_pre2013'], R['backtest_front_2013'], 25/35)}
<p><b>发现：</b>2007–2012 年「追热号」确实多中了约 28%（0.92 vs 0.714 个，p≈10⁻¹²）。原因就是上面说的物理偏差：开得多的号码会一直开得多。
<b>2013 年以后，所有策略都和随机选号一样</b>（各策略 p 值均 &gt;0.3）。后区的回测结果也一样（全部 p &gt; 0.1）。
这与 Clotfelter &amp; Cook (1993)、Suetens 等 (2015) 的结论一致：赌徒谬误（追冷号）和热手谬误（追热号）在随机开奖里都没有收益。</p>

<details><summary>前区冷热与遗漏明细（截至第 {R['last_no']} 期）</summary>{hot_table('front', 35, 5)}</details>
<details><summary>后区冷热与遗漏明细</summary>{hot_table('back', 12, 2)}</details>

<h2>4. 真正有数据支撑的部分：彩民扎堆选哪些号</h2>
<p>一等奖和二等奖是浮动奖，中奖者平分奖池。官网公布了每期的销售额和各奖级中奖注数，
所以可以用「<b>二等奖注数 ÷ 销售额</b>」反推每个号码被彩民选择的程度，这正是 Simon (1998) 和 Farrell 等 (2000) 用英国乐透数据的做法。
这里用的是 {pop['n_draws']} 期有销售额记录的数据（2016 年起），合计 {pop['total_p2']:,} 注二等奖；
模型为负二项回归，加入年份固定效应，用销售额作为暴露量。</p>
<div class="legend"><span><i style="background:var(--div-pos)"></i>比平均更热门（中了要和更多人分）</span><span><i style="background:var(--div-neg)"></i>比平均更冷门</span></div>
<h3>前区号码热门度</h3>{pop_svg(pop['front'], pop['front_se'], 35)}
<h3>后区号码热门度</h3>{pop_svg(pop['back'], None, 12, h=200)}
<p><b>最冷门的前区号：</b>{cold_list}<br><b>最热门的前区号：</b>{hot_list}<br>
<b>后区最冷门：</b>{bcold}；<b>最热门：</b>{bhot}<br>
<small>单个号码的估计标准误约 ±4.5%，只有两端的号码（偏离 &gt;9%）在统计上比较可靠。</small></p>

<h3>组合特征对「扎堆」程度的影响（每增加 1 个，二等奖注数的变化）</h3>
<table class="data"><thead><tr><th>特征</th><th>扎堆程度变化</th><th>p</th></tr></thead><tbody>{pat_rows}</tbody></table>
<p>和英国、丹麦的研究一致：<b>月份数字（≤12）、连号、6/8/9/18/28 这类「吉利数」更多人选；32–35 这类不可能是生日的号码更少人选。</b></p>

<h3>销售额相同的情况下，二等奖注数最多的几期</h3>
<table class="data"><thead><tr><th>期号</th><th>日期</th><th>号码</th><th>一等奖注数</th><th>二等奖注数</th><th>销售额（亿元）</th></tr></thead><tbody>{crowd_rows}</tbody></table>
<p><small>个别极端值可能是同一个人大量倍投造成的（例如 16150 期 106 注一等奖），并不完全代表大众偏好。</small></p>

<h2>5. 按论文结论给出的号码</h2>
<div class="callout warn">
<b>请先读这段：</b>下面每一注的中奖概率与任何其他一注<b>完全相同</b>（一等奖 1/21,425,712），<b>不会让你更容易中奖</b>。
它们只做了一件有数据支撑的事：选模型估计最冷门的号码组合，同时排除连号、等差图案、近 20 期开过的号（Simon 1998 发现很多人会照抄近期开奖号）。
目的是<b>万一中了，平分奖金的人尽量少</b>。买彩票的期望回报约为 −49%（返奖率约 51%），请把它当娱乐支出。
</div>
<table class="data"><thead><tr><th></th><th>号码</th><th>预计同号人数（平均组合 = 1.00×）</th><th>若中奖，单注奖金约为平均组合的</th></tr></thead><tbody>{pick_rows}</tbody></table>
<h3>对照：几种常见选法的预计同号人数</h3>
<table class="data"><thead><tr><th>组合</th><th>预计同号人数</th></tr></thead><tbody>{ref_rows}<tr><td>随机机选（平均）</td><td class="num">{R['avg_mult_random']:.2f}×</td></tr></tbody></table>
<p><small>模型只按单个号码叠加估计，没有计入「图案」本身的热门程度。像 01 02 03 04 05 这样的整齐组合，实际热门程度远高于表中数值；Simon (1998) 发现英国每期有上万人选 1-2-3-4-5-6。</small></p>
<p><b>和论文对照：</b>
<ol>
<li>开奖是随机的，往期数据不能预测（Clotfelter &amp; Cook 1993；Suetens 等 2015）。本文 2013 年后的数据也验证了这一点。</li>
<li>彩民选号高度不均匀，冷门组合中奖后分得更多（Simon 1998；Farrell 等 2000；Cook &amp; Clotfelter 1993）。本文第 4 节用大乐透自己的数据验证了这一点。</li>
<li>奖池越大，买的人越多，期望值依然为负（Gulley &amp; Scott 1993；Forrest 等 2002）。</li>
</ol></p>

<h2>方法与局限</h2>
<ul>
<li>数据来自 webapi.sporttery.cn 历史开奖接口，共 {R['N']} 期，没有缺期。出球顺序字段只有 {R['chi_first_ball']['n']} 期有效。</li>
<li>热门度模型只用了「基本投注」的二等奖注数，追加投注比例的变化由年份固定效应吸收。倍投、合买会放大噪声。</li>
<li>2007–2012 年存在偏差这一点在统计上非常确定，但原因（设备或球组）属于推测，没有查到官方说明。</li>
</ul>
"""

doc = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>超级大乐透随机性检验与选号分析</title><style>{CSS}</style></head><body><main class="viz-root">{body}</main></body></html>"""
open(OUT, 'w').write(doc)
print('written', OUT, len(doc))
