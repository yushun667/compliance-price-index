#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""静态站生成器：读取 data/*.json，输出 HTML、sitemap、robots。只用标准库。"""
import json
import os
import html
import datetime

BASE = "https://yushun667.github.io/compliance-price-index"
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "docs")
TODAY = datetime.date.today().isoformat()

TOPICS = [
    {"key": "gpsr", "title": "欧盟 GPSR 与欧盟责任人", "en": "EU GPSR Responsible Person",
     "intro": "欧盟《通用产品安全法规》(EU) 2023/988 自 2024-12-13 起适用。非欧盟卖家必须为每个产品指定欧盟境内责任人，并在商品页显示制造商、责任人、产品识别与安全警示信息。责任人本身必须由欧盟实体担任，这一段无法自行完成；材料准备、标签与商品页字段可以自己做。",
     "match": ["责任人", "GPSR", "技术文件审计"]},
    {"key": "epr", "title": "欧盟 EPR 注册（包装 / WEEE / 电池）", "en": "EU EPR registration",
     "intro": "生产者责任延伸（EPR）按国家、按类别分别注册，没有全欧盟通用号码。自 2026-08-12 起，PPWR 第 45 条要求平台先收集卖家的包装注册号，亚马逊已在多个站点阻断无号商品。",
     "match": ["EPR", "LUCID", "WEEE"]},
    {"key": "vat", "title": "欧盟 VAT 与关税", "en": "EU VAT and customs",
     "intro": "欧盟 VAT 按国注册与申报；自 2026-07-01 起取消 150 欧元免税额，改为每件 3 欧元固定关税。",
     "match": ["VAT", "税务代表", "关税"]},
    {"key": "ce", "title": "CE 与 UKCA 认证", "en": "CE marking and UKCA",
     "intro": "CE 与 UKCA 属于产品合规评定，技术文档与符合性声明可以自行准备，但多数品类需要认可实验室测试报告，这一段无法自行完成。",
     "match": ["CE", "UKCA"]},
    {"key": "fda", "title": "美国 FDA 注册", "en": "US FDA registration",
     "intro": "食品设施注册本身无官费，但境外企业必须指定美国代理人。医疗器械 510(k) 官费高昂且需实验室数据。",
     "match": ["FDA", "MoCRA", "510"]},
    {"key": "anvisa", "title": "巴西 ANVISA 注册", "en": "Brazil ANVISA registration",
     "intro": "巴西化妆品与医疗器械注册必须由巴西本地注册持有人（Registration Holder）持有，境外企业无法直接持有。",
     "match": ["ANVISA", "巴西"]},
    {"key": "bpom", "title": "印尼 BPOM 备案与清真认证", "en": "Indonesia BPOM and halal",
     "intro": "印尼化妆品与食品须经 BPOM 备案，并由印尼持牌申请人提交。2026-11-03 起新规取消了授权书、自由销售证明与 GMP 证书的海牙认证要求；2026-10-17 起清真认证强制。",
     "match": ["BPOM", "印尼", "清真"]},
    {"key": "sfda", "title": "沙特 SFDA 备案", "en": "Saudi SFDA notification",
     "intro": "沙特化妆品须通过 Ghad 系统备案，有效期 5 年，备案本身不收费，但必须由沙特境内持牌实体提交。医疗器械官费与项目成本显著更高。",
     "match": ["SFDA", "沙特"]},
    {"key": "eac", "title": "欧亚经济联盟 EAC 认证", "en": "EAEU EAC certification",
     "intro": "俄罗斯、白俄罗斯、哈萨克斯坦、亚美尼亚、吉尔吉斯斯坦五国适用 TR CU 技术法规。高风险品类必须申请合格证书（CoC），误用符合性声明（DoC）会清关失败。",
     "match": ["EAC"]},
    {"key": "game", "title": "游戏与应用上架合规", "en": "Game and app store compliance",
     "intro": "Steam、Google Play、App Store 都把问卷、披露与税表做成提交前置项，多数属于自证型材料。中国大陆版号属法定资质，非中国主体无法申请。",
     "match": ["游戏", "版号", "Steam", "App Store", "Google Play"]}
]

CSS = """
:root{--fg:#1a1a1a;--mut:#5b6470;--line:#e3e6ea;--bg:#fff;--acc:#0b6b53;--warn:#8a5a00;--card:#f7f8fa}
*{box-sizing:border-box}
body{margin:0;font:16px/1.7 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;color:var(--fg);background:var(--bg)}
.wrap{max-width:1000px;margin:0 auto;padding:24px 20px 64px}
header.site{border-bottom:1px solid var(--line);margin-bottom:28px;padding-bottom:14px}
header.site a.brand{color:var(--fg);text-decoration:none;font-weight:700;font-size:18px}
nav a{color:var(--acc);text-decoration:none;margin-right:14px;font-size:14px;white-space:nowrap}
nav a:hover{text-decoration:underline}
h1{font-size:26px;line-height:1.35;margin:.2em 0 .5em}
h2{font-size:19px;margin:1.8em 0 .6em;padding-top:.4em;border-top:1px solid var(--line)}
h3{font-size:16px;margin:1.2em 0 .4em}
p{margin:.6em 0}
.lead{color:var(--mut);font-size:15px}
table{width:100%;border-collapse:collapse;margin:14px 0;font-size:14px}
th,td{border:1px solid var(--line);padding:9px 10px;text-align:left;vertical-align:top}
th{background:var(--card);font-weight:600;white-space:nowrap}
td.price{font-weight:700;white-space:nowrap}
.tag{display:inline-block;background:var(--card);border:1px solid var(--line);border-radius:3px;padding:1px 6px;font-size:12px;color:var(--mut);margin-right:4px}
.tag.first{border-color:#b9d8cd;color:var(--acc)}
.tag.second{border-color:#e6d5b0;color:var(--warn)}
.src{font-size:12px;color:var(--mut);word-break:break-all}
.card{border:1px solid var(--line);border-radius:6px;padding:14px 16px;margin:12px 0;background:var(--card)}
ul{padding-left:20px}
li{margin:.25em 0}
.faq b{display:block;margin-top:14px}
.note{font-size:13px;color:var(--mut);border-left:3px solid var(--line);padding-left:12px;margin:18px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.grid .card{margin:0}
a{color:var(--acc)}
footer.site{margin-top:48px;padding-top:16px;border-top:1px solid var(--line);font-size:13px;color:var(--mut)}
input[type=search]{width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:6px;font-size:15px;margin:10px 0 16px}
@media(max-width:640px){table{font-size:13px}th,td{padding:7px}}
"""

NAV = "".join('<a href="%s/%s/">%s</a>' % (BASE, k, label) for k, label in [
    ("gpsr", "GPSR"), ("epr", "EPR"), ("vat", "VAT"), ("ce", "CE"), ("fda", "FDA"),
    ("anvisa", "巴西"), ("bpom", "印尼"), ("sfda", "沙特"), ("eac", "EAC"),
    ("game", "游戏上架"), ("software", "软件比价"), ("rules", "规则库"), ("offers", "全部报价")])


def esc(s):
    return html.escape(str(s), quote=True)


def page(title, desc, body, canonical, extra_ld=None):
    blocks = [json.dumps({"@context": "https://schema.org", "@type": "WebPage",
                          "name": title, "description": desc, "url": canonical}, ensure_ascii=False)]
    if extra_ld:
        blocks.extend(json.dumps(x, ensure_ascii=False) for x in extra_ld)
    ld_html = "\n".join('<script type="application/ld+json">%s</script>' % b for b in blocks)
    return """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<link rel="canonical" href="%s">
<style>%s</style>
%s
</head>
<body>
<div class="wrap">
<header class="site">
<a class="brand" href="%s/">出海合规比价</a>
<nav style="margin-top:8px">%s</nav>
</header>
%s
<footer class="site">
<p>本站为中立信息库，不提供代办服务，不构成法律、税务或合规建议。所有价格与规则均标注来源与核对日期，实际以厂商与主管机构为准。</p>
<p>数据更新：%s · <a href="%s/data/offers.json">报价 JSON</a> · <a href="%s/data/rules.json">规则 JSON</a> · <a href="%s/data/tools.json">软件 JSON</a></p>
</footer>
</div>
</body>
</html>
""" % (esc(title), esc(desc), esc(canonical), CSS, ld_html, BASE, NAV, body, TODAY, BASE, BASE, BASE)


def source_tag(kind):
    if kind.startswith("一手"):
        return '<span class="tag first">一手来源</span>'
    if kind.startswith("二手"):
        return '<span class="tag second">二手来源</span>'
    return '<span class="tag">%s</span>' % esc(kind)


def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


def offer_rows(offers):
    rows = []
    for o in offers:
        rows.append(
            '<tr><td><b>%s</b><br><span class="src">%s</span></td>'
            '<td class="price">%s</td><td>%s</td><td>%s</td><td>%s</td>'
            '<td>%s<br><a class="src" href="%s" rel="nofollow noopener" target="_blank">来源</a> · 核对 %s</td></tr>'
            % (esc(o["provider"]), esc(o["market"]), esc(o["price"]), esc(o["unit"]),
               esc(o["includes"]), esc(o["excludes"]), source_tag(o["source_type"]),
               esc(o["source_url"]), esc(o["verified_at"])))
    return ("<table><thead><tr><th>服务商 / 市场</th><th>报价</th><th>计价单位</th>"
            "<th>包含</th><th>不含</th><th>来源与核对日期</th></tr></thead><tbody>"
            + "".join(rows) + "</tbody></table>")


def rule_card(r):
    pts = "".join("<li>%s</li>" % esc(p) for p in r.get("points", []))
    head = '<a href="%s/rules/%s/">%s</a>' % (BASE, r["slug"], esc(r["title"]))
    return ('<div class="card"><h3>%s</h3><p>%s</p><ul>%s</ul>'
            '<p class="src">%s · 来源日期 %s · 核对 %s · <a href="%s" rel="nofollow noopener" target="_blank">原文</a></p></div>'
            % (head, esc(r["summary"]), pts, esc(r["market"]), esc(r["source_date"]),
               esc(r["verified_at"]), esc(r["source_url"])))


def faq_block(items):
    out = '<div class="faq">' + "".join("<b>%s</b><p>%s</p>" % (esc(q), esc(a)) for q, a in items) + "</div>"
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q,
                          "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}
    return out, ld


def main():
    offers = json.load(open(os.path.join(ROOT, "data", "offers.json"), encoding="utf-8"))["offers"]
    tools = json.load(open(os.path.join(ROOT, "data", "tools.json"), encoding="utf-8"))["tools"]
    rules = json.load(open(os.path.join(ROOT, "data", "rules.json"), encoding="utf-8"))["rules"]
    countries = json.load(open(os.path.join(ROOT, "data", "epr_countries.json"), encoding="utf-8"))["countries"]

    for name in ("offers", "tools", "rules", "epr_countries"):
        src = os.path.join(ROOT, "data", name + ".json")
        write("data/%s.json" % name, open(src, encoding="utf-8").read())

    cards = []
    for t in TOPICS:
        n = sum(1 for o in offers if any(k in o["service"] or k in o["provider"] for k in t["match"]))
        cards.append('<div class="card"><h3><a href="%s/%s/">%s</a></h3><p class="lead">%s</p>'
                     '<p><span class="tag">%d 条报价</span></p></div>'
                     % (BASE, t["key"], esc(t["title"]), esc(t["en"]), n))
    body = (
        "<h1>出海合规服务比价与规则库</h1>"
        '<p class="lead">中立、逐条标注来源与核对日期的出海合规价格与规则数据库。覆盖欧盟 GPSR 与责任人、EPR、VAT、CE，美国 FDA，巴西 ANVISA，印尼 BPOM，沙特 SFDA，欧亚经济联盟 EAC，以及游戏与应用上架。</p>'
        "<h2>为什么做这个</h2>"
        "<p>这个市场的价格信息高度不透明：多数代办公司只写「询价」，少数公开价目表的厂商只讲自己的方案。买家要在几十家服务商之间做选择，却拿不到可比较的价格。本站把能查到的公开报价集中起来，每条标明是厂商官网价目表（一手）还是第三方文章（二手），以及核对日期。</p>"
        "<p>本站<strong>不卖代办服务</strong>，也不替任何厂商站台。规则部分只引用官方与权威来源并注明条款。</p>"
        "<h2>分类</h2><div class=\"grid\">%s</div>"
        "<h2>数据规模</h2>"
        "<p>当前收录 <b>%d</b> 条服务报价、<b>%d</b> 款合规软件与免费工具、<b>%d</b> 条法规与平台规则要点。全部数据以 JSON 公开，可自由取用。</p>"
        "<h2>怎么用</h2>"
        '<ul><li>先看分类页的报价表，了解市场区间；</li><li>再看该分类下的规则要点，判断哪些必须做、哪些可以自己做；</li>'
        '<li>需要工具时看 <a href="%s/software/">合规软件比价</a>，其中不少是免费的；</li>'
        '<li>要核验原始数据，直接下载 <a href="%s/data/offers.json">报价 JSON</a>。</li></ul>'
        '<p class="note">价格与规则会变。本站按核对日期标注，引用前请以厂商与主管机构的最新页面为准。</p>'
        % ("".join(cards), len(offers), len(tools), len(rules), BASE, BASE))
    write("index.html", page(
        "出海合规比价 · 欧盟 GPSR / EPR / VAT / CE / FDA / ANVISA / BPOM / SFDA / EAC 报价与规则库",
        "中立、标注来源与核对日期的出海合规服务报价与法规规则数据库，覆盖欧盟、美国、巴西、印尼、沙特、欧亚经济联盟与游戏上架。",
        body, BASE + "/"))

    for t in TOPICS:
        rel = [o for o in offers if any(k in o["service"] or k in o["provider"] for k in t["match"])]
        rel_rules = [r for r in rules if r["topic"] == t["key"]]
        parts = ["<h1>%s</h1>" % esc(t["title"]), '<p class="lead">%s</p>' % esc(t["intro"])]
        if rel:
            parts.append("<h2>市场报价（%d 条）</h2>" % len(rel))
            parts.append("<p>已核实的公开报价如下。计价单位差异很大，直接比较单价容易误判，请同时看「计价单位」与「包含 / 不含」。</p>")
            parts.append(offer_rows(rel))
        else:
            parts.append("<h2>市场报价</h2><p>该分类暂无已核实的公开报价（多数服务商只提供「询价」）。</p>")
        if rel_rules:
            parts.append("<h2>规则要点（%d 条）</h2>" % len(rel_rules))
            parts.append("".join(rule_card(r) for r in rel_rules))
        faqs = []
        if rel:
            lo = rel[0]
            faqs.append(("%s 大概多少钱？" % t["title"],
                         "已核实的公开报价从 %s 起（%s，计价单位：%s）。不同服务商的计价单位不同，有的按产品族、有的按 SKU、有的按国家，横向比较时要看清包含哪些服务。"
                         % (lo["price"], lo["provider"], lo["unit"])))
            faqs.append(("这些报价是官方的吗？",
                         "本站区分一手与二手来源：一手指厂商官网价目表，二手指第三方文章或竞品对比表。每条都附来源链接与核对日期。二手来源可能过时或口径不同。"))
        faqs.append(("哪些环节必须由持牌机构或实验室完成？",
                     "涉及责任人、授权代表、税务代表、持证申请人、认可实验室测试报告、认证机构发证的环节，境外企业无法自行完成。本站只整理流程与材料信息，不提供代办。"))
        faqs.append(("规则会变吗？",
                     "会，而且变得很快。每个分类页的规则要点都标注了来源日期与本站核对日期，引用前请核对主管机构最新版本。"))
        if t["key"] == "epr" and countries:
            parts.append("<h2>分国别明细（%d 国）</h2>" % len(countries))
            parts.append('<div class="grid">' + "".join(
                '<div class="card"><h3><a href="%s/epr/%s/">%s EPR</a></h3><p class="lead">%s</p>'
                '<p><span class="tag">%d 条代理报价</span></p></div>'
                % (BASE, c["slug"], esc(c["name_cn"]), esc(c["registry"]), len(c.get("agency_quotes", [])))
                for c in countries) + "</div>")
        fb, ld = faq_block(faqs)
        parts.append("<h2>常见问题</h2>" + fb)
        parts.append('<p class="note">本页信息不构成法律、税务或合规建议。报价以厂商最终报价为准，规则以主管机构最新文本为准。</p>')
        write("%s/index.html" % t["key"], page(
            "%s · 报价与规则（%s）" % (t["title"], t["en"]),
            "%s：%d 条已核实报价与 %d 条规则要点，逐条附来源与核对日期。" % (t["intro"][:60], len(rel), len(rel_rules)),
            "".join(parts), "%s/%s/" % (BASE, t["key"]), [ld]))

    for c in countries:
        parts = ['<h1>%s EPR（%s）</h1>' % (esc(c["name_cn"]), esc(c["name_en"])),
                 '<p class="lead">注册机构：%s · <a href="%s" rel="nofollow noopener" target="_blank">官方入口</a> · <a href="%s/epr/">返回 EPR 总览</a></p>'
                 % (esc(c["registry"]), esc(c["registry_url"]), BASE)]

        def sec(title, items):
            if not items:
                return ""
            return "<h2>%s</h2><ul>%s</ul>" % (title, "".join("<li>%s</li>" % esc(x) for x in items))

        parts.append(sec("触发条件", [c["trigger"]]))
        parts.append(sec("是否需要授权代表", [c["authorized_rep"]]))
        parts.append(sec("官方费用", c.get("official_fees", [])))
        parts.append(sec("计划（scheme）费用", c.get("scheme_fees", [])))
        parts.append(sec("标签要求", c.get("labelling", [])))
        parts.append(sec("申报期限", c.get("deadlines", [])))
        parts.append(sec("罚则", c.get("penalties", [])))
        parts.append(sec("需要注意", c.get("notes", [])))
        if c.get("agency_quotes"):
            rows = "".join(
                '<tr><td><b>%s</b></td><td class="price">%s</td><td>%s</td>'
                '<td>%s<br><a class="src" href="%s" rel="nofollow noopener" target="_blank">来源</a> · 核对 %s</td></tr>'
                % (esc(q["provider"]), esc(q["price"]), esc(q["unit"]), source_tag(q["source_type"]),
                   esc(q["source_url"]), esc(q["verified_at"]))
                for q in c["agency_quotes"])
            parts.append("<h2>已核实的代理报价</h2><table><thead><tr><th>服务商</th><th>报价</th>"
                         "<th>计价单位</th><th>来源与核对日期</th></tr></thead><tbody>%s</tbody></table>" % rows)
        srcs = "".join('<li><a href="%s" rel="nofollow noopener" target="_blank">%s</a>（来源日期 %s）</li>'
                       % (esc(s["url"]), esc(s["url"]), esc(s["date"])) for s in c.get("sources", []))
        parts.append('<h2>来源</h2><ul>%s</ul><p class="src">本站核对日期：%s</p>' % (srcs, esc(c["verified_at"])))
        parts.append('<p class="note">本页为信息整理，不构成法律建议。EPR 规则与费率变动频繁，请以主管机构与生态组织最新公布为准。</p>')
        write("epr/%s/index.html" % c["slug"], page(
            "%s EPR 注册：费用、授权代表、标签与期限" % c["name_cn"],
            "%s EPR：注册机构 %s，含官方费用、计划费用、授权代表要求、标签与申报期限、罚则与已核实代理报价，附来源与核对日期。"
            % (c["name_cn"], c["registry"]),
            "".join(parts), "%s/epr/%s/" % (BASE, c["slug"])))

    idx = ["<h1>规则库</h1>", '<p class="lead">法规与平台规则要点，每条附官方或权威来源、来源日期与本站核对日期。</p>']
    for t in TOPICS:
        rs = [r for r in rules if r["topic"] == t["key"]]
        if not rs:
            continue
        idx.append("<h2>%s</h2>" % esc(t["title"]))
        idx.append("<ul>" + "".join(
            '<li><a href="%s/rules/%s/">%s</a> — %s</li>' % (BASE, r["slug"], esc(r["title"]), esc(r["summary"][:60]))
            for r in rs) + "</ul>")
    write("rules/index.html", page(
        "规则库 · 出海合规法规与平台规则要点",
        "出海合规规则库：欧盟 GPSR、PPWR、关税改革、印尼 BPOM、沙特 SFDA、EAC 与游戏上架规则要点，附官方来源与核对日期。",
        "".join(idx), BASE + "/rules/"))

    for r in rules:
        topic_title = next((t["title"] for t in TOPICS if t["key"] == r["topic"]), r["topic"])
        body = ("<h1>%s</h1>"
                '<p class="lead">%s · 分类：<a href="%s/%s/">%s</a></p>'
                "<p>%s</p><h2>要点</h2><ul>%s</ul>"
                '<h2>来源</h2><p class="src">原文：<a href="%s" rel="nofollow noopener" target="_blank">%s</a><br>'
                "来源日期：%s · 本站核对日期：%s</p>"
                '<p class="note">本条为信息整理，不构成法律建议。法规会修订，请以主管机构最新文本为准。</p>'
                % (esc(r["title"]), esc(r["market"]), BASE, r["topic"], esc(topic_title),
                   esc(r["summary"]),
                   "".join("<li>%s</li>" % esc(p) for p in r.get("points", [])),
                   esc(r["source_url"]), esc(r["source_url"]), esc(r["source_date"]), esc(r["verified_at"])))
        write("rules/%s/index.html" % r["slug"], page(
            "%s · 出海合规规则库" % r["title"], r["summary"][:120], body,
            "%s/rules/%s/" % (BASE, r["slug"])))

    rows = []
    for x in tools:
        rows.append('<tr><td><b>%s</b><br><span class="src">%s</span></td><td class="price">%s</td>'
                    "<td>%s</td><td>%s</td><td>%s</td>"
                    '<td>%s<br><a class="src" href="%s" rel="nofollow noopener" target="_blank">来源</a> · 核对 %s</td></tr>'
                    % (esc(x["name"]), esc(x["category"]), esc(x["price"]), esc(x["unit"]),
                       esc(x["free_tier"]), esc(x["scope"]), source_tag(x["source_type"]),
                       esc(x["url"]), esc(x["verified_at"])))
    body = ("<h1>合规软件与免费工具比价</h1>"
            '<p class="lead">%d 款工具。合规软件市场里免费工具很多，先看免费档够不够用，再考虑付费。</p>'
            "<table><thead><tr><th>工具 / 类别</th><th>价格</th><th>计价</th><th>免费档</th><th>覆盖范围</th>"
            "<th>来源与核对日期</th></tr></thead><tbody>%s</tbody></table>"
            '<p class="note">功能与价格均来自厂商公开页面，核对日期见每行。厂商可能随时调整。</p>'
            % (len(tools), "".join(rows)))
    write("software/index.html", page(
        "合规软件与免费工具比价 · GPSR / EPR / 化妆品配方 / 上架检查",
        "合规软件比价：EUProof、GPSRPilot、SellerGuardrails、SellCrisp、VAIN、Cosmetica、Worldover 等 %d 款工具的价格、免费档与覆盖范围。" % len(tools),
        body, BASE + "/software/"))

    all_rows = []
    for o in offers:
        all_rows.append('<tr data-k="%s"><td><b>%s</b></td><td>%s</td><td class="price">%s</td><td>%s</td>'
                        '<td>%s</td><td><a class="src" href="%s" rel="nofollow noopener" target="_blank">来源</a> · %s · 核对 %s</td></tr>'
                        % (esc((o["service"] + o["provider"] + o["market"]).lower()), esc(o["service"]),
                           esc(o["provider"]), esc(o["price"]), esc(o["unit"]), esc(o["includes"]),
                           esc(o["source_url"]), esc(o["source_type"]), esc(o["verified_at"])))
    body = ("<h1>全部报价（%d 条）</h1>"
            '<p class="lead">按服务、商、市场或关键词筛选。</p>'
            '<input type="search" id="q" placeholder="例如：责任人、EPR、LUCID、沙特、印尼、CE、FDA">'
            "<table><thead><tr><th>服务</th><th>服务商</th><th>报价</th><th>计价单位</th><th>包含</th><th>来源</th></tr></thead>"
            "<tbody>%s</tbody></table>"
            "<script>var q=document.getElementById('q'),rows=document.querySelectorAll('tbody tr');"
            "q.addEventListener('input',function(){var v=q.value.trim().toLowerCase();"
            "rows.forEach(function(r){r.style.display=(!v||r.dataset.k.indexOf(v)>-1)?'':'none'});});</script>"
            % (len(offers), "".join(all_rows)))
    write("offers/index.html", page(
        "全部报价 · 出海合规服务价格数据库",
        "出海合规服务全部报价：%d 条，逐条附来源与核对日期。" % len(offers), body, BASE + "/offers/"))

    urls = [BASE + "/"] + ["%s/%s/" % (BASE, t["key"]) for t in TOPICS]
    urls += [BASE + "/rules/", BASE + "/software/", BASE + "/offers/"]
    urls += ["%s/rules/%s/" % (BASE, r["slug"]) for r in rules]
    urls += ["%s/epr/%s/" % (BASE, c["slug"]) for c in countries]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append("  <url><loc>%s</loc><lastmod>%s</lastmod></url>" % (u, TODAY))
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm))
    write("robots.txt", "User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % BASE)

    print("urls: %d | offers: %d | tools: %d | rules: %d" % (len(urls), len(offers), len(tools), len(rules)))


if __name__ == "__main__":
    main()
