#!/usr/bin/env python3
"""Verify that GitHub Pages serves the exact checked-out public artifact bytes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urljoin
from urllib.request import Request, urlopen
import json
import time

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BASE = "https://courth.github.io/trustech-governed-operations-site/"
PUBLIC_ARTIFACTS = (
    "index.html", "404.html", "legal.html", "styles.css", "app.js",
    "favicon.svg", "assets/trustech-logo.png", "assets/social-preview.png",
    "start.html", "agent-launch-readiness.html", "buyer-evaluation.html", "buyer-conversation.html",
    "discovery-scope.html", "enterprise-scope.html", "pilot-measurement.html",
    "sample-decision-packet.html", "robots.txt", "sitemap.xml",
    ".well-known/security.txt",
)


def digest(data):
    return sha256(data).hexdigest()


def fetch(url):
    request = Request(url, headers={"User-Agent": "Trustech-live-revision/1.0", "Cache-Control": "no-cache"})
    with urlopen(request, timeout=20) as response:
        return response.status, response.read()


def verify_once(base, cache_key):
    mismatches = []
    receipts = []
    for relative in PUBLIC_ARTIFACTS:
        expected = (ROOT / relative).read_bytes()
        url = urljoin(base, relative)
        separator = "&" if "?" in url else "?"
        try:
            status, actual = fetch(f"{url}{separator}trustech_revision={quote(cache_key)}")
        except (HTTPError, URLError, TimeoutError) as exc:
            mismatches.append({"path": relative, "error": type(exc).__name__})
            continue
        expected_digest = digest(expected)
        actual_digest = digest(actual)
        receipts.append({"path": relative, "bytes": len(actual), "sha256": actual_digest})
        if status != 200 or actual != expected:
            mismatches.append({
                "path": relative, "status": status,
                "expected_bytes": len(expected), "actual_bytes": len(actual),
                "expected_sha256": expected_digest, "actual_sha256": actual_digest,
            })
    return mismatches, receipts


def main():
    parser = ArgumentParser()
    parser.add_argument("base", nargs="?", default=DEFAULT_BASE)
    parser.add_argument("--attempts", type=int, default=1)
    parser.add_argument("--delay", type=float, default=10.0)
    args = parser.parse_args()
    if args.attempts < 1 or args.delay < 0:
        parser.error("attempts must be positive and delay must be non-negative")
    base = args.base if args.base.endswith("/") else args.base + "/"
    expected_set_digest = digest(b"".join(
        relative.encode("utf-8") + b"\0" + (ROOT / relative).read_bytes()
        for relative in PUBLIC_ARTIFACTS
    ))
    last = []
    for attempt in range(1, args.attempts + 1):
        last, receipts = verify_once(base, expected_set_digest)
        if not last:
            print(json.dumps({
                "status": "verified", "base_url": base,
                "artifact_count": len(receipts),
                "artifact_set_sha256": expected_set_digest,
                "artifacts": receipts,
            }, indent=2, sort_keys=True))
            return 0
        if attempt < args.attempts:
            print(f"attempt {attempt}/{args.attempts}: {len(last)} artifact mismatch(es); retrying", flush=True)
            time.sleep(args.delay)
    print(json.dumps({"status": "mismatch", "base_url": base, "mismatches": last}, indent=2, sort_keys=True))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
