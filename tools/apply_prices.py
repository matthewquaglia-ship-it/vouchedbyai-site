"""Write the server's price list (prices.json) into the site's pages.

Run by .github/workflows/prices.yml. Prices end up as plain text in the HTML, so
Google and AI assistants read them without running any script.

Markers it fills:
  <!-- prices:banner -->...<!-- /prices:banner -->        sale banner at the top
  <!-- prices:salenote -->...<!-- /prices:salenote -->    "can't combine" line under the plans
  <div class="price sm" data-price="snapshot">...</div>   tile price (sale: crossed out + saving)
  <a ... data-buy="snapshot" href="...">                  Buy button -> current checkout link
  <span data-text="tiers.track.monthly">...</span>        any single value from prices.json
"""
from __future__ import annotations

import html
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["index.html", "dentists.html"]


def nice_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%B %Y}"


def lookup(p: dict, path: str) -> str:
    value = p
    for key in path.split("."):
        value = value[key]
    return str(value)


def tile(p: dict, tiers: list[str]) -> str:
    sale = p["sale"]
    if len(tiers) == 1:
        t = p["tiers"][tiers[0]]
        if not t["on_sale"]:
            return f'{t["today"]} <small>one-off</small>'
        return (f'<del><span class="vh">Normally </span>{t["today_regular"]}</del> '
                f'<span class="vh">Now </span>{t["today"]} <small>one-off</small>'
                f'<span class="save">{sale["percent"]}% off, save {t["save"]}</span>')
    plans = [p["tiers"][x] for x in tiers]
    low = min(plans, key=lambda t: t["monthly_cents"])
    out = f'from {low["monthly"]} <small>a month</small>'
    sale_plans = [t for t in plans if t["on_sale"]]
    if sale_plans:
        saves = ", ".join(f'{t["save"]} on {html.escape(t["name"])}' for t in sale_plans)
        months = sale_plans[0]["months_up_front"]
        out += (f'<span class="save">{sale["percent"]}% off your first {months} months: '
                f'save {saves}</span>')
    return out


def banner(p: dict) -> str:
    sale = p["sale"]
    if not sale["on"]:
        return ""
    until = f' until {nice_date(sale["ends"])}' if sale.get("ends") else ""
    return (f'\n<aside class="salebar" aria-label="{html.escape(sale["label"])}"><p>'
            f'<b>{html.escape(sale["label"])}:</b> {sale["percent"]}% off every paid plan{until}. '
            f'<a href="#pricing">See prices</a></p></aside>\n')


def salenote(p: dict) -> str:
    if not p["sale"]["on"]:
        return ""
    return (" Sale prices can't be combined with an upgrade code. On monthly plans the sale "
            "covers the first 3 months; after that the normal monthly price applies.")


def fill(block: str, content: str, text: str) -> str:
    return re.sub(rf"(<!-- prices:{block} -->).*?(<!-- /prices:{block} -->)",
                  lambda m: m.group(1) + content + m.group(2), text, flags=re.S)


def apply(p: dict, text: str) -> str:
    text = fill("banner", banner(p), text)
    text = fill("salenote", salenote(p), text)
    text = re.sub(r'(<div class="price sm" data-price="([a-z,]+)">).*?(</div>)',
                  lambda m: m.group(1) + tile(p, m.group(2).split(",")) + m.group(3), text,
                  flags=re.S)
    text = re.sub(r'(<a [^>]*data-buy="([a-z]+)" href=")[^"]*(")',
                  lambda m: m.group(1) + html.escape(p["tiers"][m.group(2)]["checkout_url"])
                  + m.group(3), text)
    text = re.sub(r'(<span data-text="([a-z_.]+)">)[^<]*(</span>)',
                  lambda m: m.group(1) + html.escape(lookup(p, m.group(2))) + m.group(3), text)
    return text


def main(prices_path: str = "prices.json") -> int:
    p = json.loads((ROOT / prices_path).read_text(encoding="utf-8"))
    for k in ("snapshot", "full", "track", "guide"):
        url = p["tiers"][k]["checkout_url"]
        if not url.startswith("https://buy.stripe.com/"):
            raise SystemExit(f"refusing odd checkout link for {k}: {url}")
    changed = []
    for page in PAGES:
        path = ROOT / page
        old = path.read_text(encoding="utf-8")
        new = apply(p, old)
        if new != old:
            path.write_text(new, encoding="utf-8")
            changed.append(page)
    js = ROOT / "site.js"
    old = js.read_text(encoding="utf-8")
    new = re.sub(r"(const AUDIT_CHECKOUT = ')[^']*(')",
                 lambda m: m.group(1) + p["tiers"]["snapshot"]["checkout_url"] + m.group(2), old)
    if new != old:
        js.write_text(new, encoding="utf-8")
        changed.append("site.js")
    print("updated: " + (", ".join(changed) or "nothing"))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
