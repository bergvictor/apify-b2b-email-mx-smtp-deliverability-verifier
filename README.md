# B2B Email Verifier: MX, SPF, DMARC, Provider & Disposable Check (n8n / Clay / MCP)

[![Watch 45s Live Demo on YouTube](https://img.youtube.com/vi/4eS5W2towug/maxresdefault.jpg)](https://youtu.be/4eS5W2towug)
> **Watch the live walkthrough:** [B2B Email MX, SPF, DMARC & Gateway Verifier API ($3/1k | n8n + Clay + MCP Demo)](https://youtu.be/4eS5W2towug)

> **Try 1 email check free in your browser (100% browser DoH, zero signup):** https://vimplement-tools.pages.dev/email-mx-checker/

Ultra-fast, zero-proxy **B2B email deliverability and domain hygiene verifier** built for cold email pipelines, CRM cleanup, **n8n / Make / Clay workflows**, and **Model Context Protocol (MCP)** AI sales agents. Clean 1,000 leads in seconds for **`$3.00` flat** (no monthly subscription).

## What it checks per email
- **Live MX Record Verification** — Validates active mail exchangers over DNS-over-HTTPS (with automatic domain caching so 100 contacts at the same company make only 1 lookup).
- **Mail Provider & Enterprise Security Gateway Detection** — Identifies **Google Workspace**, **Microsoft 365**, **Proofpoint**, **Mimecast**, **Barracuda**, **Cloudflare**, **Zoho**, **Proton Mail**, and **Fastmail** so outbound agents can route safely around strict enterprise gateways.
- **SPF & DMARC Domain Hygiene** — Checks live `v=spf1` and `_dmarc` (`reject` / `quarantine` / `none`) records.
- **Lead Quality Signals** — Flags **disposable/burner domains**, **role-based addresses** (`info@`, `sales@`, `noreply@`), **free providers**, and **common domain typos** (`gmial.com` -> `gmail.com`) with an instant `suggestedFix`.
- **Actionable Score (`0–100`) & Status** — Clean `valid`, `risky`, `disposable`, or `invalid` verdict ready for automated filtering.

## Example Input
```json
{
  "emails": [
    "alex.morgan@stripe.com",
    "info@shopify.com",
    "test@mailinator.com",
    "hello@gmial.com"
  ],
  "validOnly": false
}
```

## Example Output Item
```json
{
  "email": "alex.morgan@stripe.com",
  "domain": "stripe.com",
  "status": "valid",
  "deliverabilityScore": 100,
  "mailProvider": "Google Workspace",
  "mxValid": true,
  "mxRecords": ["aspmx.l.google.com", "alt1.aspmx.l.google.com"],
  "hasSpf": true,
  "hasDmarc": true,
  "dmarcPolicy": "reject",
  "isBusinessEmail": true,
  "isFreeProvider": false,
  "isRoleAccount": false,
  "isDisposable": false,
  "suggestedFix": null,
  "riskFlags": []
}
```

## Quickstart: n8n / Make HTTP Request Node
```json
POST https://api.apify.com/v2/acts/vimplement~b2b-email-mx-smtp-deliverability-verifier/run-sync-get-dataset-items?token=YOUR_APIFY_TOKEN
Content-Type: application/json

{
  "emails": ["founder@company.com", "sales@company.com"],
  "validOnly": true
}
```

## Quickstart: AI Agents (Apify MCP Server)
- Server URL: `https://mcp.apify.com/?actors=vimplement/b2b-email-mx-smtp-deliverability-verifier`

## Fair Pay-Per-Event Pricing
- **`$0.003` per verified email** (`$3.00` per 1,000 emails)
- **`$0.001` Actor start fee**

## Official Global MCP Registry & Interactive Setup Hubs

Connect this Actor alongside all **22 Zero-Proxy Apify APIs** in seconds:

- **Official Global MCP Registry:** [`io.github.bergvictor/vimplement-mcp-toolkit`](https://registry.modelcontextprotocol.io/v0/servers?search=vimplement) — live listing in the official Model Context Protocol Registry.
- **Interactive MCP Config Generator:** [vimplement-tools.pages.dev/mcp-server/](https://vimplement-tools.pages.dev/mcp-server/) — 1-click copy configs for Claude Desktop, Cursor, VS Code, Windsurf, and n8n.
- **21 Free Importable n8n Workflows:** [vimplement-tools.pages.dev/n8n-templates/](https://vimplement-tools.pages.dev/n8n-templates/) — 1-click copy or download ready-to-import JSON templates (also on [GitHub](https://github.com/bergvictor/vimplement-mcp-toolkit)).
- **20 Free Live Browser Tools:** [vimplement-tools.pages.dev](https://vimplement-tools.pages.dev) — zero-signup browser tools including our [Live Email MX/SPF/DMARC Checker](https://vimplement-tools.pages.dev/email-mx-checker/).
- **Done-For-You 48h Pipeline Setup (`$299` flat):** [Book a custom Slack / HubSpot / Clay / n8n setup](https://vimplement-tools.pages.dev/dfy-setup/) — live in 48 hours, fixed price, no retainers.

## More Fast Zero-Proxy APIs by vimplement (22 Total)
- [Website Contact, Ad Pixel & Tech Stack Enricher](https://apify.com/vimplement/website-contact-pixel-tech-enricher) — Scrape company emails first, then verify them here!
- [Website & Docs to LLM Markdown RAG Crawler](https://apify.com/vimplement/website-to-llm-markdown-rag-crawler) — Clean `llms.txt` & sitemap RAG Markdown (`$2/1k`).
- [Shopify Store Product, Price, Discount & Stock Scraper](https://apify.com/vimplement/shopify-store-product-catalog-monitor) — Fast DTC price & inventory monitor (`$1/1k`).
- [PDF & Document to Markdown](https://apify.com/vimplement/document-to-markdown) — OCR + clean document conversion.
- [Career Site Job Scraper](https://apify.com/vimplement/career-site-jobs) — Direct ATS career page job extractor.
- [AI Search (GEO) & llms.txt Readiness Auditor](https://apify.com/vimplement/ai-search-geo-llms-txt-readiness-auditor) — Audit `robots.txt` AI bots (`GPTBot`, `ClaudeBot`, `PerplexityBot`), `/llms.txt`, `sitemap.xml`, Schema.org & 0–100 GEO score (`$5/1k`).
- [Podcast Host Email, RSS Feed & Episode Scraper](https://apify.com/vimplement/podcast-rss-host-email-episode-scraper) — Zero-proxy Apple Podcasts & RSS host `<itunes:email>`, active status, sponsors, MP3 & transcripts (`$5/1k`).
- [Browse all 22 Zero-Proxy Apify APIs](https://apify.com/vimplement) — B2B enrichment, ATS jobs, PDF/OCR Markdown, SEC Form 13F/4/D, USASpending, SAM.gov, Federal Register, OpenFDA, EU TED & ClinicalTrials.
