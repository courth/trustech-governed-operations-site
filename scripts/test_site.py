#!/usr/bin/env python3
"""Deterministic dependency-free checks for the static public site."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ["index.html", "404.html", "styles.css", "app.js", "favicon.svg", "assets/trustech-logo.png", "README.md", "robots.txt"]

class Inspector(HTMLParser):
    def __init__(self):
        super().__init__(); self.tags=[]; self.ids=set(); self.links=[]; self.images=[]; self.meta={}; self.scripts=[]; self.forms=[]
    def handle_starttag(self, tag, attrs):
        d=dict(attrs); self.tags.append(tag)
        if d.get("id"): self.ids.add(d["id"])
        if tag=="a" and d.get("href"): self.links.append(d["href"])
        if tag=="img" and d.get("src"): self.images.append((d["src"], d.get("alt")))
        if tag=="meta" and d.get("name"): self.meta[d["name"]]=d.get("content","")
        if tag=="script" and d.get("src"): self.scripts.append(d["src"])
        if tag=="form": self.forms.append(d)

def fail(message):
    print(f"FAIL: {message}"); return 1

def main():
    errors=0
    for rel in REQUIRED:
        if not (ROOT/rel).is_file(): errors += fail(f"missing {rel}")
    if errors: return errors
    text=(ROOT/"index.html").read_text(encoding="utf-8")
    low=text.lower(); p=Inspector(); p.feed(text)
    for tag in ("header","nav","main","section","footer","h1"):
        if tag not in p.tags: errors += fail(f"missing semantic element <{tag}>")
    for name in ("description","viewport","robots"):
        if not p.meta.get(name): errors += fail(f"missing meta {name}")
    for required_id in ("routes","assessment","offer","governance","acceptance","readiness-form","result"):
        if required_id not in p.ids: errors += fail(f"missing id #{required_id}")
    for href in p.links:
        u=urlparse(href)
        if href.startswith("#") and href[1:] not in p.ids: errors += fail(f"broken fragment {href}")
        elif not u.scheme and not href.startswith("#"):
            target=(ROOT/u.path)
            if u.path and not target.exists(): errors += fail(f"broken local link {href}")
        elif u.scheme and u.netloc not in {"trustechinc.com","www.trustechinc.com"}: errors += fail(f"unapproved external host {u.netloc}")
    for src,alt in p.images:
        if not (ROOT/src).is_file(): errors += fail(f"missing image {src}")
        if alt is None: errors += fail(f"image missing alt {src}")
    claims=["services-backed pilot","synthetic demonstration","no authorized real connector","route a","route b","route c","roadmap","no production write"]
    for claim in claims:
        if claim not in low: errors += fail(f"required public claim absent: {claim}")
    prohibited=[r"production[- ]ready",r"enterprise[- ]grade",r"guaranteed roi",r"certified connector"]
    for pattern in prohibited:
        for m in re.finditer(pattern, low):
            context=low[max(0,m.start()-40):m.end()+40]
            if not any(bound in context for bound in ("no ","not ","without ")): errors += fail(f"unbounded claim: {m.group(0)}")
    banned=["google-analytics","googletagmanager","segment.com","mixpanel","hotjar","clarity.ms"]
    for token in banned:
        if token in low or token in (ROOT/"app.js").read_text().lower(): errors += fail(f"analytics dependency found: {token}")
    if any(s.startswith(("http://","https://","//")) for s in p.scripts): errors += fail("external script found")
    if not p.forms or any(f.get("action") for f in p.forms): errors += fail("assessment form missing or submits externally")
    js=(ROOT/"app.js").read_text(encoding="utf-8")
    for token in ("FormData", "external actions: none", "HOLD", "REVIEW"):
        if token not in js: errors += fail(f"assessment behavior token absent: {token}")
    logo=(ROOT/"assets/trustech-logo.png")
    if logo.stat().st_size < 5000: errors += fail("logo file suspiciously small")
    if errors: print(f"RESULT: {errors} failure(s)")
    else: print(f"RESULT: PASS — {len(REQUIRED)} required files, {len(p.links)} links, {len(p.ids)} IDs, claims and privacy boundaries verified")
    return errors

if __name__ == "__main__": sys.exit(main())
