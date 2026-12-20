"""Build one English page per Korean supply-contract filing, for people who search a
specific company or ticker when an order is announced.

Reads live-feed records (JSON list, same schema as the Apify Actor output) and writes
  docs/filings/<rcept_no>.html, docs/filings/index.html, docs/sitemap.xml
Only headline fields go on a page (company, ticker, counterparty, item, amount, % of
revenue, period). Pages older than --max-age-days are removed: the live feed covers the
last 90 days, older history is a separate product.

  python3 tools/build_filing_pages.py ~/Desktop/dart-event-api/output_feed.json --limit 20
"""
import argparse, datetime as dt, html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = DOCS / "filings"
STATE = ROOT / "tools" / "filing_pages.json"
SITE = "https://classic2424.github.io/korea-filings-radar/"
ACTOR = "https://apify.com/kr-data-labs/korea-stock-market-filings-scraper-kospi-kosdaq-opendart"
TEST = ACTOR + "/examples/latest-10-korean-filings-quick-test"
MCP = "https://mcp.apify.com/?tools=kr-data-labs/korea-stock-market-filings-scraper-kospi-kosdaq-opendart"
e = html.escape


def krw_words(n):
    for size, word in ((10**12, "trillion"), (10**9, "billion"), (10**6, "million")):
        if n >= size:
            v = n / size
            return f"KRW {v:,.2f} {word}" if v < 10 else f"KRW {v:,.1f} {word}" if v < 100 else f"KRW {v:,.0f} {word}"
    return f"KRW {n:,}"


def eligible(r):
    c = r.get("contract_details") or {}
    return (r.get("event_type") == "SUPPLY_CONTRACT" and not r.get("is_amendment")
            and c.get("contract_amount_krw") and c.get("revenue_ratio_pct") is not None
            and not r.get("quality_flags"))


def slim(r):
    c = r["contract_details"]
    return {k: r.get(k) for k in ("rcept_no", "market", "company_name_en", "stock_code", "disclosure_date",
                                  "disclosure_time_kst", "is_confidential", "dart_viewer_url")} | {
        k: c.get(k) for k in ("contract_amount_krw", "revenue_ratio_pct", "counterparty_en",
                              "contract_item_en", "contract_start_date", "contract_end_date")}


def headline(p):
    who = p["counterparty_en"] or "an undisclosed counterparty"
    return f"{p['company_name_en']} ({p['stock_code']}) signs {krw_words(p['contract_amount_krw'])} supply contract with {who}"


STYLE = """:root{--ink:#1a1d23;--muted:#5b6270;--line:#e3e6eb;--accent:#1f5fbf;--bg:#fbfbfc}
*{box-sizing:border-box}body{margin:0;font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;color:var(--ink);background:var(--bg)}
main{max-width:820px;margin:0 auto;padding:40px 20px 64px}h1{font-size:1.6rem;line-height:1.3;margin:0 0 10px}
h2{font-size:1.15rem;margin:36px 0 10px;padding-top:16px;border-top:1px solid var(--line)}a{color:var(--accent)}
.muted{color:var(--muted)}table{width:100%;border-collapse:collapse;font-size:.95rem}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--muted);font-weight:600;width:34%}
code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.86rem;word-break:break-all}ul{padding-left:20px}
footer{margin-top:40px;color:var(--muted);font-size:.88rem}"""


def page(p, same_day):
    h = headline(p)
    pct = f"{p['revenue_ratio_pct']:g}%"
    period = " to ".join(x for x in (p["contract_start_date"], p["contract_end_date"]) if x) or "Not stated"
    filed = p["disclosure_date"] + (f", {p['disclosure_time_kst']} KST" if p["disclosure_time_kst"] else "")
    who = e(p["counterparty_en"]) if p["counterparty_en"] else "Not disclosed (confidential)"
    desc = (f"{p['company_name_en']} ({p['market']}: {p['stock_code']}) disclosed a {krw_words(p['contract_amount_krw'])} "
            f"supply contract on {p['disclosure_date']}, {pct} of its recent revenue. English fields from the DART filing.")
    others = "".join(f'<li><a href="{q["rcept_no"]}.html">{e(headline(q))}</a></li>' for q in same_day[:8])
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(h)}, {pct} of revenue | Korea Filings Radar</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}filings/{p['rcept_no']}.html">
<style>{STYLE}</style></head><body><main>
<p class="muted"><a href="../">Korea Filings Radar</a> / <a href="./">Supply contracts</a></p>
<h1>{e(h)}</h1>
<p class="muted">{p['market']} · filed {filed} · contract amount = {pct} of recent revenue</p>
<table>
<tr><th>Company</th><td>{e(p['company_name_en'])}</td></tr>
<tr><th>Ticker (KRX)</th><td>{p['stock_code']} ({p['market']})</td></tr>
<tr><th>Counterparty</th><td>{who}</td></tr>
<tr><th>Contract item</th><td>{e(p['contract_item_en'] or 'Not stated')}</td></tr>
<tr><th>Contract amount</th><td>{krw_words(p['contract_amount_krw'])} (KRW {p['contract_amount_krw']:,})</td></tr>
<tr><th>% of recent revenue</th><td>{pct}</td></tr>
<tr><th>Contract period</th><td>{period}</td></tr>
<tr><th>Filed</th><td>{filed}</td></tr>
<tr><th>DART receipt no.</th><td><a href="{e(p['dart_viewer_url'])}" rel="nofollow">{p['rcept_no']}</a> (original Korean filing)</td></tr>
</table>
<p class="muted">Read from the filing's own tables; the amount ÷ revenue is checked in code against the printed ratio. Company names, counterparty and item are machine translations: use the ticker and receipt number as identifiers.</p>

<h2>Get filings like this as data</h2>
<ul>
<li>Every new KOSPI/KOSDAQ supply contract and convertible-bond refixing from the last 90 days, as English JSON with typed fields, corrections and quality flags: <a href="{ACTOR}">live feed on Apify</a> ($0.15 per filing).</li>
<li>Try it on 10 recent filings: <a href="{TEST}">quick test</a> (max $1.50).</li>
<li>For AI agents (Claude, Cursor, any MCP client): <code>{MCP}</code></li>
</ul>
{f'<h2>Other supply contracts filed {p["disclosure_date"]}</h2><ul>{others}</ul>' if others else ''}
<footer>Data source: OpenDART, Financial Supervisory Service (Korea). Not investment advice.</footer>
</main></body></html>
"""


def index(pages):
    by_day = {}
    for p in pages:
        by_day.setdefault(p["disclosure_date"], []).append(p)
    body = "".join(
        f"<h2>{d}</h2><ul>" + "".join(
            f'<li><a href="{p["rcept_no"]}.html">{e(headline(p))}</a> ({p["revenue_ratio_pct"]:g}% of revenue)</li>'
            for p in ps) + "</ul>" for d, ps in sorted(by_day.items(), reverse=True))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Korean supply contracts (KOSPI, KOSDAQ), recent filings in English | Korea Filings Radar</title>
<meta name="description" content="Recent single sales and supply contract filings of KOSPI and KOSDAQ companies on DART: counterparty, contract item, amount in KRW and % of revenue, in English.">
<link rel="canonical" href="{SITE}filings/">
<style>{STYLE}</style></head><body><main>
<p class="muted"><a href="../">Korea Filings Radar</a></p>
<h1>Recent Korean supply contracts (KOSPI, KOSDAQ)</h1>
<p>A selection of recent single sales and supply contract filings (단일판매·공급계약체결) on DART, with the headline fields in English. The full feed, with convertible-bond events, corrections and typed JSON, is on <a href="{ACTOR}">Apify</a> and for AI agents at <code>{MCP}</code>.</p>
{body}
<footer>Data source: OpenDART, Financial Supervisory Service (Korea). Machine-translated names. Not investment advice.</footer>
</main></body></html>
"""


def sitemap(pages, today):
    urls = [(SITE, today), (SITE + "llms.txt", today), (SITE + "filings/", today)] + [
        (f"{SITE}filings/{p['rcept_no']}.html", p["disclosure_date"]) for p in pages]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("records")
    ap.add_argument("--limit", type=int, default=20, help="new pages to add this run (largest amounts first)")
    ap.add_argument("--max-age-days", type=int, default=90)
    a = ap.parse_args()
    today = dt.date.today()
    cutoff = (today - dt.timedelta(days=a.max_age_days)).isoformat()

    state = {p["rcept_no"]: p for p in json.loads(STATE.read_text())} if STATE.exists() else {}
    new = [slim(r) for r in json.load(open(a.records, encoding="utf-8"))
           if eligible(r) and r["rcept_no"] not in state and r["disclosure_date"] >= cutoff]
    new.sort(key=lambda p: -p["contract_amount_krw"])
    for p in new[:a.limit]:
        state[p["rcept_no"]] = p
    pages = sorted((p for p in state.values() if p["disclosure_date"] >= cutoff),
                   key=lambda p: (p["disclosure_date"], p["contract_amount_krw"]), reverse=True)

    OUT.mkdir(parents=True, exist_ok=True)
    keep = {p["rcept_no"] for p in pages}
    for f in OUT.glob("*.html"):
        if f.stem != "index" and f.stem not in keep:
            f.unlink()
    for p in pages:
        same_day = [q for q in pages if q["disclosure_date"] == p["disclosure_date"] and q is not p]
        (OUT / f"{p['rcept_no']}.html").write_text(page(p, same_day), encoding="utf-8")
    (OUT / "index.html").write_text(index(pages), encoding="utf-8")
    (DOCS / "sitemap.xml").write_text(sitemap(pages, today.isoformat()), encoding="utf-8")
    STATE.write_text(json.dumps(pages, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(new[:a.limit])} new, {len(pages)} pages total")


if __name__ == "__main__":
    main()
