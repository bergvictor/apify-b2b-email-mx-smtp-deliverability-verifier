"""Zero-proxy async B2B email syntax, typo, disposable, role, MX, SPF & DMARC verifier via DoH."""
from __future__ import annotations

import asyncio
import re

import httpx

EMAIL_RE = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$")
DMARC_P_RE = re.compile(r"\bp=(none|quarantine|reject)\b", re.I)

DOH_ENDPOINTS = (
    "https://cloudflare-dns.com/dns-query",
    "https://dns.google/resolve",
)

TYPO_DOMAINS = {
    "gmial.com": "gmail.com",
    "gmal.com": "gmail.com",
    "gamil.com": "gmail.com",
    "gnail.com": "gmail.com",
    "gmail.co": "gmail.com",
    "gmail.con": "gmail.com",
    "hotmial.com": "hotmail.com",
    "hotmal.com": "hotmail.com",
    "outlok.com": "outlook.com",
    "outllok.com": "outlook.com",
    "yaho.com": "yahoo.com",
    "yahooo.com": "yahoo.com",
    "iclod.com": "icloud.com",
}

FREE_PROVIDERS = {
    "gmail.com", "googlemail.com", "outlook.com", "hotmail.com", "live.com", "msn.com",
    "yahoo.com", "yahoo.co.uk", "ymail.com", "icloud.com", "me.com", "mac.com",
    "aol.com", "proton.me", "protonmail.com", "gmx.com", "gmx.net", "mail.com",
    "zoho.com", "yandex.com", "fastmail.com", "hey.com",
}

DISPOSABLE_DOMAINS = {
    "mailinator.com", "guerrillamail.com", "guerrillamail.org", "sharklasers.com",
    "10minutemail.com", "10minutemail.net", "tempmail.com", "temp-mail.org", "yopmail.com",
    "yopmail.fr", "trashmail.com", "trashmail.net", "throwawaymail.com", "getnada.com",
    "dispostable.com", "maildrop.cc", "mintemail.com", "fakeinbox.com", "mohmal.com",
    "emailondeck.com", "tempail.com", "burnermail.io", "mailnesia.com", "spamgourmet.com",
    "mytemp.email", "getairmail.com", "mailcatch.com", "inboxkitten.com", "mailsac.com",
    "harakirimail.com", "dropmail.me", "moakt.com", "tmail.ws", "crazymailing.com",
}

ROLE_LOCALS = {
    "info", "sales", "support", "help", "admin", "administrator", "billing", "finance",
    "accounts", "accounting", "noreply", "no-reply", "donotreply", "do-not-reply",
    "hello", "hi", "contact", "team", "office", "careers", "jobs", "hr", "recruiting",
    "marketing", "press", "media", "pr", "legal", "privacy", "security", "abuse",
    "postmaster", "webmaster", "hostmaster", "notifications", "alerts", "orders",
    "post", "firmapost", "hei", "hallo", "kontakt", "salg", "faktura", "kundeservice",
    "personvern", "dpo", "dataprotectionofficer", "gdpr", "compliance", "enquiries",
}

MX_PROVIDERS = (
    ("google.com", "Google Workspace"),
    ("googlemail.com", "Google Workspace"),
    ("protection.outlook.com", "Microsoft 365"),
    ("outlook.com", "Microsoft 365"),
    ("pphosted.com", "Proofpoint"),
    ("ppe-hosted.com", "Proofpoint Essentials"),
    ("mimecast.com", "Mimecast"),
    ("barracudanetworks.com", "Barracuda"),
    ("messagelabs.com", "Broadcom Email Security"),
    ("zoho.com", "Zoho Mail"),
    ("zoho.eu", "Zoho Mail"),
    ("protonmail.ch", "Proton Mail"),
    ("messagingengine.com", "Fastmail"),
    ("mx.cloudflare.net", "Cloudflare Email"),
    ("amazonses.com", "Amazon SES"),
    ("mailgun.org", "Mailgun"),
    ("sendgrid.net", "SendGrid"),
    ("secureserver.net", "GoDaddy"),
    ("privateemail.com", "Namecheap Private Email"),
    ("emailsrvr.com", "Rackspace"),
    ("ovh.net", "OVH Mail"),
    ("one.com", "One.com"),
    ("domeneshop.no", "Domeneshop"),
)


def detect_mail_provider(mx_hosts: list[str]) -> str | None:
    joined = " ".join(mx_hosts).lower()
    for needle, label in MX_PROVIDERS:
        if needle in joined:
            return label
    return "Custom / Self-hosted" if mx_hosts else None


async def doh_query(client: httpx.AsyncClient, name: str, qtype: str) -> list[str]:
    headers = {"Accept": "application/dns-json"}
    for ep in DOH_ENDPOINTS:
        try:
            r = await client.get(ep, params={"name": name, "type": qtype}, headers=headers)
            if r.status_code != 200:
                continue
            data = r.json()
            if data.get("Status") not in (0, None):
                return []
            answers = data.get("Answer") or []
            return [str(a.get("data") or "").strip() for a in answers if a.get("data")]
        except Exception:
            continue
    return []


async def inspect_domain_dns(client: httpx.AsyncClient, domain: str) -> dict:
    mx_raw, txt_raw, dmarc_raw = await asyncio.gather(
        doh_query(client, domain, "MX"),
        doh_query(client, domain, "TXT"),
        doh_query(client, f"_dmarc.{domain}", "TXT"),
    )

    mx_pairs: list[tuple[int, str]] = []
    for entry in mx_raw:
        parts = entry.split()
        if len(parts) >= 2 and parts[0].isdigit():
            host = parts[1].rstrip(".").lower()
            if host and host != ".":
                mx_pairs.append((int(parts[0]), host))
        elif entry.rstrip("."):
            mx_pairs.append((10, entry.rstrip(".").lower()))
    mx_pairs.sort(key=lambda x: x[0])
    mx_hosts = [h for _, h in mx_pairs]

    # RFC 5321 fallback: domain with A record but no MX can still accept mail (rare/risky)
    a_fallback = False
    if not mx_hosts:
        a_recs = await doh_query(client, domain, "A")
        a_fallback = bool(a_recs)

    txt_clean = [t.strip('"').replace('" "', "") for t in txt_raw]
    has_spf = any("v=spf1" in t.lower() for t in txt_clean)

    dmarc_clean = [t.strip('"').replace('" "', "") for t in dmarc_raw]
    dmarc_rec = next((t for t in dmarc_clean if "v=dmarc1" in t.lower()), None)
    has_dmarc = dmarc_rec is not None
    dmarc_policy = None
    if dmarc_rec:
        m = DMARC_P_RE.search(dmarc_rec)
        dmarc_policy = m.group(1).lower() if m else None

    return {
        "mxValid": bool(mx_hosts) or a_fallback,
        "mxRecords": mx_hosts[:8],
        "hasMx": bool(mx_hosts),
        "aFallback": a_fallback,
        "mailProvider": detect_mail_provider(mx_hosts),
        "hasSpf": has_spf,
        "hasDmarc": has_dmarc,
        "dmarcPolicy": dmarc_policy,
    }


def score_email(email: str, domain: str, local: str, dns: dict, *, is_free: bool, is_role: bool, is_disp: bool, suggested: str | None) -> dict:
    flags: list[str] = []
    if suggested:
        flags.append("common_domain_typo")
    if is_disp:
        flags.append("disposable_domain")
    if not dns["mxValid"]:
        flags.append("no_mx_or_a_record")
    elif dns["aFallback"]:
        flags.append("no_mx_a_record_only")
    if is_role:
        flags.append("role_based_address")
    if is_free:
        flags.append("free_email_provider")
    if not dns["hasSpf"]:
        flags.append("missing_spf")
    if not dns["hasDmarc"]:
        flags.append("missing_dmarc")
    if dns["mailProvider"] in ("Proofpoint", "Mimecast", "Barracuda"):
        flags.append("enterprise_security_gateway")

    if is_disp:
        status, score = "disposable", 5
    elif not dns["mxValid"] or suggested:
        status, score = "invalid", 0
    else:
        score = 65
        if dns["hasMx"]:
            score += 15
        if dns["hasSpf"]:
            score += 10
        if dns["hasDmarc"]:
            score += 10
        if is_role:
            score -= 15
        if dns["aFallback"]:
            score -= 25
        score = max(0, min(100, score))
        status = "valid" if (score >= 70 and not is_role) else "risky"

    return {
        "email": email,
        "domain": domain,
        "status": status,
        "deliverabilityScore": score,
        "mailProvider": dns["mailProvider"],
        "mxValid": dns["mxValid"],
        "mxRecords": dns["mxRecords"],
        "hasSpf": dns["hasSpf"],
        "hasDmarc": dns["hasDmarc"],
        "dmarcPolicy": dns["dmarcPolicy"],
        "isBusinessEmail": (not is_free) and (not is_disp) and dns["mxValid"],
        "isFreeProvider": is_free,
        "isRoleAccount": is_role,
        "isDisposable": is_disp,
        "suggestedFix": suggested,
        "riskFlags": flags,
    }


async def verify_emails(emails: list[str], client: httpx.AsyncClient, *, concurrency: int = 15) -> list[dict]:
    # Deduplicate while preserving input order
    cleaned: list[str] = []
    seen: set[str] = set()
    for raw in emails:
        e = str(raw).strip().lower()
        if e and e not in seen:
            seen.add(e)
            cleaned.append(e)

    # Identify unique valid-syntax domains for batched cached DNS resolution
    domains_needed: set[str] = set()
    parsed: list[tuple[str, str | None, str | None]] = []
    for e in cleaned:
        if EMAIL_RE.match(e):
            local, domain = e.rsplit("@", 1)
            parsed.append((e, local, domain))
            if domain not in DISPOSABLE_DOMAINS and domain not in TYPO_DOMAINS:
                domains_needed.add(domain)
        else:
            parsed.append((e, None, None))

    sem = asyncio.Semaphore(max(1, concurrency))
    dns_cache: dict[str, dict] = {}

    async def _lookup(dom: str) -> None:
        async with sem:
            dns_cache[dom] = await inspect_domain_dns(client, dom)

    if domains_needed:
        await asyncio.gather(*(_lookup(d) for d in domains_needed))

    empty_dns = {
        "mxValid": False, "mxRecords": [], "hasMx": False, "aFallback": False,
        "mailProvider": None, "hasSpf": False, "hasDmarc": False, "dmarcPolicy": None,
    }

    rows: list[dict] = []
    for email, local, domain in parsed:
        if local is None or domain is None:
            rows.append({
                "email": email, "domain": "", "status": "invalid", "deliverabilityScore": 0,
                "mailProvider": None, "mxValid": False, "mxRecords": [], "hasSpf": False,
                "hasDmarc": False, "dmarcPolicy": None, "isBusinessEmail": False,
                "isFreeProvider": False, "isRoleAccount": False, "isDisposable": False,
                "suggestedFix": None, "riskFlags": ["invalid_syntax"],
            })
            continue

        suggested = f"{local}@{TYPO_DOMAINS[domain]}" if domain in TYPO_DOMAINS else None
        is_disp = domain in DISPOSABLE_DOMAINS
        is_free = domain in FREE_PROVIDERS
        is_role = local.split("+", 1)[0] in ROLE_LOCALS
        dns = dns_cache.get(domain, empty_dns)
        rows.append(score_email(email, domain, local, dns, is_free=is_free, is_role=is_role, is_disp=is_disp, suggested=suggested))

    return rows
