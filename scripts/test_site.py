#!/usr/bin/env python3
"""Deterministic dependency-free launch checks for the static public site."""
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "https://courth.github.io/trustech-governed-operations-site/"
SOCIAL_URL = BASE_URL + "assets/social-preview.png"
REQUIRED = [
    "index.html", "404.html", "legal.html", "styles.css", "app.js",
    "favicon.svg", "assets/trustech-logo.png", "assets/social-preview.png",
    "README.md", "start.html", "agent-launch-readiness.html", "buyer-evaluation.html", "buyer-conversation.html", "discovery-scope.html", "enterprise-scope.html", "pilot-measurement.html", "sample-decision-packet.html", "robots.txt", "sitemap.xml", ".well-known/security.txt",
    ".github/workflows/site-ci.yml", "scripts/smoke_site.py", "scripts/verify_live_site.py",
]

class Inspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags=[]; self.ids=set(); self.links=[]; self.images=[]
        self.meta={}; self.properties={}; self.scripts=[]; self.forms=[]; self.link_rels={}
    def handle_starttag(self, tag, attrs):
        d=dict(attrs); self.tags.append(tag)
        if d.get("id"): self.ids.add(d["id"])
        if tag=="a" and d.get("href"): self.links.append(d["href"])
        if tag=="img" and d.get("src"): self.images.append((d["src"], d.get("alt")))
        if tag=="meta" and d.get("name"): self.meta[d["name"]]=d.get("content","")
        if tag=="meta" and d.get("property"): self.properties[d["property"]]=d.get("content","")
        if tag=="link" and d.get("rel") and d.get("href"):
            for rel in d["rel"].split(): self.link_rels[rel]=d["href"]
        if tag=="script" and d.get("src"): self.scripts.append(d["src"])
        if tag=="form": self.forms.append(d)

def fail(message):
    print(f"FAIL: {message}"); return 1

def png_size(path):
    with path.open("rb") as f:
        if f.read(8) != b"\x89PNG\r\n\x1a\n": return None
        length = struct.unpack(">I", f.read(4))[0]
        if f.read(4) != b"IHDR" or length < 8: return None
        return struct.unpack(">II", f.read(8))

def local_target(page, ref):
    path=urlparse(ref).path
    if not path: return page
    if path.startswith("/"):
        prefix="/trustech-governed-operations-site/"
        if not path.startswith(prefix): return None
        path=path[len(prefix):]
    return ROOT/path

def inspect_local_refs(page, parser):
    errors=0
    refs=parser.links + parser.scripts + [src for src,_ in parser.images] + list(parser.link_rels.values())
    for ref in refs:
        u=urlparse(ref)
        if ref.startswith("#"):
            if ref[1:] not in parser.ids: errors += fail(f"broken fragment {ref} in {page.name}")
        elif not u.scheme and not ref.startswith(("#", "mailto:")):
            target=local_target(page, ref)
            if target is not None and u.path and not target.exists(): errors += fail(f"broken local reference {ref} in {page.name}")
    return errors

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
    expected_meta={
        "twitter:card":"summary_large_image", "twitter:title":"Trustech Governed Operations",
        "twitter:description":"Governed deployment-readiness evidence before a change.",
        "twitter:image":SOCIAL_URL, "twitter:image:alt":"Trustech Governed Operations — evidence before action",
    }
    for name,value in expected_meta.items():
        if p.meta.get(name)!=value: errors += fail(f"missing or incorrect meta {name}")
    expected_props={
        "og:title":"Trustech Governed Operations", "og:description":"Governed deployment-readiness evidence before a change.",
        "og:type":"website", "og:url":BASE_URL, "og:site_name":"Trustech Governed Operations",
        "og:image":SOCIAL_URL, "og:image:secure_url":SOCIAL_URL,
        "og:image:type":"image/png", "og:image:width":"1200", "og:image:height":"630",
        "og:image:alt":"Trustech Governed Operations — evidence before action",
    }
    for name,value in expected_props.items():
        if p.properties.get(name)!=value: errors += fail(f"missing or incorrect property {name}")
    if p.link_rels.get("canonical") != BASE_URL: errors += fail("canonical URL missing or incorrect")
    for required_id in ("routes","assessment","offer","packages","governance","acceptance","readiness-form","result"):
        if required_id not in p.ids: errors += fail(f"missing id #{required_id}")
    errors += inspect_local_refs(ROOT/"index.html", p)
    for href in p.links:
        u=urlparse(href)
        if u.scheme in {"http","https"} and u.netloc not in {"trustechinc.com","www.trustechinc.com"}:
            errors += fail(f"unapproved external host {u.netloc}")
    for src,alt in p.images:
        if alt is None: errors += fail(f"image missing alt {src}")

    legal_text=(ROOT/"legal.html").read_text(encoding="utf-8")
    legal=Inspector(); legal.feed(legal_text)
    errors += inspect_local_refs(ROOT/"legal.html", legal)
    for phrase in ("private pilot", "privacy", "terms", "no cookies", "client-created"):
        if phrase not in legal_text.lower(): errors += fail(f"legal disclosure missing: {phrase}")
    if "legal.html" not in [urlparse(h).path for h in p.links]: errors += fail("home page does not link to legal disclosure")

    start_text=(ROOT/"start.html").read_text(encoding="utf-8")
    start=Inspector(); start.feed(start_text)
    errors += inspect_local_refs(ROOT/"start.html", start)
    for phrase in ("start with one deployment decision", "fixed-scope paid discovery", "forward-deployed enterprise engineering", "named budget owner", "named acceptor", "client-created read-only export", "approved channel", "do not include", "no online charge"):
        if phrase not in start_text.lower(): errors += fail(f"start page missing: {phrase}")
    if start.forms: errors += fail("start page must not submit data")
    for target in ("buyer-evaluation.html", "discovery-scope.html", "enterprise-scope.html", "buyer-conversation.html"):
        if target not in [urlparse(h).path for h in start.links]: errors += fail(f"start page lacks {target}")
    if "start.html" not in [urlparse(h).path for h in p.links]: errors += fail("home page does not link to start page")

    launch_text=(ROOT/"agent-launch-readiness.html").read_text(encoding="utf-8")
    launch=Inspector(); launch.feed(launch_text)
    errors += inspect_local_refs(ROOT/"agent-launch-readiness.html", launch)
    for phrase in ("ai agent launch-readiness discovery", "one agent workflow", "one launch decision", "launch-definition brief", "evidence inventory", "gap and risk register", "hold or review packet", "closeout record", "observe and prepare only", "$7,500–$15,000", "unvalidated price hypothesis", "not a quote or contract", "do not include"):
        if phrase not in launch_text.lower(): errors += fail(f"agent launch-readiness page missing: {phrase}")
    if launch.forms: errors += fail("agent launch-readiness page must not submit data")
    if "agent-launch-readiness.html" not in [urlparse(h).path for h in p.links]: errors += fail("home page does not link to agent launch-readiness page")
    if "buyer-evaluation.html" not in [urlparse(h).path for h in launch.links]: errors += fail("agent launch-readiness page does not advance to buyer evaluation")
    structured_match=re.search(r'<script type="application/ld\+json">(.*?)</script>', launch_text, re.S)
    if not structured_match:
        errors += fail("agent launch-readiness page lacks JSON-LD service metadata")
    else:
        try:
            structured=json.loads(structured_match.group(1))
            expected_structured={
                "@context":"https://schema.org", "@type":"Service",
                "name":"AI agent launch-readiness discovery",
                "url":BASE_URL+"agent-launch-readiness.html",
                "provider":{"@type":"Organization","name":"Trustech, Inc.","url":"https://trustechinc.com/"},
                "serviceType":"AI agent launch-readiness discovery",
                "audience":{"@type":"BusinessAudience","audienceType":"Platform engineering, AI platform, release governance, and security leaders"},
                "offers":{"@type":"Offer","description":"Unvalidated fixed-fee hypothesis of $7,500–$15,000; final fees and terms require a signed agreement.","url":BASE_URL+"buyer-evaluation.html"},
            }
            for key,value in expected_structured.items():
                if structured.get(key)!=value: errors += fail(f"agent launch-readiness structured metadata mismatch: {key}")
        except json.JSONDecodeError:
            errors += fail("agent launch-readiness JSON-LD is invalid JSON")

    buyer_text=(ROOT/"buyer-evaluation.html").read_text(encoding="utf-8")
    buyer=Inspector(); buyer.feed(buyer_text)
    errors += inspect_local_refs(ROOT/"buyer-evaluation.html", buyer)
    for phrase in ("buyer evaluation worksheet", "named business problem", "budget owner", "security path", "acceptance owner", "stop condition", "do not include", "unvalidated hypothesis"):
        if phrase not in buyer_text.lower(): errors += fail(f"buyer worksheet missing: {phrase}")
    if buyer.forms: errors += fail("buyer worksheet must not submit data")
    if "buyer-evaluation.html" not in [urlparse(h).path for h in p.links]: errors += fail("home page does not link to buyer worksheet")

    conversation_text=(ROOT/"buyer-conversation.html").read_text(encoding="utf-8")
    conversation=Inspector(); conversation.feed(conversation_text)
    errors += inspect_local_refs(ROOT/"buyer-conversation.html", conversation)
    for phrase in ("buyer conversation record", "named decision", "current alternative", "reason not to use the current alternative", "switching threshold", "budget range", "price hypothesis response", "$7,500–$15,000", "security path", "acceptance threshold", "buyer-authored", "accept", "defer", "reject", "do not include"):
        if phrase not in conversation_text.lower(): errors += fail(f"buyer conversation record missing: {phrase}")
    if conversation.forms: errors += fail("buyer conversation record must not submit data")
    if "buyer-conversation.html" not in [urlparse(h).path for h in p.links]: errors += fail("home page does not link to buyer conversation record")
    if "buyer-conversation.html" not in [urlparse(h).path for h in buyer.links]: errors += fail("buyer worksheet does not advance to buyer conversation record")

    scope_text=(ROOT/"discovery-scope.html").read_text(encoding="utf-8")
    scope=Inspector(); scope.feed(scope_text)
    errors += inspect_local_refs(ROOT/"discovery-scope.html", scope)
    for phrase in ("fixed-scope discovery brief", "one named deployment decision", "client-created read-only export", "acceptance record", "out of scope", "buyer responsibilities", "cancellation", "refund", "not a quote or contract", "pricing remains an unvalidated hypothesis", "do not include"):
        if phrase not in scope_text.lower(): errors += fail(f"discovery scope brief missing: {phrase}")
    if scope.forms: errors += fail("discovery scope brief must not submit data")
    if "discovery-scope.html" not in [urlparse(h).path for h in p.links]: errors += fail("home page does not link to discovery scope brief")
    if "mailto:info@trustechinc.com?subject=Trustech%20Governed%20Operations%20discovery%20request" not in scope.links: errors += fail("discovery scope brief lacks approved contact path")

    enterprise_text=(ROOT/"enterprise-scope.html").read_text(encoding="utf-8")
    enterprise=Inspector(); enterprise.feed(enterprise_text)
    errors += inspect_local_refs(ROOT/"enterprise-scope.html", enterprise)
    for phrase in ("forward-deployed engineering scope brief", "one named workflow", "named sponsor", "system owner", "security owner", "acceptance owner", "observe and prepare", "commit or emit", "client-approved environment", "support window", "exit and handoff", "not a quote or contract", "pricing remains an unvalidated hypothesis", "do not include"):
        if phrase not in enterprise_text.lower(): errors += fail(f"enterprise scope brief missing: {phrase}")
    if enterprise.forms: errors += fail("enterprise scope brief must not submit data")
    if "enterprise-scope.html" not in [urlparse(h).path for h in p.links]: errors += fail("home page does not link to enterprise scope brief")
    if "mailto:info@trustechinc.com?subject=Trustech%20forward-deployed%20engineering%20scope%20request" not in enterprise.links: errors += fail("enterprise scope brief lacks approved contact path")

    measurement_text=(ROOT/"pilot-measurement.html").read_text(encoding="utf-8")
    measurement=Inspector(); measurement.feed(measurement_text)
    errors += inspect_local_refs(ROOT/"pilot-measurement.html", measurement)
    for phrase in ("pilot measurement worksheet", "baseline window", "acceptance threshold", "reviewer effort", "delivery economics", "recorded decision", "stop condition", "do not include"):
        if phrase not in measurement_text.lower(): errors += fail(f"pilot measurement worksheet missing: {phrase}")
    if measurement.forms: errors += fail("pilot measurement worksheet must not submit data")
    if "pilot-measurement.html" not in [urlparse(h).path for h in p.links]: errors += fail("home page does not link to pilot measurement worksheet")
    if "pilot-measurement.html" not in [urlparse(h).path for h in buyer.links]: errors += fail("buyer worksheet does not advance to pilot measurement worksheet")

    sample_text=(ROOT/"sample-decision-packet.html").read_text(encoding="utf-8")
    sample=Inspector(); sample.feed(sample_text)
    errors += inspect_local_refs(ROOT/"sample-decision-packet.html", sample)
    for phrase in ("synthetic worked example", "source revision", "hold", "missing evidence", "named acceptor", "external actions", "not buyer evidence", "not a production-readiness certificate"):
        if phrase not in sample_text.lower(): errors += fail(f"sample decision packet missing: {phrase}")
    if sample.forms: errors += fail("sample decision packet must not submit data")
    if "sample-decision-packet.html" not in [urlparse(h).path for h in p.links]: errors += fail("home page does not link to sample decision packet")

    discovery_contact = "mailto:info@trustechinc.com?subject=Trustech%20Governed%20Operations%20discovery%20request"
    if discovery_contact not in buyer.links:
        errors += fail("buyer worksheet lacks the approved fixed-scope discovery contact path")
    if any(urlparse(h).netloc in {"trustechinc.com", "www.trustechinc.com"} and urlparse(h).path.startswith("/contact") for h in buyer.links):
        errors += fail("buyer worksheet must not route qualification notes through the public contact form")
    if "request an approved channel before sharing any worksheet details" not in buyer_text.lower():
        errors += fail("buyer worksheet lacks approved-channel guidance")

    if discovery_contact not in p.links: errors += fail("home page lacks the approved fixed-scope discovery contact path")
    if "complete the buyer evaluation worksheet before contacting trustech" not in low:
        errors += fail("discovery contact path lacks qualification guidance")
    if "do not include credentials, secrets, personnel data, or client exports" not in low:
        errors += fail("discovery contact path lacks data-safety guidance")

    claims=["services-backed pilot","synthetic demonstration","no authorized real connector","route a","route b","route c","roadmap","no production write","fixed-scope paid discovery","forward-deployed enterprise engineering","refund or cancellation","named acceptor","pricing remains an unvalidated hypothesis"]
    for claim in claims:
        if claim not in low: errors += fail(f"required public claim absent: {claim}")
    prohibited=[r"production[- ]ready",r"enterprise[- ]grade",r"guaranteed roi",r"certified connector"]
    for pattern in prohibited:
        for m in re.finditer(pattern, low):
            context=low[max(0,m.start()-40):m.end()+40]
            if not any(bound in context for bound in ("no ","not ","without ")): errors += fail(f"unbounded claim: {m.group(0)}")
    normalized_css=(ROOT/"styles.css").read_text().replace(" ", "").replace("\n", "")
    if "section[id]{scroll-margin-top:" not in normalized_css: errors += fail("anchor targets lack sticky-header offset")
    if ":focus-visible{" not in normalized_css: errors += fail("keyboard focus indicator contract missing")
    if "@media(forced-colors:active)" not in normalized_css: errors += fail("forced-colors accessibility contract missing")
    if "@media(prefers-reduced-motion:reduce)" not in normalized_css: errors += fail("reduced-motion accessibility contract missing")
    if "scroll-behavior:auto" not in normalized_css: errors += fail("reduced-motion contract must disable smooth scrolling")
    if 'id="result" class="result-panel" tabindex="-1"' not in (ROOT/"index.html").read_text(encoding="utf-8"):
        errors += fail("synthetic result panel must accept programmatic focus")
    banned=["google-analytics","googletagmanager","segment.com","mixpanel","hotjar","clarity.ms"]
    for token in banned:
        if token in low or token in (ROOT/"app.js").read_text().lower(): errors += fail(f"analytics dependency found: {token}")
    if any(s.startswith(("http://","https://","//")) for s in p.scripts): errors += fail("external script found")
    if not p.forms or any(f.get("action") for f in p.forms): errors += fail("assessment form missing or submits externally")
    js=(ROOT/"app.js").read_text(encoding="utf-8")
    for token in ("FormData", "external actions: none", "HOLD", "REVIEW"):
        if token not in js: errors += fail(f"assessment behavior token absent: {token}")

    if png_size(ROOT/"assets/social-preview.png") != (1200,630): errors += fail("social preview must be a 1200x630 PNG")
    if (ROOT/"assets/trustech-logo.png").stat().st_size < 5000: errors += fail("logo file suspiciously small")

    sitemap=ET.parse(ROOT/"sitemap.xml").getroot()
    ns={"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls=[e.text for e in sitemap.findall("s:url/s:loc",ns)]
    if urls != [BASE_URL, BASE_URL+"start.html", BASE_URL+"agent-launch-readiness.html", BASE_URL+"buyer-evaluation.html", BASE_URL+"buyer-conversation.html", BASE_URL+"discovery-scope.html", BASE_URL+"enterprise-scope.html", BASE_URL+"pilot-measurement.html", BASE_URL+"sample-decision-packet.html", BASE_URL+"legal.html"]: errors += fail(f"sitemap URLs incorrect: {urls}")
    robots=(ROOT/"robots.txt").read_text(encoding="utf-8")
    if f"Sitemap: {BASE_URL}sitemap.xml" not in robots: errors += fail("robots.txt missing absolute sitemap URL")

    security=(ROOT/".well-known/security.txt").read_text(encoding="utf-8")
    for field in ("Contact:","Expires:","Canonical:","Policy:"):
        if field not in security: errors += fail(f"security.txt missing {field}")
    if f"Canonical: {BASE_URL}.well-known/security.txt" not in security: errors += fail("security.txt canonical URL incorrect")
    m=re.search(r"^Expires:\s*(\S+)", security, re.M)
    try:
        expiry=datetime.fromisoformat(m.group(1).replace("Z","+00:00")) if m else None
        if not expiry or expiry <= datetime.now(timezone.utc): errors += fail("security.txt Expires is not in the future")
    except ValueError: errors += fail("security.txt Expires is invalid")

    workflow=(ROOT/".github/workflows/site-ci.yml").read_text(encoding="utf-8")
    for token in ("push:","pull_request:","schedule:","11d5960a326750d5838078e36cf38b85af677262","python3 scripts/test_site.py","python3 scripts/smoke_site.py","python3 scripts/verify_live_site.py","github.event_name == 'push'","https://courth.github.io/trustech-governed-operations-site/"):
        if token not in workflow: errors += fail(f"CI workflow contract missing: {token}")
    if re.search(r"uses:\s+[^@\s]+@(v\d+|main|master)\b", workflow): errors += fail("workflow action is not pinned to a commit SHA")
    if workflow.find("python3 scripts/verify_live_site.py") > workflow.find("python3 scripts/smoke_site.py \"https://courth.github.io/trustech-governed-operations-site/\""):
        errors += fail("live exact-revision verification must complete before broad live smoke")

    # Regression: same-origin references that escape the project subpath must fail the smoke
    # checker instead of being skipped, otherwise a root-relative href 404s silently in production.
    sys.path.insert(0, str(ROOT/"scripts"))
    import smoke_site
    home=BASE_URL+"index.html"
    origin=urlparse(BASE_URL)
    for bad_ref in ("/buyer-evaluation.html","../buyer-evaluation.html"):
        try:
            smoke_site.next_target(home, bad_ref, origin, origin.path)
            errors += fail(f"smoke_site accepted escaping reference {bad_ref}")
        except RuntimeError:
            pass
    if smoke_site.next_target(home, "buyer-evaluation.html", origin, origin.path) != BASE_URL+"buyer-evaluation.html":
        errors += fail("smoke_site mis-resolved a project-relative reference")
    if smoke_site.next_target(home, "https://example.com/x", origin, origin.path) is not None:
        errors += fail("smoke_site queued an external reference")

    if errors: print(f"RESULT: {errors} failure(s)")
    else: print(f"RESULT: PASS — {len(REQUIRED)} launch artifacts, {len(p.links)} home links, metadata, claims, legal, security and CI contracts verified")
    return errors

if __name__ == "__main__": sys.exit(main())
