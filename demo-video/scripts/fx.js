// Injected into every page: overlays, fake cursor, camera zoom.
(() => {
  if (window.__fx) return;
  const pending = sessionStorage.getItem('fxCard');
  if (pending) { const addPre = () => { const host = document.head || document.documentElement; if (!host) return false; if (!document.getElementById('fx-pre')) { const st = document.createElement('style'); st.id = 'fx-pre'; st.textContent = 'html,body{background:#061a35!important}#root{visibility:hidden}'; host.appendChild(st); } return true; }; if (!addPre()) { const mo = new MutationObserver(() => { if (addPre()) mo.disconnect(); }); mo.observe(document, { childList: true, subtree: true }); } }
  const css = `
  #fx-root{position:fixed;inset:0;pointer-events:none;z-index:2147483000;font-family:"Be Vietnam Pro",system-ui,sans-serif}
  #fx-cursor{position:fixed;left:0;top:0;width:26px;height:26px;margin:-4px 0 0 -4px;z-index:2147483600;pointer-events:none;transition:transform .08s linear;filter:drop-shadow(0 3px 6px rgba(0,0,0,.35))}
  .fx-ripple{position:fixed;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;border:3px solid #1d5fa8;background:rgba(29,95,168,.18);z-index:2147483500;pointer-events:none;animation:fxr .55s ease-out forwards}
  @keyframes fxr{from{transform:scale(.3);opacity:1}to{transform:scale(1.6);opacity:0}}
  .fx-caption{position:fixed;left:56px;bottom:52px;max-width:760px;padding:20px 26px 20px 24px;border-radius:20px;background:rgba(10,32,64,.86);backdrop-filter:blur(10px);color:#fff;box-shadow:0 18px 50px rgba(0,0,0,.28);border-left:6px solid #f2b233;transform:translateY(30px);opacity:0;transition:all .55s cubic-bezier(.2,.8,.2,1)}
  .fx-caption.on{transform:none;opacity:1}
  .fx-caption small{display:block;margin-bottom:6px;color:#f2b233;font-size:14px;font-weight:800;letter-spacing:.14em;text-transform:uppercase}
  .fx-caption strong{display:block;font-size:28px;line-height:1.25;font-weight:800}
  .fx-caption span{display:block;margin-top:8px;color:rgba(255,255,255,.82);font-size:17px;line-height:1.5}
  .fx-card{position:fixed;inset:0;display:grid;place-items:center;background:radial-gradient(1200px 700px at 20% 10%,#1d5fa8 0%,#0b2a52 55%,#061a35 100%);color:#fff;opacity:0;transition:opacity .7s ease;z-index:2147483100}
  .fx-card.on{opacity:1}
  .fx-card .in{text-align:center;transform:translateY(24px) scale(.98);opacity:0;transition:all .9s cubic-bezier(.2,.8,.2,1) .15s;max-width:1200px;padding:0 40px}
  .fx-card.on .in{transform:none;opacity:1}
  .fx-card .logo{display:inline-grid;place-items:center;width:96px;height:96px;border-radius:26px;background:#fff;color:#0b2a52;font-size:40px;font-weight:900;margin-bottom:26px;box-shadow:0 20px 60px rgba(0,0,0,.35)}
  .fx-card .kicker{color:#f2b233;font-weight:800;letter-spacing:.22em;font-size:18px;text-transform:uppercase}
  .fx-card h1{margin:14px 0 12px;font-size:76px;line-height:1.05;letter-spacing:-1.5px;font-weight:900}
  .fx-card p{margin:0 auto;max-width:980px;font-size:26px;line-height:1.5;color:rgba(255,255,255,.86)}
  .fx-card .chips{display:flex;flex-wrap:wrap;justify-content:center;gap:12px;margin-top:34px}
  .fx-card .chips b{padding:10px 18px;border:1px solid rgba(255,255,255,.3);border-radius:999px;background:rgba(255,255,255,.08);font-size:18px;font-weight:700}
  .fx-card .grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:34px;text-align:left}
  .fx-card .grid div{padding:18px 20px;border-radius:18px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18)}
  .fx-card .grid div b{display:block;font-size:20px;margin-bottom:6px;color:#f2b233}
  .fx-card .grid div span{font-size:16px;color:rgba(255,255,255,.85);line-height:1.45}
  .fx-card .bar{position:absolute;left:0;bottom:0;height:6px;background:linear-gradient(90deg,#f2b233,#5aa7ff);width:0;transition:width 3s linear}
  .fx-card.on .bar{width:100%}
  .fx-ring{position:fixed;border:3px solid #f2b233;border-radius:14px;box-shadow:0 0 0 9999px rgba(6,20,40,.28),0 0 24px rgba(242,178,51,.65);opacity:0;transition:opacity .4s ease;z-index:2147483050}
  .fx-ring.on{opacity:1}
  .fx-badge{position:fixed;top:22px;left:50%;transform:translateX(-50%) translateY(-20px);padding:10px 20px;border-radius:999px;background:#0b2a52;color:#fff;font-weight:800;font-size:16px;letter-spacing:.06em;box-shadow:0 10px 30px rgba(0,0,0,.25);opacity:0;transition:all .5s ease;z-index:2147483060}
  .fx-badge.on{opacity:1;transform:translateX(-50%)}
  .fx-badge i{font-style:normal;color:#f2b233;margin-right:8px}
  #root{transition:transform 1.1s cubic-bezier(.65,0,.35,1);will-change:transform}
  .connection-state{display:none!important}
  `;
  function ensure() {
    if (!document.body) return null;
    if (!document.getElementById('fx-style')) { const s = document.createElement('style'); s.id = 'fx-style'; s.textContent = css; document.head.appendChild(s); }
    let root = document.getElementById('fx-root');
    if (!root) { root = document.createElement('div'); root.id = 'fx-root'; document.body.appendChild(root); }
    if (!document.getElementById('fx-cursor')) {
      const c = document.createElement('div'); c.id = 'fx-cursor';
      c.innerHTML = '<svg viewBox="0 0 24 24" width="26" height="26"><path d="M3 2l7.5 19 2.6-7.6L21 10.8z" fill="#fff" stroke="#0b2a52" stroke-width="1.6" stroke-linejoin="round"/></svg>';
      c.style.transform = `translate(${window.__fxX || 960}px,${window.__fxY || 540}px)`; document.body.appendChild(c);
    }
    return root;
  }
  document.addEventListener('mousemove', (e) => { window.__fxX = e.clientX; window.__fxY = e.clientY; const c = document.getElementById('fx-cursor'); if (c) c.style.transform = `translate(${e.clientX}px,${e.clientY}px)`; }, true);
  document.addEventListener('mousedown', (e) => { const r = document.createElement('div'); r.className = 'fx-ripple'; r.style.left = e.clientX + 'px'; r.style.top = e.clientY + 'px'; document.body.appendChild(r); setTimeout(() => r.remove(), 700); }, true);
  const obs = new MutationObserver(() => ensure());
  document.addEventListener('DOMContentLoaded', () => { const root = ensure(); obs.observe(document.body, { childList: true }); if (pending) { const c = document.createElement('div'); c.className = 'fx-card on'; c.style.transition = 'none'; c.innerHTML = '<div class="in" style="transition:none;opacity:1;transform:none">' + pending + '</div>'; root.appendChild(c); document.getElementById('fx-pre')?.remove(); const st = document.createElement('style'); st.textContent = 'html,body{background:#061a35}'; st.id = 'fx-pre2'; document.head.appendChild(st); } });

  window.__fx = {
    caption(kicker, title, sub) {
      const root = ensure(); root.querySelectorAll('.fx-caption').forEach((n) => { n.classList.remove('on'); setTimeout(() => n.remove(), 600); });
      if (!title) return;
      const el = document.createElement('div'); el.className = 'fx-caption';
      el.innerHTML = `<small>${kicker || ''}</small><strong>${title}</strong>${sub ? `<span>${sub}</span>` : ''}`;
      root.appendChild(el); requestAnimationFrame(() => requestAnimationFrame(() => el.classList.add('on')));
    },
    badge(text) {
      const root = ensure(); let b = root.querySelector('.fx-badge');
      if (!text) { if (b) b.classList.remove('on'); return; }
      if (!b) { b = document.createElement('div'); b.className = 'fx-badge'; root.appendChild(b); }
      b.innerHTML = text; requestAnimationFrame(() => b.classList.add('on'));
    },
    card(html) {
      const root = ensure(); let c = root.querySelector('.fx-card');
      if (!html) { sessionStorage.removeItem('fxCard'); document.getElementById('fx-pre2')?.remove(); if (c) { c.classList.remove('on'); setTimeout(() => c.remove(), 800); } return; }
      sessionStorage.setItem('fxCard', html);
      if (c) c.remove();
      c = document.createElement('div'); c.className = 'fx-card'; c.innerHTML = `<div class="in">${html}</div><div class="bar"></div>`;
      root.appendChild(c); requestAnimationFrame(() => requestAnimationFrame(() => c.classList.add('on')));
    },
    ring(rect) {
      const root = ensure(); let r = root.querySelector('.fx-ring');
      if (!rect) { if (r) r.classList.remove('on'); return; }
      if (!r) { r = document.createElement('div'); r.className = 'fx-ring'; root.appendChild(r); }
      const p = 8; Object.assign(r.style, { left: rect.x - p + 'px', top: rect.y - p + 'px', width: rect.width + p * 2 + 'px', height: rect.height + p * 2 + 'px' });
      requestAnimationFrame(() => r.classList.add('on'));
    },
    zoom(rect, scale) {
      const el = document.getElementById('root'); if (!el) return;
      if (!rect || !scale || scale === 1) { el.style.transform = 'none'; return; }
      const cx = rect.x + rect.width / 2, cy = rect.y + rect.height / 2 + window.scrollY;
      el.style.transformOrigin = `${cx}px ${cy}px`;
      const vw = innerWidth, vh = innerHeight;
      const tx = (vw / 2 - (rect.x + rect.width / 2)) * 0.55, ty = (vh / 2 - (rect.y + rect.height / 2)) * 0.55;
      el.style.transform = `translate(${tx}px,${ty}px) scale(${scale})`;
    },
  };
})();
