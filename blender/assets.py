"""Готовые кадры → картинки приложения: python assets.py <кадры> <блюда> <продукты>"""
import sys, os, glob, json
from PIL import Image
fr, me, fo = sys.argv[1:4]; O = os.path.dirname(os.path.abspath(__file__)) + '/../src/img/'; [os.makedirs(O + d, exist_ok=True) for d in ('ex', 'm', 'f')]
THUMB = dict(squat=14, goblet=15, rdl=16, lunge=17, split=16, curl=13, hammer=13, latraise=17, chintuck=19, hipthrust=17, kneeraise=17, birddog=19, deadbug=19, pullup=15, pulldown=12, backext=10)
total = 0
for id in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/ex.json')):
    F = sorted(glob.glob(f'{fr}/{id}_*.png')); n = 1 if id == 'plank' else 20
    if len(F) < n: print('нет кадров', id, len(F)); continue
    I = [Image.open(f).convert('RGB') for f in F]; z = I[0].width; W = Image.new('RGB', (z * min(5, n), z * -(-n // 5)))
    for i, m in enumerate(I): W.paste(m, (i % 5 * z, i // 5 * z))
    W.save(f'{O}ex/{id}.webp', quality=88, method=6); I[0 if n == 1 else THUMB.get(id, 10)].resize((252, 252), Image.LANCZOS).save(f'{O}ex/{id}-t.webp', quality=85, method=6)
for d, s, w, q in ((me, 'm', 880, 84), (fo, 'f', 252, 86)):
    for f in glob.glob(d + '/*.png'): m = Image.open(f).convert('RGB'); m.resize((w, round(w * m.height / m.width)), Image.LANCZOS).save(f'{O}{s}/{os.path.basename(f)[:-4]}.webp', quality=q, method=6)
for s in ('ex', 'm', 'f'): L = glob.glob(O + s + '/*'); print(s, len(L), round(sum(map(os.path.getsize, L)) / 1e6, 2), 'МБ')
