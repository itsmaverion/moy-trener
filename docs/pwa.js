/* Подсказка по установке, обновления, просьба не стирать данные. */
(() => {
  const T = { ru: { how: 'Поставь на iPhone: «Поделиться», затем «На экран „Домой“». Записи веди уже через иконку.', wrong: 'Чтобы установить, открой эту страницу в Safari.', x: 'Закрыть', upd: 'Есть новая версия', go: 'Обновить' }, en: { how: 'Install on iPhone: tap Share, then Add to Home Screen. Enter your data only in the installed app.', wrong: 'To install, open this page in Safari.', x: 'Close', upd: 'A new version is ready', go: 'Update' } };
  const t = T[(document.documentElement.lang || '').slice(0, 2)] || T.en, KEY = 'pwa-hint:' + new URL('./', document.currentScript.src).pathname, src = document.currentScript.src;
  const standalone = navigator.standalone === true || matchMedia('(display-mode: standalone)').matches;
  const ios = /iPhone|iPod|iPad/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const inApp = /FBAN|FBAV|Instagram|Telegram|Line\//i.test(navigator.userAgent);
  function bar(text, label, fn) {
    document.getElementById('pwa-bar')?.remove();
    const b = document.createElement('div'), p = document.createElement('span'), a = document.createElement('button');
    b.id = 'pwa-bar'; b.setAttribute('role', 'status');
    b.style.cssText = 'position:fixed;top:calc(8px + env(safe-area-inset-top,0px));left:12px;right:12px;margin:auto;max-width:520px;z-index:2147483000;display:flex;gap:12px;align-items:center;padding:10px 10px 10px 16px;border-radius:14px;background:#16181d;color:#fff;font:15px/1.35 -apple-system,system-ui,sans-serif;box-shadow:0 6px 24px #0005';
    p.style.flex = '1'; p.textContent = text; a.textContent = label;
    a.style.cssText = 'min-height:44px;padding:0 14px;border:0;border-radius:10px;background:#fff;color:#16181d;font:600 15px -apple-system,system-ui,sans-serif';
    a.onclick = () => { b.remove(); fn(); }; b.append(p, a); document.body.append(b);
  }
  const start = () => {
    let seen = 0; try { seen = localStorage.getItem(KEY); } catch (e) { }
    if (ios && !standalone && !seen) bar(inApp ? t.wrong : t.how, t.x, () => { try { localStorage.setItem(KEY, '1'); } catch (e) { } });
    if (standalone) navigator.storage?.persist?.().catch(() => { });
    if (!('serviceWorker' in navigator)) return;
    let asked = 0; const offer = w => bar(t.upd, t.go, () => { asked = 1; w.postMessage('update'); });
    navigator.serviceWorker.addEventListener('controllerchange', () => { if (asked) location.reload(); });
    navigator.serviceWorker.register(new URL('./sw.js', src), { updateViaCache: 'none' }).then(r => {
      const watch = w => w && w.addEventListener('statechange', () => { if (w.state === 'installed' && navigator.serviceWorker.controller) offer(w); });
      if (r.waiting && navigator.serviceWorker.controller) offer(r.waiting);
      watch(r.installing); r.addEventListener('updatefound', () => watch(r.installing));
      document.addEventListener('visibilitychange', () => { if (!document.hidden) r.update().catch(() => { }); });
    }).catch(e => console.warn('Service worker:', e.message));
  };
  document.readyState === 'loading' ? addEventListener('DOMContentLoaded', start) : start();
})();
