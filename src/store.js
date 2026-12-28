/* Хранилище: сначала телефон (localStorage), затем личная база. Побеждает более свежая запись (поле u). */
const Store = (() => {
  const KEY = 'trener:docs'; let docs = {}, col = null, ready = false, status = 'local', onChange = () => {}; const busy = {}, dirty = new Set();
  let synced = {}; try { synced = JSON.parse(localStorage.getItem('trener:synced')) || {}; } catch (e) { }
  const mark = (id, u) => { synced[id] = u; try { localStorage.setItem('trener:synced', JSON.stringify(synced)); } catch (e) { } };
  /* запись изменили на двух устройствах: еду и отметки складываем, а не теряем */
  const join = (a, b) => { const o = { ...b, ...a }; if (a.k === 'day' && b.k === 'day') { const has = new Set((a.food || []).map(f => f.t + f.n)); o.food = [...(b.food || []).filter(f => !has.has(f.t + f.n)), ...(a.food || [])].sort((x, y) => x.t - y.t); o.pos = [...new Set([...(a.pos || []), ...(b.pos || [])])]; o.water = Math.max(a.water || 0, b.water || 0); if (a.m || b.m) o.m = { ...b.m, ...a.m }; } if (a.k === 'pantry') o.st = { ...b.st, ...a.st }; return { ...o, u: Date.now() }; };
  try { docs = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { }
  const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(docs)); } catch (e) { } };
  async function push(id) {
    if (!ready || !col) { dirty.add(id); return; }
    if (busy[id]) { dirty.add(id); return; }
    busy[id] = 1; dirty.delete(id); let ok = 0;
    for (let i = 0; i < 2 && !ok; i++) try { const d = docs[id]; await col.doc(id).set(d); mark(id, d.u); ok = 1; } catch (e) { await new Promise(r => setTimeout(r, 900 + Math.random() * 900)); }
    busy[id] = 0;
    if (!ok) { dirty.add(id); setStatus('error'); } else { if (dirty.has(id)) return push(id); if (!dirty.size) setStatus('ok'); }
  }
  const timers = {};
  function setStatus(s) { if (s !== status) { status = s; onChange('status'); } }
  return {
    dump: () => docs,
    load(o) { let n = 0; for (const [id, d] of Object.entries(o)) if (/^(settings|pantry|[dwp]_[\w-]+)$/.test(id) && d && typeof d === 'object' && ['settings', 'pantry', 'day', 'w', 'photo', 'del'].includes(d.k) && (d.u || 0) > (docs[id]?.u || 0)) { docs[id] = d; n++; } keep(); return n; },
    get status() { return status; }, set onChange(f) { onChange = f; },
    get: id => docs[id] && docs[id].k !== 'del' ? docs[id] : null,
    all: k => Object.entries(docs).filter(([, d]) => d.k === k).map(([id, d]) => ({ id, ...d })),
    set(id, d) { docs[id] = { ...d, u: Date.now() }; delete docs[id].id; keep(); clearTimeout(timers[id]); timers[id] = setTimeout(() => push(id), 700); },
    del(id) { this.set(id, { k: 'del' }); },
    async connect() {
      if (!window.claude?.use) return;
      const [db, user] = await Promise.all([claude.use('db'), claude.use('user')]); if (!db || !user) return;
      const uid = await user.id(); if (!uid) return;
      col = db.collection('data/users/' + uid);
      const late = setTimeout(() => setStatus('error'), 10000);
      col.onSnapshot(s => {
        let ch = 0; const seen = {};
        for (const d of s.docs) { const r = d.data(); seen[d.id] = r.u || 0; const L = docs[d.id], base = synced[d.id] || 0; if (!s.metadata.fromCache && !s.metadata.hasPendingWrites && L && L.k !== 'del' && r.k !== 'del' && L.u > base && (r.u || 0) > base && L.u !== r.u && !busy[d.id]) { docs[d.id] = join(L, JSON.parse(JSON.stringify(r))); mark(d.id, r.u || 0); if (ready) push(d.id); ch = 1; continue; } if (!docs[d.id] || (r.u || 0) > (docs[d.id].u || 0)) { docs[d.id] = JSON.parse(JSON.stringify(r)); ch = 1; if (!s.metadata.fromCache) mark(d.id, r.u || 0); } }
        if (!s.metadata.fromCache) { clearTimeout(late); if (!ready) { ready = true; for (const id in docs) if (!(id in seen) || docs[id].u > seen[id]) push(id); if (!dirty.size) setStatus('ok'); } }
        if (ch) { keep(); onChange('data'); }
      }, () => { clearTimeout(late); ready = false; setStatus('error'); });
      addEventListener('online', () => [...dirty].forEach(push));
    }
  };
})();
