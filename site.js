{
  // ===== Settings to fill in before launch =====
  // FORM_ENDPOINT: your Formspree form URL, e.g. https://formspree.io/f/abcdwxyz
  // AUDIT_CHECKOUT: your Stripe Payment Link for the Snapshot Audit
  const FORM_ENDPOINT = 'https://formspree.io/f/xpprrldy';
  const AUDIT_CHECKOUT = 'https://buy.stripe.com/test_7sY00ldx21CPgiG0Ay4Ja02'; // TEST MODE link: swap for the live link before launch
  // =============================================

  // Close the mobile menu after choosing a link
  const menu = document.getElementById('mmenu');
  if (menu) menu.addEventListener('click', e => { if (e.target.closest('a')) menu.hidePopover?.(); });

  const f = document.getElementById('lead');
  if (f) {
    const go = document.getElementById('go');
    const ok = document.getElementById('ok');
    const words = {
      score: ['Get my free score', 'In the live site your request goes to our inbox and your score arrives within 48 hours.'],
      audit: ['Continue to payment', 'In the live site this step saves your details and opens secure checkout.']
    };
    const sync = () => { go.textContent = words[f.intent.value][0]; };
    f.addEventListener('change', sync);
    for (const a of document.querySelectorAll('[data-pick]')) {
      a.addEventListener('click', () => {
        const r = document.getElementById('i-' + a.dataset.pick);
        if (r) r.checked = true;
        sync();
      });
    }

    // Keep aria-invalid and the error description in step with :user-invalid
    const hasUI = CSS.supports('selector(:user-invalid)');
    const check = el => {
      const bad = hasUI ? el.matches(':user-invalid') : !el.checkValidity();
      el.setAttribute('aria-invalid', bad ? 'true' : 'false');
      const id = el.dataset.error;
      if (bad) el.setAttribute('aria-describedby', id); else el.removeAttribute('aria-describedby');
      if (!hasUI) document.getElementById(id).style.display = bad ? 'block' : '';
    };
    const fields = [...f.querySelectorAll('[data-error]')];
    for (const el of fields) {
      el.addEventListener('blur', () => check(el));
      el.addEventListener('input', () => { if (el.getAttribute('aria-invalid') === 'true') check(el); });
      el.addEventListener('invalid', () => requestAnimationFrame(() => check(el)));
    }

    f.addEventListener('submit', async e => {
      e.preventDefault();
      const n = f.elements.name.value.trim();
      ok.style.display = 'block';
      if (!FORM_ENDPOINT) {
        ok.textContent = 'Thanks, ' + n + '. ' + words[f.intent.value][1] + ' It is not connected yet, so nothing was sent.';
        return;
      }
      go.disabled = true;
      ok.textContent = 'Sending...';
      try {
        const r = await fetch(FORM_ENDPOINT, { method: 'POST', body: new FormData(f), headers: { Accept: 'application/json' } });
        if (!r.ok) throw new Error(r.status);
        if (f.intent.value === 'audit' && AUDIT_CHECKOUT) { location.href = AUDIT_CHECKOUT; return; }
        ok.textContent = 'Thanks, ' + n + '. We have your details. Your free score will arrive by email within 48 hours.';
        f.reset(); sync();
      } catch {
        ok.textContent = 'Sorry, that did not send. Please try again in a minute.';
      } finally { go.disabled = false; }
    });
    sync();
  }
}
