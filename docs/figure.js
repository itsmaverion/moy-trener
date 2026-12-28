/* фаза цикла: k 0..1 положение, up = усилие */
function phase(ex, ms) {
  const con = ex.stat ? 1800 : 1100, ecc = ex.stat ? 1800 : 2200, h = 350, first = ex.eccFirst ? ecc : con, last = ex.eccFirst ? con : ecc;
  const T = first + last + 2 * h; let x = ms % T; const s = v => v * v * (3 - 2 * v);
  if (x < first) return [s(x / first), !ex.eccFirst]; x -= first; if (x < h) return [1, !ex.eccFirst]; x -= h;
  if (x < last) return [s(1 - x / last), !!ex.eccFirst]; return [0, !!ex.eccFirst];
}
