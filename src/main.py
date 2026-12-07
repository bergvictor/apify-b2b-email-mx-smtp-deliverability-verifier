"""Apify Actor entry point for B2B Email MX, SPF, DMARC & Deliverability Verifier."""
from __future__ import annotations

import httpx
from apify import Actor

from .verifier import verify_emails


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        emails = [str(e).strip() for e in (inp.get("emails") or []) if str(e).strip()]
        valid_only = bool(inp.get("validOnly", False))
        concurrency = max(1, min(30, int(inp.get("concurrency", 15))))

        if not emails:
            Actor.log.warning("No emails provided in input.")
            return

        limits = httpx.Limits(max_connections=concurrency * 3, max_keepalive_connections=concurrency)
        async with httpx.AsyncClient(timeout=12.0, limits=limits) as client:
            rows = await verify_emails(emails, client, concurrency=concurrency)

        out_rows = [r for r in rows if r["status"] in ("valid", "risky")] if valid_only else rows
        if out_rows:
            await Actor.push_data(out_rows)
            try:
                await Actor.charge(event_name="email-verified", count=len(out_rows))
            except Exception:
                pass

        stats = {
            "total": len(rows),
            "pushed": len(out_rows),
            "valid": sum(1 for r in rows if r["status"] == "valid"),
            "risky": sum(1 for r in rows if r["status"] == "risky"),
            "disposable": sum(1 for r in rows if r["status"] == "disposable"),
            "invalid": sum(1 for r in rows if r["status"] == "invalid"),
        }
        await Actor.set_value("OUTPUT", stats)
