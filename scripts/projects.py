"""Картинки и тексты выполненных проектов из src/projects.json (карточки собирает scripts/build.py).

    python3 scripts/projects.py            # обновить тексты pj_* в src/strings.json
    python3 scripts/projects.py --images DIR  # ещё и сделать картинки из DIR/<shot>.jpg (полные и превью)

Картинки лежат в site/assets/img/projects/: <key>-<n>.webp (для просмотра) и <key>-t.webp (превью карточки).
После этого запустите python3 scripts/build.py.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT / "site/assets/img/projects"


def images(src):
    from PIL import Image
    IMG.mkdir(parents=True, exist_ok=True)
    for p in projects:
        for n, shot in enumerate(p["shots"], 1):
            im = Image.open(pathlib.Path(src) / f"{shot}.jpg").convert("RGB")
            if im.width > 1600:
                im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
            im.save(IMG / f"{p['key']}-{n}.webp", quality=82, method=6)
            if n == 1:  # превью 16:10, верх страницы
                w = im.width; h = min(im.height, round(w * 10 / 16))
                t = im.crop((0, 0, w, h)).resize((720, round(720 * h / w)), Image.LANCZOS)
                t.save(IMG / f"{p['key']}-t.webp", quality=80, method=6)


projects = json.loads((ROOT / "src/projects.json").read_text(encoding="utf-8"))
if "--images" in sys.argv:
    images(sys.argv[sys.argv.index("--images") + 1])

s_path = ROOT / "src/strings.json"
strings = json.loads(s_path.read_text(encoding="utf-8"))
strings = {k: v for k, v in strings.items() if not k.startswith("pj_")}
for p in projects:
    strings[f"pj_{p['key']}_cat"] = p["cat"]
    strings[f"pj_{p['key']}_desc"] = p["desc"]
s_path.write_text("{\n" + ",\n".join(f"  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}"
                                     for k, v in strings.items()) + "\n}\n", encoding="utf-8")
print(f"{len(projects)} projects")
