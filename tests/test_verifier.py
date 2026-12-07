import asyncio
import httpx

from src.verifier import verify_emails


def test_verify_emails_classifies_business_role_disposable_typo_and_invalid():
    def handler(req: httpx.Request) -> httpx.Response:
        name = req.url.params.get("name", "")
        qtype = req.url.params.get("type", "")
        if name == "acme.io" and qtype == "MX":
            return httpx.Response(200, json={"Status": 0, "Answer": [{"data": "10 aspmx.l.google.com."}]})
        if name == "acme.io" and qtype == "TXT":
            return httpx.Response(200, json={"Status": 0, "Answer": [{"data": '"v=spf1 include:_spf.google.com ~all"'}]})
        if name == "_dmarc.acme.io" and qtype == "TXT":
            return httpx.Response(200, json={"Status": 0, "Answer": [{"data": '"v=DMARC1; p=reject;"'}]})
        return httpx.Response(200, json={"Status": 3})

    async def _run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as c:
            return await verify_emails(
                ["jane@acme.io", "sales@acme.io", "x@mailinator.com", "bob@gmial.com", "not-an-email"],
                c,
            )

    rows = {r["email"]: r for r in asyncio.run(_run())}
    assert rows["jane@acme.io"]["status"] == "valid"
    assert rows["jane@acme.io"]["deliverabilityScore"] == 100
    assert rows["jane@acme.io"]["mailProvider"] == "Google Workspace"
    assert rows["jane@acme.io"]["dmarcPolicy"] == "reject"
    assert rows["sales@acme.io"]["status"] == "risky"
    assert rows["sales@acme.io"]["isRoleAccount"] is True
    assert rows["x@mailinator.com"]["status"] == "disposable"
    assert rows["bob@gmial.com"]["suggestedFix"] == "bob@gmail.com"
    assert rows["not-an-email"]["status"] == "invalid"
