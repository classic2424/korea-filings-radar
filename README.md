# Korea Filings Radar

**Verified, event-level English fields from Korean stock exchange (KRX) filings on DART, not just a list of filings: the contract amount, % of revenue, counterparty and contract item of KOSPI and KOSDAQ supply contracts, and the conversion price and share count before/after each convertible-bond refixing, read from the filing's own tables and checked against them in code.** Hosted remote MCP: no install, no DART key; runs are billed to your Apify account at $0.15 per filing.

Korean listed companies must disclose every large order and every change to their convertible bonds. The filings are in Korean, and the numbers sit inside body tables that the English DART portal does not translate. Korea Filings Radar reads those tables every day and returns clean English JSON, with every number checked against the source.

- **Supply-chain order visibility:** large orders won by Korean semiconductor-equipment, power-grid, defense, shipbuilding and battery suppliers, with order size in KRW and as a share of the supplier's revenue.
- **Convertible-bond (CB) dilution and overhang:** KOSDAQ CB conversion-price refixings, conversions and early redemptions, per bond series.
- **Point-in-time history:** the before/after figures of every correction.

This is raw disclosure data from the companies' own filings, not a forecast or a rating.

---

## Get the data

| What | Where |
| :--- | :--- |
| **Live feed (pay per filing, $0.15)** | [Apify Actor: Korea Stock Market Filings Scraper](https://apify.com/kr-data-labs/korea-stock-market-filings-scraper-kospi-kosdaq-opendart) |
| **Try 10 recent filings (max $1.50)** | [Quick-test task](https://apify.com/kr-data-labs/korea-stock-market-filings-scraper-kospi-kosdaq-opendart/examples/latest-10-korean-filings-quick-test) |
| **AI agents (Claude, Cursor, any MCP client)** | `https://mcp.apify.com/?tools=kr-data-labs/korea-stock-market-filings-scraper-kospi-kosdaq-opendart` ([Glama](https://glama.ai/mcp/connectors/io.github.classic2424/korea-filings-radar), official MCP Registry: `io.github.classic2424/korea-filings-radar`, [LobeHub](https://lobehub.com/mcp/classic2424-korea-filings-radar)) [![Listed on mcpservers.org](https://mcpservers.org/badge.svg)](https://mcpservers.org/servers/classic2424/korea-filings-radar) |
| **Free daily digest** | Telegram: [t.me/korea_filings_radar](https://t.me/korea_filings_radar) (weekdays, after the Korean close) |
| **2020–2026 history** | In preparation. Open an issue to be notified. |
| **Plain-text summary for AI agents** | [`llms.txt`](https://classic2424.github.io/korea-filings-radar/llms.txt) |
| **Samples** | [`samples/sample_records.json`](samples/sample_records.json): one real record per event type |

### Use from an AI agent (MCP)

Server URL (streamable HTTP): `https://mcp.apify.com/?tools=kr-data-labs/korea-stock-market-filings-scraper-kospi-kosdaq-opendart`

There are two ways to authorize. Runs are billed to the Apify account you connect.

- **OAuth (no token in any file):** add the URL alone. On first connection your browser opens so you can sign in to Apify and approve access.
- **Apify API token:** send it as `Authorization: Bearer <APIFY_TOKEN>`. [Create a token](https://console.apify.com/settings/integrations) and keep it out of repositories; it works like a password.

**Claude Code**

```bash
claude mcp add korea-filings "https://mcp.apify.com/?tools=kr-data-labs/korea-stock-market-filings-scraper-kospi-kosdaq-opendart" -t http
```

Then run `/mcp` in Claude Code and sign in to Apify (OAuth).

**Claude Desktop**

- OAuth: add a custom connector with the server URL above. Your browser opens to sign in to Apify.
- Token: `claude_desktop_config.json` accepts only local (command) servers, so this runs Apify's own MCP server locally with `npx` (needs Node.js):

```json
{
  "mcpServers": {
    "korea-filings": {
      "command": "npx",
      "args": ["-y", "@apify/actors-mcp-server", "--tools", "kr-data-labs/korea-stock-market-filings-scraper-kospi-kosdaq-opendart"],
      "env": { "APIFY_TOKEN": "<APIFY_TOKEN>" }
    }
  }
}
```

**Cursor** (`.cursor/mcp.json` in a project, or `~/.cursor/mcp.json` for all projects)

OAuth:

```json
{
  "mcpServers": {
    "korea-filings": {
      "url": "https://mcp.apify.com/?tools=kr-data-labs/korea-stock-market-filings-scraper-kospi-kosdaq-opendart"
    }
  }
}
```

Token:

```json
{
  "mcpServers": {
    "korea-filings": {
      "url": "https://mcp.apify.com/?tools=kr-data-labs/korea-stock-market-filings-scraper-kospi-kosdaq-opendart",
      "headers": { "Authorization": "Bearer <APIFY_TOKEN>" }
    }
  }
}
```

If the project's `.cursor/mcp.json` is committed to git, use the OAuth form or put the token version in `~/.cursor/mcp.json` instead.

The agent can then ask, for example, for this week's Korean semiconductor-equipment orders or for KOSDAQ CB refixings, and it receives the records below.

---

## Event types

| `event_type` | Korean DART filing | Key fields |
| :--- | :--- | :--- |
| `SUPPLY_CONTRACT` | 단일판매·공급계약체결 (single sales / supply contract) | `contract_amount_krw`, `revenue_ratio_pct`, `recent_revenue_krw`, counterparty, contract item, period, confidentiality deferral date |
| `SUPPLY_CONTRACT_TERMINATION` | 단일판매·공급계약해지 (contract termination) | Terminated amount, % of revenue, reason, link to the original contract filing |
| `CB_REFIXING` | 전환가액의조정 (conversion price adjustment) | Per bond series: price and convertible shares before/after |
| `CB_CONVERSION` | 전환청구권행사 (conversion exercised) | Shares issued, % of shares outstanding, unconverted balance per series |
| `CB_EARLY_REDEMPTION` | 전환사채 만기전 사채취득 (CB bought back before maturity) | Face value bought back, amount paid, remaining face value, call/put reason, cancel or resell |

Every record also carries `stock_code` (6-digit KRX ticker), `rcept_no` (DART receipt number), `disclosure_time_kst`, `amendment_details` and `quality_flags`. `disclosure_time_kst` is the receipt time, HH:MM KST (null if not available).

## Sample record

A KOSDAQ semiconductor-equipment maker's order from SK hynix, filed during trading hours:

```json
{
  "rcept_no": "20261112900396",
  "event_type": "SUPPLY_CONTRACT",
  "market": "KOSDAQ",
  "company_name_en": "TES",
  "stock_code": "095610",
  "disclosure_date": "2026-11-12",
  "disclosure_time_kst": "13:40",
  "is_amendment": false,
  "is_confidential": false,
  "dart_viewer_url": "https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261112900396",
  "contract_details": {
    "contract_amount_krw": 48080000000,
    "revenue_ratio_pct": 13.69,
    "recent_revenue_krw": 351115732341,
    "counterparty_en": "SK Hynix",
    "contract_item_en": "Semiconductor manufacturing equipment",
    "contract_start_date": "2026-11-11",
    "contract_end_date": "2027-10-04"
  },
  "amendment_details": null,
  "quality_flags": []
}
```

More in [`samples/sample_records.json`](samples/sample_records.json): a CB refixing, a CB conversion, a CB early redemption and a contract termination.

---

## How the data is checked

- **Source tables only.** The filing's original document is downloaded from OpenDART (Korea's Financial Supervisory Service). The AI model sees only its tables and never browses the web.
- **No invented numbers.** A number that does not literally appear in the filing is returned as `null`.
- **Units converted in code**, not by the model (원 / 천원 / 백만원 / 억원 to whole KRW).
- **Amount ÷ revenue must reproduce the printed ratio.** Unit slips and wrong cells are caught.
- **Company misprints are flagged, not fixed.** When a filing's own figures contradict each other (for example a convertible share count of 6 trillion), the values stay as printed and `quality_flags` says what does not add up. About 1% of records carry a flag.
- **Corrections are linked.** More than half of all supply-contract filings are corrections; `amendment_details` keeps the reason and the before/after values and links each correction to the filing it amends.

## Use cases

- **Sector and supply-chain research:** order flow into Korean suppliers of global chip, power-grid, defense and shipbuilding programs.
- **Event-driven and quant strategies:** order size relative to revenue, filed before or after the 15:30 KST close.
- **CB overhang and dilution risk:** how many shares KOSDAQ convertible bonds can still become, series by series.
- **AI research agents:** structured, citable Korean disclosure data with stable identifiers.

## Keywords

Korea stock market data, KRX, KOSPI, KOSDAQ, DART, OpenDART, Korean disclosure API, Korean company filings in English, supply contract, order backlog, semiconductor equipment, HBM supply chain, power grid, transformers, defense, shipbuilding, convertible bonds, CB refixing, dilution, overhang, event-driven, alternative data, quant, backtesting, MCP, AI agents.

---

Data source: OpenDART, Financial Supervisory Service (Korea). Company names, counterparties and contract items are machine translations; use `stock_code` and `rcept_no` as identifiers. Not investment advice. Questions and data requests: open an issue.
