# Trustech Governed Operations public site

Static, dependency-free GitHub Pages site for the Trustech Governed Operations services-backed pilot.

## Honest public classification

- Route A is a **services-backed pilot** for a bounded, client-controlled deployment-readiness evidence engagement.
- The interactive assessment is a **synthetic, browser-only demonstration**. It is not authorization, a security review, or a production-readiness certificate.
- There is no authorized real connector, production write, production deployment, or buyer-accepted outcome.
- Routes B and C are roadmap routes, not current production capabilities.
- The public offer separates fixed-scope paid discovery from forward-deployed enterprise engineering, with distinct buyers, deliverables, boundaries, acceptance, support, and advancement gates. Pricing remains an unvalidated hypothesis and no online charge is enabled.

## Current vertical package

`agent-launch-readiness.html` publishes the current Route A vertical for one AI agent workflow and one launch decision. It states the buyer trigger, five fixed deliverables, observe/prepare-only authority, stop criteria, and the $7,500–$15,000 unvalidated price hypothesis. It routes to the existing non-submitting buyer evaluation and approved-channel request; it is not a quote, contract, validated price, online purchase, or evidence of demand.

## Buyer-validation asset

`start.html` is the public engagement router. It separates fixed-scope paid discovery from forward-deployed enterprise engineering, requires named ownership and acceptance gates, and routes only a minimal email request for an approved channel. It has no form, analytics, or online charge.

`buyer-evaluation.html` is a print-ready, non-submitting qualification worksheet for a named buyer conversation. It separates fixed-scope paid discovery from forward-deployed engineering and fails closed on missing owners, authority, data boundaries, and acceptance. It is preparation for buyer evidence, not buyer evidence itself.

`discovery-scope.html` is a print-ready proposed order brief for the fixed-scope Route A discovery path. It fixes one decision, one client-created read-only export, deliverables, exclusions, buyer responsibilities, acceptance, change control, and signed-agreement-only cancellation/refund handling. It is not a quote, contract, validated price, or online purchase.

`enterprise-scope.html` is a separate print-ready forward-deployed engineering scope brief. It binds one named workflow to accountable owners, observe/prepare authority by default, explicit commit/emit gates, client-approved environment and data boundaries, measurable acceptance, support, and exit/handoff. It is not a quote, contract, validated price, production-qualified product, or implied Route B/C capability.

`buyer-conversation.html` is a print-ready, non-submitting evidence record for a separately authorized buyer discussion. It captures buyer-reviewed pain, current alternatives, budget and procurement, security boundaries, acceptance thresholds, and an explicit accept/defer/reject outcome while preserving unknowns. It does not itself create demand, authorization, a purchase, or permission to receive sensitive data.

`sample-decision-packet.html` is a fictional, non-submitting worked example of a revision-bound HOLD decision. It shows verified facts, missing evidence, named acceptance, and zero external actions without implying buyer evidence or production readiness.

`pilot-measurement.html` is the next-stage, non-submitting proof contract. It binds one qualified workflow to a dated baseline, predeclared acceptance thresholds, reviewer effort, delivery economics, evidence ownership, stop conditions, and a named accept/defer/reject decision. It is an evaluation aid, not buyer acceptance or proof of ROI.

The home page and buyer worksheet use Trustech's existing public `info@trustechinc.com` address with the same prefilled subject. They send nothing automatically, replace the worksheet's former public-form handoff, and instruct buyers to request an approved channel before sharing worksheet details. This creates one consistent inbound qualification path; it is not a self-serve purchase, Stripe fulfillment, buyer evidence, or authorization to receive sensitive data.

## Serve locally

```sh
python3 -m http.server 8080
```

Open <http://localhost:8080/>.

## Test

```sh
python3 scripts/test_site.py
```

The deterministic standard-library test checks launch artifacts, internal links and assets, canonical/SEO/social metadata, the 1200×630 preview, sitemap, security.txt, private-pilot disclosures, CI workflow contract, Route A/B/C classification, synthetic labeling, prohibited public claims, analytics-free operation, keyboard focus and forced-colors accessibility contracts, and client-side assessment structure. Run `python3 scripts/smoke_site.py http://localhost:8080/` for HTTP checks when serving the repository root directly.

## Privacy and deployment

The site has no analytics, cookies, external JavaScript, forms that submit data, accounts, or backend. The readiness assessment runs in the browser and does not persist input. The only external public link is to `trustechinc.com`. The official logo was retrieved from the public Trustech website and stored locally so the published site does not make an image request to WordPress.

Deploy the repository root with GitHub Pages. No build step is required. Relative site links and the smoke checker support the `/trustech-governed-operations-site/` GitHub Pages project subpath. GitHub Actions runs deterministic and local HTTP checks on pushes. Push, scheduled, and manual runs also verify that every published public artifact is byte-identical to the checked-out revision; bounded retries cover Pages propagation without accepting a stale deployment.

The buyer-conversation record now asks a named buyer to respond directly to the published $7,500–$15,000 hypothesis—within budget, too low, too high, wrong scope, or unknown—and records the reason, acceptable scope/fee, and approval availability. Public competitor anchors cannot be backfilled as buyer budget. It also requires the buyer to state why the current internal or third-party alternative is insufficient and the measurable switching threshold for Trustech, so competitor supply cannot be mistaken for differentiation.
