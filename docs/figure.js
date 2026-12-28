/* Анимированная фигура. Поза: h таз, t наклон корпуса в градусах от вертикали, f лодыжка, a кисть,
   e локоть и k колено (если не заданы, считаются по длине костей). Цифра 2 = дальняя сторона.
   Вид спереди/сзади (v:'f'): x отсчитывается от центра тела и зеркалится. */
const FIG = (() => {
  const L = { shin: 44, thigh: 44, torso: 56, up: 32, fore: 30 };
  const R = Math.PI / 180, n = v => v.toFixed(1);
  const mix = (a, b, t) => Array.isArray(a) ? a.map((x, i) => x + (b[i] - x) * t) : a + (b - a) * t;
  const unit = (a, b) => { const x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1; return [x / l, y / l]; };
  function ik(a, b, l1, l2, s) {
    let d = Math.hypot(b[0] - a[0], b[1] - a[1]); const u = unit(a, b);
    d = Math.min(d, l1 + l2 - .3);
    const p = (l1 * l1 - l2 * l2 + d * d) / (2 * d), q = Math.sqrt(Math.max(0, l1 * l1 - p * p));
    return [a[0] + u[0] * p + u[1] * q * s, a[1] + u[1] * p - u[0] * q * s];
  }
  function smooth(P) {
    let d = `M${n(P[0][0])} ${n(P[0][1])}`; const N = P.length;
    for (let i = 0; i < N; i++) {
      const a = P[(i - 1 + N) % N], b = P[i], c = P[(i + 1) % N], e = P[(i + 2) % N], k = 5.5;
      d += `C${n(b[0] + (c[0] - a[0]) / k)} ${n(b[1] + (c[1] - a[1]) / k)} ${n(c[0] - (e[0] - b[0]) / k)} ${n(c[1] - (e[1] - b[1]) / k)} ${n(c[0])} ${n(c[1])}`;
    }
    return d + 'Z';
  }
  /* контур вдоль кости: [доля длины, спереди, сзади]; up=1 для корпуса, где кость идёт снизу вверх */
  function shape(a, b, prof, cls, up) {
    const u = unit(a, b), f = up ? [-u[1], u[0]] : [u[1], -u[0]];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const at = (t, o) => [a[0] + u[0] * len * t + f[0] * o, a[1] + u[1] * len * t + f[1] * o];
    return `<path class="${cls}" d="${smooth([...prof.map(p => at(p[0], p[1])), ...prof.slice().reverse().map(p => at(p[0], -p[2]))])}"/>`;
  }
  const dot = (p, r, c) => `<circle class="${c}" cx="${n(p[0])}" cy="${n(p[1])}" r="${r}"/>`;
  const P = {
    thigh: [[-.12, 9, 10], [.15, 13, 13], [.5, 11.5, 11], [.85, 8, 7.5], [1.05, 6, 6]],
    shin: [[-.06, 6, 6], [.25, 6.5, 10.5], [.55, 5, 8], [.9, 4, 4.5], [1.04, 3.5, 4]],
    up: [[-.16, 5, 5], [.05, 9, 9], [.45, 7.5, 7.5], [.9, 5.5, 5.5], [1.08, 4, 4]],
    fore: [[-.08, 4.5, 4.5], [.25, 6.5, 6], [.7, 4.3, 4.3], [1, 3.4, 3.4]],
    torso: [[-.1, 7, 9], [.08, 11, 14], [.35, 10, 9], [.62, 13, 11.5], [.85, 14, 13.5], [1.02, 8, 10], [1.1, 3, 4]]
  };
  const M = { /* мышцы сбоку */
    quads: ['thigh', [[.1, 12.6, -3], [.45, 11.6, -2], [.88, 7.4, -2.5]]],
    hams: ['thigh', [[.2, -3, 12.4], [.5, -2, 10.8], [.88, -2.5, 7]]],
    calves: ['shin', [[.03, -2, 7.5], [.28, -1, 10.3], [.62, -1.5, 6.6]]],
    biceps: ['up', [[.28, 7.4, -.5], [.55, 7.4, .3], [.9, 5, -1.5]]],
    triceps: ['up', [[.2, -1, 7.8], [.5, .2, 7.4], [.88, -1.5, 5]]],
    forearm: ['fore', [[.02, 5, 4.6], [.28, 6.3, 5.8], [.62, 4, 4]]],
    delts: ['up', [[-.18, 5, 5], [.05, 9, 9], [.3, 7.6, 7.6], [.52, 1.5, 1.5]]],
    abs: ['torso', [[.05, 10.5, -4], [.35, 9.6, -3.5], [.6, 12.4, -5]]],
    lowback: ['torso', [[.08, -4, 12], [.3, -4, 8.8], [.5, -5, 10]]],
    back: ['torso', [[.42, -3, 9], [.65, -1, 11.4], [.86, -2, 13.2], [.95, -5, 12]]],
    chest: ['torso', [[.6, 12.6, -5], [.76, 14, -2], [.94, 11, -3]]]
  };
  const ALIAS = { reardelt: 'delts', sidedelt: 'delts' };
  function lerpPose(A, B, t) {
    const o = { ...A };
    for (const k in A) if (k !== 'v' && B[k] !== undefined && typeof A[k] !== 'string') o[k] = mix(A[k], B[k], t);
    return o;
  }
  function side(ex, p) {
    const th = p.t * R, d = [Math.sin(th), -Math.cos(th)], fr = [-d[1], d[0]];
    const rel = (o, al, f) => [o[0] + d[0] * al + fr[0] * f, o[1] + d[1] * al + fr[1] * f];
    const h = p.h, sh = rel(h, L.torso, 0);
    const leg = (f, k, s) => { const kn = k || ik(h, f, L.thigh, L.shin, s); const u = unit(h, f), dist = Math.hypot(f[0] - h[0], f[1] - h[1]);
      const an = !k && dist > 87.5 ? [h[0] + u[0] * 87.5, h[1] + u[1] * 87.5] : f; return { kn, an }; };
    let a = p.a, e = p.e;
    if (p.ch) { a = rel(sh, -15, 13); e = rel(sh, -30, 9); }
    if (p.hd) { a = rel(sh, 14, 3); e = rel(sh, 8, 20); }
    const J = { h, sh, d, fr, rel, ...leg(p.f, p.k, p.kb ?? 1), a, e: e || ik(sh, a, L.up, L.fore, p.eb ?? -1) };
    const l2 = p.f2 || p.k2 ? leg(p.f2 || p.f, p.k2, p.kb2 ?? p.kb ?? 1) : null;
    const a2 = p.a2 ? { a: p.a2, e: p.e2 || ik(sh, p.a2, L.up, L.fore, p.eb2 ?? p.eb ?? -1) } : null;
    const on = ex.m.map(m => ALIAS[m] || m), sec = (ex.m2 || []).map(m => ALIAS[m] || m);
    const mus = (part, x, y) => [[sec, 'm2'], [on, 'm1']].map(([l, c]) => l.filter(m => M[m] && M[m][0] === part && !(c === 'm2' && on.includes(m))).map(m => shape(x, y, M[m][1], c, part === 'torso')).join('')).join('');
    const foot = (kn, an, ft) => {
      const u = unit(kn, an); let g = ft === 'r' ? [u[1], -u[0]] : [Math.cos((ft || 0) * R), Math.sin((ft || 0) * R)];
      const s = g[0] >= -.01 && ft !== 'r' ? [-g[1], g[0]] : ft === 'r' ? u : [-g[1], g[0]];
      const q = (x, y) => [an[0] + g[0] * x + s[0] * y, an[1] + g[1] * x + s[1] * y];
      return `<path class="shoe" d="${smooth([q(-6, -2), q(4, -4), q(13, 2), q(19, 5), q(18, 8), q(-6, 8)])}"/>`;
    };
    const drawLeg = (l, ft, far) => `<g class="${far ? 'far' : ''}">${shape(l.kn, l.an, P.shin, 'sk')}${far ? '' : mus('shin', l.kn, l.an)}${foot(l.kn, l.an, ft)}${shape(h, l.kn, P.thigh, 'sk')}${shape(h, l.kn, [[-.16, 9, 11], [.12, 13.6, 13.8], [.42, 13, 12.6], [.52, 12.5, 12]], 'sho')}${far ? '' : mus('thigh', h, l.kn)}</g>`;
    const drawArm = (q, far) => `<g class="${far ? 'far' : ''}">${shape(sh, q.e, P.up, 'sk')}${far ? '' : mus('up', sh, q.e)}${shape(q.e, q.a, P.fore, 'sk')}${far ? '' : mus('fore', q.e, q.a)}${dot(q.a, 5, 'sk')}</g>`;
    const nk = (p.t + (p.n || 0)) * R, nd = [Math.sin(nk), -Math.cos(nk)], nf = [-nd[1], nd[0]], hf = 3 + (p.hf || 0);
    const nb = rel(sh, 3, -1), hc = [nb[0] + nd[0] * 21 + nf[0] * hf, nb[1] + nd[1] * 21 + nf[1] * hf];
    const hq = (x, y) => [hc[0] + nf[0] * x + nd[0] * y, hc[1] + nf[1] * x + nd[1] * y];
    const jaw = hq(-2, -7), neckOn = on.includes('neck') ? 'm1' : sec.includes('neck') ? 'm2' : '';
    const neck = shape(nb, jaw, [[-.35, 6, 8], [.3, 5.5, 6.5], [1, 5.5, 6]], 'sk') + (neckOn ? shape(nb, jaw, [[-.2, 4, 6], [.4, 5, 6], [.95, 4.5, 5.5]], neckOn) : '');
    const trap = on.includes('traps') ? 'm1' : sec.includes('traps') ? 'm2' : '';
    const head = `<path class="sk" d="${smooth([hq(-9, 2), hq(-6, 11), hq(3, 12.5), hq(9, 7), hq(9.5, 1), hq(12, -3), hq(9, -5), hq(8, -10), hq(3, -12), hq(-4, -7)])}"/><path class="hair" d="${smooth([hq(-10, -3), hq(-11, 5), hq(-6, 13), hq(4, 14), hq(10, 8), hq(3, 7), hq(-2, 4), hq(-3, -1), hq(-6, -5)])}"/>`;
    const glute = on.includes('glutes') ? 'm1' : sec.includes('glutes') ? 'm2' : '';
    J.head = hc;
    const bg = ex.bg ? ex.bg(J, p) : '', fg = ex.fg ? ex.fg(J, p) : '';
    return bg + (a2 ? drawArm(a2, 1) : ex.one ? '' : '') + (l2 ? drawLeg(l2, p.ft2 ?? p.ft, 1) : '') + neck + head
      + shape(h, sh, P.torso, 'sk', 1) + mus('torso', h, sh) + (trap ? shape(h, sh, [[.82, -7, 13], [1, -4, 10.5], [1.18, 1, 6]], trap, 1) : '')
      + shape(h, sh, [[-.14, 8, 9], [.02, 11.4, 14.4], [.17, 11, 12]], 'sho', 1)
      + drawLeg(J, p.ft) + (glute ? dotE(rel(h, -2, -5.5), 9.5, 11, p.t, glute) : '') + (ex.mid ? ex.mid(J, p) : '') + drawArm(J) + fg;
  }
  const dotE = (c, rx, ry, t, cls) => `<ellipse class="${cls}" cx="${n(c[0])}" cy="${n(c[1])}" rx="${rx}" ry="${ry}" transform="rotate(${n(t)} ${n(c[0])} ${n(c[1])})"/>`;
  function front(ex, p) {
    const cx = 150, hy = p.h, sy = hy - 56 + (p.sy || 0), on = ex.m, sec = ex.m2 || [], back = !!ex.back;
    const c = m => on.includes(m) ? 'm1' : sec.includes(m) ? 'm2' : '';
    const pt = (q, s) => [cx + q[0] * s, q[1]];
    const blob = (pts, s, cls) => `<path class="${cls}" d="${smooth(pts.map(q => pt(q, s)))}"/>`;
    let legs = '', arms = '', mus = '';
    const J = { sy, hy, a: s => pt(p.a, s), e: s => pt(p.e, s) };
    for (const s of [-1, 1]) {
      const H = pt([10, hy], s), K = pt(p.k, s), A = pt(p.f, s), S = pt([22, sy + 3], s), E = pt(p.e, s), W = pt(p.a, s);
      const lp = [[-.1, 7, 7], [.2, 11, 11], [.6, 9.5, 9.5], [1.04, 6, 6]], sp = [[-.05, 6, 6], [.3, 8.5, 8.5], [.9, 4, 4], [1.05, 4, 4]];
      legs += shape(K, A, sp, 'sk') + `<ellipse class="shoe" cx="${n(A[0] + s * 2)}" cy="${n(A[1] + 3)}" rx="7" ry="6"/>` + shape(H, K, lp, 'sk') + shape(H, K, [[-.2, 8, 8], [.15, 12, 12], [.55, 11, 11]], 'sho');
      arms += shape(S, E, [[-.2, 5, 5], [.08, 8, 8], [.5, 7, 7], [1.06, 5, 5]], 'sk');
      if (c('biceps') && !back) arms += shape(S, E, [[.3, 5, 5], [.6, 6, 6], [.92, 4, 4]], c('biceps'));
      if (c('triceps') && back) arms += shape(S, E, [[.25, 5, 5], [.55, 6, 6], [.9, 4, 4]], c('triceps'));
      const dl = c('delts') || c('sidedelt') || c('reardelt');
      if (dl) arms += shape(S, E, [[-.22, 5, 5], [.05, 8, 8], [.35, 7, 7], [.56, 1.5, 1.5]], dl);
      arms += shape(E, W, [[-.06, 4.5, 4.5], [.28, 6, 6], [1, 3.4, 3.4]], 'sk') + dot(W, 5, 'sk');
      const y = v => sy + v;
      if (c('chest') && !back) mus += blob([[2, y(8)], [12, y(5)], [21, y(10)], [19, y(21)], [8, y(25)], [2, y(22)]], s, c('chest'));
      if (c('back') && back) mus += blob([[2, y(16)], [13, y(9)], [24, y(12)], [22, y(28)], [11, y(44)], [2, y(48)]], s, c('back'));
      if (c('traps') && back) mus += blob([[0, y(-12)], [5, y(-8)], [17, y(0)], [9, y(9)], [0, y(27)]], s, c('traps'));
      if (c('abs') && !back) mus += blob([[1, y(27)], [8, y(28)], [8, y(48)], [1, y(54)]], s, c('abs'));
      if (c('neck')) mus += blob([[1, y(-11)], [6, y(-11)], [7, y(-2)], [2, y(0)]], s, c('neck'));
    }
    const y = v => sy + v;
    const T = [[-6, y(-11)], [-9, y(-3)], [-23, y(1)], [-27, y(12)], [-21, y(34)], [-16, y(45)], [-19, y(60)], [0, y(66)], [19, y(60)], [16, y(45)], [21, y(34)], [27, y(12)], [23, y(1)], [9, y(-3)], [6, y(-11)]];
    const hx = y(-24);
    const head = `<ellipse class="sk" cx="150" cy="${n(hx)}" rx="9.5" ry="13"/>` + (back ? `<ellipse class="hair" cx="150" cy="${n(hx - 3)}" rx="10" ry="11"/>` : `<path class="hair" d="M139.5 ${n(hx - 1)}Q138 ${n(hx - 15)} 150 ${n(hx - 15)}T160.500 ${n(hx - 1)}Q159 ${n(hx - 8)} 150 ${n(hx - 8)}T139.5 ${n(hx - 1)}Z"/>`);
    const sh = `<path class="sho" d="${smooth([[-17, y(47)], [-20, y(60)], [-16, y(72)], [-6, y(74)], [0, y(70)], [6, y(74)], [16, y(72)], [20, y(60)], [17, y(47)]].map(q => pt(q, 1)))}"/>`;
    const torso = `<path class="sk" d="${smooth(T.map(q => pt(q, 1)))}"/>`;
    return (ex.bg ? ex.bg(J, p) : '') + (ex.armsBack ? arms : '') + legs + torso + mus + head + sh + (ex.armsBack ? '' : arms) + (ex.fg ? ex.fg(J, p) : '');
  }
  function draw(ex, t) {
    const F = ex.fr, p = lerpPose(F[0], F[1], t);
    const fl = ex.nofloor ? '' : '<path class="floor" d="M10 221H290"/>';
    return fl + (ex.v === 'f' ? front(ex, p) : side(ex, p));
  }
  /* фаза цикла: k 0..1 положение, up = усилие */
  function phase(ex, ms) {
    const con = ex.stat ? 1800 : 1100, ecc = ex.stat ? 1800 : 2200, h = 350, first = ex.eccFirst ? ecc : con, last = ex.eccFirst ? con : ecc;
    const T = first + last + 2 * h; let x = ms % T; const s = v => v * v * (3 - 2 * v);
    if (x < first) return [s(x / first), !ex.eccFirst]; x -= first; if (x < h) return [1, !ex.eccFirst]; x -= h;
    if (x < last) return [s(1 - x / last), !!ex.eccFirst]; return [0, !!ex.eccFirst];
  }
  const svg = (ex, t, cls = '') => `<svg class="fig ${cls}" viewBox="${ex.z || '0 0 300 230'}" aria-hidden="true">${draw(ex, t)}</svg>`;
  return { draw, phase, svg };
})();
/* Снаряды */
const EQ = {
  l: (x1, y1, x2, y2, c = 'mt') => `<path class="${c}" d="M${x1.toFixed(1)} ${y1.toFixed(1)}L${x2.toFixed(1)} ${y2.toFixed(1)}"/>`,
  pad: (x1, y1, x2, y2) => `<path class="pad" d="M${x1} ${y1}L${x2} ${y2}"/>`,
  plate: (p, r = 21) => `<circle class="pl" cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="${r}"/><circle class="pl2" cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="${r * .62}"/><circle class="hub" cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="4"/>`,
  db: (p, ang = 0) => `<g transform="translate(${p[0].toFixed(1)} ${p[1].toFixed(1)}) rotate(${ang})"><path class="mt" d="M-9 0H9"/><rect class="pl" x="-16" y="-8" width="8" height="16" rx="2.500"/><rect class="pl" x="8" y="-8" width="8" height="16" rx="2.500"/></g>`,
  dbEnd: p => `<circle class="pl" cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="9"/><circle class="hub" cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="3"/>`,
  cable: (x, y, p) => `<path class="cb" d="M${x} ${y}L${p[0].toFixed(1)} ${p[1].toFixed(1)}"/><circle class="hub" cx="${x}" cy="${y}" r="5"/>`,
  tower: x => `<path class="mt" d="M${x} 8V221"/><rect class="stk" x="${x - 9}" y="120" width="18" height="98" rx="2"/>`
};
