import json, html, sys, re
d = json.load(open(sys.argv[1]))['data']
def m(x): return f"{x:,.0f}"
def s(x): return ('+' if x >= 0 else '') + f"{x:,.0f}"
def cls(x): return 'green' if x >= 0 else 'red'
def esc(x): return html.escape(str(x))
def strip_lab(text, lab):
    t = str(text).lstrip()
    for pre in (lab + '：', lab + ':', lab):
        if t.startswith(pre):
            t = t[len(pre):].lstrip(' ：:')
            break
    if t.startswith('（') and '）：' in t[:20]:
        t = t.split('）：', 1)[1]
    # 【标题】源头： / 【标题】 形式，去掉重复标签词
    m = re.match(r'^【[^】]{1,30}】\s*' + re.escape(lab) + r'[：:]\s*', t)
    if m:
        t = t[m.end():]
    return t

hold = ''
for x in d['holdings'] + d['cashVehicles']:
    pnl = x.get('pnl', 0); pp = x.get('pnlPct', 0)
    tgt = f"{x['weightPct']:.1f}%/{x['targetPct']:.0f}%" if 'targetPct' in x else '现金'
    cur = '$' if x.get('currency') == 'USD' else '¥'
    hold += f"""<div class="card hold" data-symbol="{esc(x.get('symbol',''))}" data-shares="{x.get('shares',0)}" data-mv="{x['marketValue']}" style="padding:14px 16px">
<div class="row" style="border:none;padding:0"><b>{esc(x['name'])}</b><span class="gold" style="white-space:nowrap">{esc(x.get('symbol',''))}</span></div>
<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px 6px;margin-top:12px;white-space:nowrap">
<div><div class="label">份额</div><div class="num" style="font-size:16px">{x.get('shares',0):,}</div></div>
<div><div class="label">市值</div><div class="num mv" style="font-size:16px">¥{m(x['marketValue'])}</div></div>
<div><div class="label">成本/现价</div><div class="num" style="font-size:13px">{cur}{x['costPrice']:.2f}/<span class="px">{x.get('price',0):.2f}</span></div></div>
<div><div class="label">盈亏</div><div class="num {cls(pnl)}" style="font-size:13px">{s(pnl)} {pp:+.1f}%</div></div>
<div><div class="label">占比/目标</div><div class="num" style="font-size:16px">{tgt}</div></div>
<div><div class="label">费率·日涨跌</div><div class="num" style="font-size:13px">{x.get('expenseRatioPct','—')}% <span class="{cls(x.get('changePercent',0))}">{x.get('changePercent',0):+.1f}%</span></div></div>
</div></div>"""

labels = [('fedMoneyFlow','美联储 / 钱流向'),('variableChanges','变量变化'),('causalAnalysis','因果分析'),
          ('actionReason','当日操作 / 不操作理由'),('forecast','预判'),('historyComparison','历史对照'),
          ('forecastReview','预判复盘'),('tomorrowWatch','明日关注')]
reports = ''
for r in d['dailyReports']:
    body = ''.join(f"<p style='margin:14px 0'><b style='color:#17233b'>{lab}：</b>{esc(strip_lab(r[k], lab))}</p>" for k, lab in labels if r.get(k))
    reports += f"<div class='card'><div style='display:flex;justify-content:space-between;align-items:center;padding-bottom:10px;border-bottom:2px solid #e8d9ae'><span style='font-size:18px;font-weight:800'>{esc(r.get('reportDate',''))}</span><span class='badge'>日报</span></div>{body}</div>"

trades = ''
buys = [t for t in d['trades'] if t.get('side') in ('buy','sell')]
holds = [t for t in d['trades'] if t.get('side') == 'hold']
def trade_card(t, fold=False):
    cause = ''.join(f"<p style='margin:14px 0'><b style='color:#17233b'>{lab}：</b>{esc(strip_lab(t[k], lab))}</p>" for k, lab in
                    [('causeSource','源头'),('transmission','传导'),('stability','稳定性'),('sizing','仓位'),('invalidation','改主意条件')] if t.get(k))
    side = {'buy':'买入','sell':'卖出','hold':'规则记录'}.get(t.get('side',''),t.get('side',''))
    color = '#d92d20' if t.get('side')=='buy' else '#0a7d33' if t.get('side')=='sell' else '#17233b'
    name = t.get('name','') if t.get('side') in ('buy','sell') else (t.get('symbol','') if t.get('symbol')!='CASH' else '')
    meta = ('<p class="muted" style="font-size:13px;margin:4px 0 0">份额 ' + f"{t['shares']:,}" + ' · 价格 ' + f"{t['price']:.2f}" + ' · 金额 ¥' + m(t['amount']) + ' · 手续费 ¥' + f"{t.get('fee',0):.2f}" + '</p>') if t.get('shares') else ''
    head = f'<div style="display:flex;justify-content:space-between;align-items:center"><span style="font-size:18px;font-weight:800;color:{color}">{esc(side)} {esc(name)}</span><span class="muted" style="font-size:13px">{esc(str(t.get("createdAt",""))[:10])}</span></div>{meta}'
    if fold:
        return f"<details class='card'><summary style='cursor:pointer;list-style:none'>{head}</summary>{cause}</details>"
    return f"<div class='card'>{head}{cause}</div>"
rows = ''.join(
    f"<details style='border-top:1px solid #eef1f6'><summary style='cursor:pointer;list-style:none;display:grid;grid-template-columns:44px 1fr auto;gap:10px;align-items:start;padding:13px 0'>"
    f"<span style='font-weight:800;color:{'#d92d20' if t.get('side')=='buy' else '#0a7d33'}'>{'买入' if t.get('side')=='buy' else '卖出'}</span>"
    f"<span style='min-width:0'><b style='display:block'>{esc(t.get('name','').split('（')[0])}</b>"
    f"<span class='muted' style='font-size:12px;white-space:nowrap'>{esc(str(t.get('createdAt',''))[:10])} · {t['shares']:,}份 · {t['price']:.2f} · 费¥{t.get('fee',0):.2f}</span></span>"
    f"<b style='font-variant-numeric:tabular-nums'>¥{m(t['amount'])}</b></summary>"
    + ''.join(f"<p style='margin:12px 0'><b style='color:#17233b'>{lab}：</b>{esc(strip_lab(t[k], lab))}</p>" for k, lab in
              [('causeSource','源头'),('transmission','传导'),('stability','稳定性'),('sizing','仓位'),('invalidation','改主意条件')] if t.get(k))
    + "</details>" for t in buys)
trades += f"<h2 style='margin:16px 4px 4px'>买卖记录（{len(buys)}笔，点开看理由）</h2><div class='card' style='padding:4px 20px'>{rows}</div>"
trades += "<p class='muted' style='margin:16px 4px 4px;font-size:13px'>规则说明在「规则」页，日志只记买卖。</p>"

alloc = '<div style="display:grid;grid-template-columns:1fr 64px 64px 52px;gap:8px;padding:4px 0 8px" class="label"><span>资产</span><span style="text-align:right">当前</span><span style="text-align:right">目标</span><span style="text-align:right">偏离</span></div>'
for x in d['holdings']:
    cur, tgt = x['weightPct'], x['targetPct']
    diff = cur - tgt
    fill = min(cur / tgt * 100, 100)
    dcls = 'green' if diff >= 0 else 'red'
    name = x['name'].split('（')[0]
    alloc += f"""<div style="padding:11px 0;border-top:1px solid #eef1f6">
<div style="display:grid;grid-template-columns:1fr 64px 64px 52px;gap:8px;align-items:baseline;font-variant-numeric:tabular-nums">
<span style="min-width:0"><b style="white-space:nowrap">{esc(name)}</b><br><span class="muted" style="font-size:12px">{esc(x['symbol'])}</span></span>
<span class="gold" style="text-align:right;font-size:18px;font-weight:800">{cur:.1f}%</span>
<span class="muted" style="text-align:right;font-size:16px">{tgt:.1f}%</span>
<span class="{dcls}" style="text-align:right;font-size:13px">{diff:+.1f}</span></div>
<div style="height:6px;background:#eef1f6;border-radius:99px;margin-top:9px;overflow:hidden">
<i style="display:block;height:100%;width:{fill:.0f}%;background:linear-gradient(90deg,#b8860b,#f0c040);border-radius:99px"></i></div></div>"""

nav = [n['total'] for n in d['nav'] if isinstance(n, dict)]
pts = ''
if len(nav) > 1:
    lo, hi = min(nav), max(nav); rng = (hi - lo) or 1
    pts = ' '.join(f"{i/(len(nav)-1)*100:.1f},{36-(v-lo)/rng*32:.1f}" for i, v in enumerate(nav))

TIERS = [
 ('第一梯队 · 决定生死（每天必看）', ['短期风险三档与预判复盘','美联储利率 / 实际利率','行为纪律硬约束（防自己追涨杀跌/过度交易）','黑天鹅预案（战争/金融危机/交易所关闭）','组合偏离度','汇率敞口（美元资产）']),
 ('第二梯队 · 决定收益（每周看）', ['AI资本开支与融资','黄金价格位置','A股盈利与政策','中国政策','美国政策','国际局势','拥挤交易监测（物极必反）','股债相关性（2022式同跌预警）','风险贡献（权重×波动率）','核心-卫星结构','全球除中美与加密对冲仓','极端情景压力测试与流动性上限']),
 ('第三梯队 · 决定时机与成本（每月看）', ['现金生息管理','费用磨损','QDII成本与溢价（纳指/标普费率）','分红自动再投资','纸实脱钩监测（黄金白银）','各国央行','税务与合规监测（QDII额度/资本利得税/跨境资金）']),
 ('第四梯队 · 长期与记录（每年看）', ['20年目标跟踪','美元货币地位·三阶段预判','美元敞口下降滑道','九信号三层监测（美元衰退预警）','三种未来情景（货币格局）','回测验证（配置+再平衡 vs 60/40）','年度大复盘（配置/费率/数据源/规则进化）','历史参考（押韵不重复）','自查机制','预判准确率','交易日纪律与自动执行']),
]
by_title = {w['title']: w for w in d['watch']}
used = set()
watch = ''
for tier, titles in TIERS:
    cards = ''
    for t in titles:
        w = by_title.get(t)
        if not w: continue
        used.add(t)
        cards += f"<details class='card'><summary style='cursor:pointer;list-style:none;font-weight:700;font-size:16px'>{esc(w['title'])}</summary><p>{esc(w['currentState'])}</p><p class='muted'>触发：{esc(w['trigger'])}</p><p class='muted'>为什么盯：{esc(w['why'])}</p></details>"
    if cards:
        watch += f"<h2 style='margin:24px 4px 4px'>{tier}</h2>" + cards
rest = [w for w in d['watch'] if w['title'] not in used]
if rest:
    watch += "<h2 style='margin:24px 4px 4px'>其他</h2>" + ''.join(f"<details class='card'><summary style='cursor:pointer;list-style:none;font-weight:700;font-size:16px'>{esc(w['title'])}</summary><p>{esc(w['currentState'])}</p></details>" for w in rest)
sc = d['selfCheck']
sc_items = ''.join(f"<div class='row'><span>{'✅' if i['ok'] else '⚠️'} {esc(i['label'])}</span><span class='muted' style='font-size:12px;text-align:right;max-width:58%'>{esc(i['detail'])}</span></div>" for i in sc.get('items', []))

page = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>发财投资空间</title>
<style>
*{{box-sizing:border-box;-webkit-tap-highlight-color:transparent}}
body{{margin:0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:#f4f6fa;color:#17233b;padding-bottom:104px}}
header{{padding:32px 20px 16px;max-width:760px;margin:0 auto;}}
header h1{{text-align:center}}
header h1::after{{content:'';display:block;width:56px;height:4px;border-radius:99px;background:linear-gradient(90deg,#b8860b,#f0c040);margin:12px auto 0}}
h1{{font-size:28px;margin:0;font-weight:800;letter-spacing:4px}}
.sub{{color:#7a8699;font-size:13px;margin-top:12px}}
.live{{font-size:12px;color:#0a7d33;background:#e5f6ec;padding:4px 12px;border-radius:99px;font-weight:600}}
main{{padding:12px 16px;max-width:760px;margin:0 auto}}
.card{{background:#fff;border:1px solid #e6eaf1;border-radius:16px;padding:20px;margin:12px 0;box-shadow:0 2px 10px rgba(23,35,59,.05)}}
.hero{{background:#fff;color:#17233b}}

.label{{color:#7a8699;font-size:12px;letter-spacing:1px}}
.big{{font-size:44px;font-weight:800;letter-spacing:-1px;margin:6px 0 4px;font-variant-numeric:tabular-nums}}
.red{{color:#d92d20}}.green{{color:#0a7d33}}.gold{{color:#b8860b}}.muted{{color:#7a8699}}

.row{{display:flex;justify-content:space-between;align-items:center;gap:10px;white-space:nowrap;padding:10px 0;border-bottom:1px solid #eef1f6;font-size:16px;font-variant-numeric:tabular-nums}}
.row:last-child{{border-bottom:none}}
.badge{{display:inline-block;padding:4px 12px;border-radius:99px;font-size:12px;font-weight:600;background:#e5f6ec;color:#0a7d33}}

.grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}.grid .card{{margin:0;padding:16px}}
.num{{font-size:18px;font-weight:700;margin-top:4px;font-variant-numeric:tabular-nums}}
h2{{font-size:18px;margin:0 0 14px;font-weight:700;padding-left:12px;border-left:4px solid #f0c040;line-height:1.3}}
p{{line-height:1.8;font-size:16px;color:#2b3852;white-space:pre-wrap;word-break:break-word;margin:8px 0}}
nav{{position:fixed;bottom:16px;left:16px;right:16px;max-width:728px;margin:0 auto;background:rgba(255,255,255,.94);
border:1px solid #e6eaf1;border-radius:18px;display:flex;box-shadow:0 8px 28px rgba(23,35,59,.14);padding:6px;backdrop-filter:blur(12px)}}
nav button{{flex:1;background:none;border:none;color:#7a8699;font-size:13px;padding:9px 0 8px;border-radius:13px;cursor:pointer;line-height:1.5}}
nav button i{{display:block;font-style:normal;font-size:18px;line-height:1.2}}
nav button.on{{color:#fff;background:linear-gradient(150deg,#24365e,#1b2a4a);font-weight:700;box-shadow:0 4px 14px rgba(27,42,74,.35)}}
.page{{display:none}}.page.on{{display:block}}
</style></head><body>
<header><h1>发财投资空间</h1><div style="text-align:center;margin:8px 0"><button id="refreshBtn" onclick="refreshQuotes()" style="padding:8px 22px;border:none;border-radius:99px;background:#24365e;color:#fff;font-size:15px;font-weight:700">刷新行情</button><div id="refreshNote" class="muted" style="font-size:12px;margin-top:6px"></div></div><div class="sub">100万模拟 · 20年 · 更新于 {esc(d.get('todayDate',''))} · <span style="color:#0a7d33;font-weight:600">● 绿档运行中</span></div></header><main>
<section class="page on" id="p-overview">
<div class="card hero"><div class="label">总资产 TOTAL ASSETS</div><div class="big">¥{m(d['total'])}</div>
<div class="{cls(d['pnl'])}">净盈亏 {s(d['pnl'])} 元（{d['pnlPct']:+.2f}%）· 累计手续费 {d['cumulativeFees']:.2f} 元</div>
<div style="margin-top:10px"><span class="badge">● {esc(d['riskTier']['label'])}</span></div>
<p class="muted" style="font-size:13px">{esc(d['riskTier']['reason'])}</p>
<div class="row"><span class="muted">初始本金</span><span>¥{m(d['initial'])}</span></div>
<div class="row"><span class="muted">持仓市值</span><span>¥{m(d['holdingsValue'])}</span></div>
<div class="row"><span class="muted">现金（含生息）</span><span>¥{m(d['cash'])} · 活期 ¥{m(d['idleCash'])}</span></div>
<div class="row"><span class="muted">现金预估年收益</span><span>¥{m(d['cashEstAnnualIncome'])}（{d['cashEstYieldPct']:.2f}%）</span></div>
<div class="row"><span class="muted">下次定投</span><span>{esc(d.get('nextDcaDate','—'))}</span></div></div>
<div class="card"><h2>净值走势</h2><svg viewBox="0 0 100 40" style="width:100%;height:90px"><polyline points="{pts}" fill="none" stroke="#f0c040" stroke-width="1.2"/></svg></div>
<div class="grid">
<div class="card"><div class="label">经济美元敞口</div><div class="num">{d['fxExposure']['economicUsdPct']:.1f}%</div><div class="muted" style="font-size:12px">人民币升贬1%约影响 ¥{m(d['fxExposure']['impactPer1Pct'])}</div></div>
<div class="card"><div class="label">加权年管理费率</div><div class="num">{d['weightedExpensePct']:.2f}%</div><div class="muted" style="font-size:12px">预估年管理费 ¥{m(d['estAnnualMgmtFee'])}</div></div>
</div>
<div class="card"><h2>当前 / 目标配置</h2>{alloc}
<div style="padding:11px 0 2px;border-top:1px solid #eef1f6">
<div style="display:grid;grid-template-columns:1fr 64px 64px 52px;gap:8px;align-items:baseline;font-variant-numeric:tabular-nums">
<span><b>现金（含生息）</b></span>
<span style="text-align:right;font-size:18px;font-weight:800;color:#58a6ff">{d['cash']/d['total']*100:.1f}%</span>
<span class="muted" style="text-align:right;font-size:16px">{d['cashTargetPct']:.1f}%</span>
<span class="green" style="text-align:right;font-size:13px">+{d['cash']/d['total']*100-d['cashTargetPct']:.1f}</span></div>
<div class="muted" style="font-size:12px;margin-top:6px">首期分批建仓，现金偏高是计划内状态，定投逐步补仓 · 金条为达成目标的进度</div></div></div>
<div class="card"><h2>每日自查（{esc(sc.get('checkDate',''))}，问题 {sc.get('issueCount','—')} 项）</h2>{sc_items}</div>
</section>
<section class="page" id="p-holdings">{hold}</section>
<section class="page" id="p-daily">{reports}</section>
<section class="page" id="p-log">{trades}</section>
<section class="page" id="p-rules">
<div class="card"><h2>短期风险三档</h2><p>绿档：正常定投再平衡（当前）<br>黄档：单变量恶化，暂停定投、现金生息、不减仓<br>红档：多变量共振，减权益三成转短债黄金</p></div>
<div class="card"><h2>核心纪律</h2><p>· 硬抗禁令：单资产跌超20%必须审查因果<br>· 再平衡：低波动±2个百分点 / 中波动±5个百分点 / 高波动相对偏离20%<br>· 美元敞口滑道：上限35%→20%（20年）<br>· 行为纪律：单日调仓≤5%，每月≤8笔，改配置24小时冷静期<br>· 每次操作五段因果：源头、传导、稳定性、仓位、改主意条件</p></div>
{watch}
</section></main>
<nav><button class="on" onclick="go('overview',this)"><i>◉</i>总览</button><button onclick="go('holdings',this)"><i>▦</i>持仓</button><button onclick="go('daily',this)"><i>☰</i>日报</button><button onclick="go('log',this)"><i>✎</i>日志</button><button onclick="go('rules',this)"><i>⚖</i>规则</button></nav>
<script>function go(id,b){{document.querySelectorAll('.page').forEach(p=>p.classList.remove('on'));document.getElementById('p-'+id).classList.add('on');document.querySelectorAll('nav button').forEach(x=>x.classList.remove('on'));b.classList.add('on');scrollTo(0,0)}}</script>

<script>
async function refreshQuotes(){{
 const btn=document.getElementById('refreshBtn'),note=document.getElementById('refreshNote');
 btn.textContent='刷新中…';btn.disabled=true;
 const map={{'513500.SS':'1.513500','510300.SS':'1.510300','518800.SS':'1.518800','159941.SZ':'0.159941','511010.SS':'1.511010','159915.SZ':'0.159915','508056.SS':'1.508056','511990.SS':'1.511990'}};
 try{{
  const secids=Object.values(map).join(',');
  const r=await fetch('https://push2.eastmoney.com/api/qt/ulist.np/get?fltt=2&secids='+secids+'&fields=f12,f2,f3');
  const j=await r.json();const diff=(j.data&&j.data.diff)||[];
  const byCode={{}};diff.forEach(x=>byCode[x.f12]=x);
  let delta=0,updated=0;
  document.querySelectorAll('.hold').forEach(card=>{{
   const sym=card.dataset.symbol;const sec=map[sym];if(!sec)return;
   const code=sec.split('.')[1];const q=byCode[code];if(!q||!q.f2)return;
   const shares=parseFloat(card.dataset.shares),oldMv=parseFloat(card.dataset.mv);
   const newMv=shares*q.f2;delta+=newMv-oldMv;updated++;
   card.querySelector('.px').textContent=q.f2.toFixed(2);
   card.querySelector('.mv').textContent='¥'+Math.round(newMv).toLocaleString();
   card.dataset.mv=newMv;
  }});
  const big=document.querySelector('.big');
  const cur=parseFloat(big.textContent.replace(/[^0-9.]/g,''));
  big.textContent='¥'+Math.round(cur+delta).toLocaleString();
  note.textContent='已刷新 '+updated+' 只A股ETF · '+new Date().toLocaleTimeString('zh-CN')+'（美股VEA/IBIT/SGOV为日报价）';
 }}catch(e){{note.textContent='行情接口没连上，稍后再试';}}
 btn.textContent='刷新行情';btn.disabled=false;
}}
</script>
</body></html>"""
open('/home/hatch/workspace/facai-github/index.html', 'w').write(page)
print('ok', len(page))
