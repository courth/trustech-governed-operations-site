#!/usr/bin/env python3
"""Dependency-free HTTP checks for project-subpath pages, links, and assets."""
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen
import sys
import time

DEFAULT_BASE = "https://courth.github.io/trustech-governed-operations-site/"
SEEDS = ("", "legal.html", "404.html", "robots.txt", "sitemap.xml", ".well-known/security.txt", "assets/social-preview.png")

class References(HTMLParser):
    def __init__(self):
        super().__init__(); self.refs=[]
    def handle_starttag(self, tag, attrs):
        d=dict(attrs)
        if tag in {"a","link"} and d.get("href"): self.refs.append(d["href"])
        if tag in {"img","script"} and d.get("src"): self.refs.append(d["src"])
        if tag=="meta" and d.get("property") in {"og:image","og:image:secure_url"} and d.get("content"): self.refs.append(d["content"])
        if tag=="meta" and d.get("name") in {"twitter:image"} and d.get("content"): self.refs.append(d["content"])

def fetch(url, attempts=4):
    last=None
    for attempt in range(attempts):
        try:
            req=Request(url, headers={"User-Agent":"Trustech-site-smoke/1.0"})
            with urlopen(req, timeout=20) as response:
                body=response.read()
                return response.status, response.headers.get_content_type(), body
        except (HTTPError, URLError, TimeoutError) as exc:
            last=exc
            if attempt+1<attempts: time.sleep(1+attempt)
    raise RuntimeError(f"request failed for {url}: {last}")

def main():
    base=sys.argv[1] if len(sys.argv)>1 else DEFAULT_BASE
    if not base.endswith("/"): base += "/"
    origin=urlparse(base)
    prefix=origin.path
    queue=[urljoin(base, rel) for rel in SEEDS]
    seen=set(); results=[]
    while queue:
        url=queue.pop(0)
        clean=url.split("#",1)[0]
        if clean in seen: continue
        seen.add(clean)
        parsed=urlparse(clean)
        if (parsed.scheme,parsed.netloc)!=(origin.scheme,origin.netloc) or not parsed.path.startswith(prefix): continue
        status,content_type,body=fetch(clean)
        if not 200 <= status < 400: raise RuntimeError(f"unexpected HTTP {status}: {clean}")
        results.append((status,clean,len(body)))
        if content_type=="text/html":
            parser=References(); parser.feed(body.decode("utf-8","replace"))
            for ref in parser.refs:
                if ref.startswith(("mailto:","tel:","javascript:")) or ref.startswith("#"): continue
                target=urljoin(clean,ref).split("#",1)[0]
                t=urlparse(target)
                if (t.scheme,t.netloc)==(origin.scheme,origin.netloc) and t.path.startswith(prefix): queue.append(target)
    for status,url,size in results: print(f"OK {status} {size:>7} {url}")
    print(f"RESULT: PASS — {len(results)} project-subpath pages and assets returned successfully")
    return 0

if __name__ == "__main__": raise SystemExit(main())
