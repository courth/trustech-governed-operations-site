(() => {
  'use strict';
  const menu = document.querySelector('.menu-button');
  const nav = document.querySelector('#primary-nav');
  menu?.addEventListener('click', () => {
    const open = menu.getAttribute('aria-expanded') === 'true';
    menu.setAttribute('aria-expanded', String(!open));
    nav.classList.toggle('open', !open);
  });
  nav?.addEventListener('click', () => { nav.classList.remove('open'); menu?.setAttribute('aria-expanded', 'false'); });

  const form = document.querySelector('#readiness-form');
  const result = document.querySelector('#result');
  const labels = {
    revision: 'Pin the export to an exact source revision.',
    provenance: 'Document source ownership and provenance.',
    scope: 'Resolve the tenant and workflow boundary.',
    policy: 'Version the policy used for this decision.',
    acceptor: 'Name the accountable human acceptor.',
    denials: 'Define stale-evidence and denial fixtures.',
    rollback: 'Document removal and rollback ownership.'
  };
  form?.addEventListener('submit', (event) => {
    event.preventDefault();
    const data = new FormData(form);
    const checked = Object.keys(labels).filter(k => data.has(k));
    const access = String(data.get('access'));
    let score = checked.length * 12;
    const findings = Object.entries(labels).filter(([k]) => !data.has(k)).map(([,v]) => v);
    if (access === 'export') score += 16;
    if (access === 'direct') { score += 7; findings.push('A direct read-only connector needs separate certification and written authorization.'); }
    if (access === 'write') { findings.push('Remove write access: the Route A pilot is read-only and draft-only.'); }
    if (access === 'unknown') findings.push('Define the access boundary; client-created read-only export is the preferred starting point.');
    score = Math.min(100, score);
    const review = score >= 88 && access === 'export';
    const status = review ? 'REVIEW' : 'HOLD';
    const summary = review
      ? 'The synthetic inputs meet this demo’s review threshold. A named human must still inspect the real evidence; this is not authorization or production qualification.'
      : 'The synthetic decision is HOLD. Close the listed evidence gaps before a real readiness review.';
    result.innerHTML = `<p class="result-kicker">Synthetic decision · external actions: none</p>
      <h3 id="result-title"><span class="result-status ${review ? 'review' : ''}">${status}</span> Deployment-readiness review</h3>
      <div class="score-ring" aria-label="Synthetic readiness score ${score} out of 100"><span>${score}</span><small>/ 100</small></div>
      <p class="result-summary">${summary}</p>
      <div class="findings-list"><strong>${findings.length ? 'Open findings' : 'Demo threshold findings'}</strong>
      <ul>${(findings.length ? findings : ['No missing demo inputs. Client evidence, authorization, security review, and acceptance remain required.']).map(f => `<li>${f}</li>`).join('')}</ul></div>`;
    result.focus?.();
  });
})();
