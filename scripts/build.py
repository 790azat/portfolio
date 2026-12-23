"""Собирает сайт на трёх языках: главная (src/home.html), страницы услуг (src/services.json) и работы (src/projects.json) в общей обёртке src/base.html.

    python3 scripts/build.py          # записать site/index.html (hy), site/ru/index.html, site/en/index.html
    python3 scripts/build.py --check  # только проверить, что собранные файлы совпадают с шаблоном

Тексты правятся в src/strings.json и src/services.json (у каждого текста три языка).
Готовые HTML-файлы лежат в site/ и выкладываются как есть.
"""
import html
import json
import pathlib
import re
import sys
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
BASE = "https://evnweb.am/"

# язык: (папка, подпись в переключателе, og:locale)
LANGS = {
    "hy": ("", "Հայ", "hy_AM"),
    "ru": ("ru/", "Рус", "ru_RU"),
    "en": ("en/", "Eng", "en_US"),
}

# Иконки кнопок: в каждой кнопке сначала иконка, потом текст
ICONS = {
    "restaurant-website": '<path d="M7 3v18M4 3v5a3 3 0 0 0 6 0V3M17 21v-7M17 14c-2 0-3-2-3-5s1.2-6 3-6v11Z"/>',
    "hotel-website": '<path d="M3 5v14M3 15h18v4M21 15v-2a4 4 0 0 0-4-4h-6v6"/><circle cx="7" cy="11" r="2"/>',
    "online-shop": '<path d="M2 4h3l2.5 11H18l2.5-8H6"/><circle cx="9" cy="19.5" r="1.5"/><circle cx="17" cy="19.5" r="1.5"/>',
    "online-booking": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M9 15.5l2 2 4-4"/>',
    "mobile-apps": '<rect x="6" y="2" width="12" height="20" rx="2.5"/><path d="M11 18.5h2"/>',
    "insta": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.2 6.8h.01"/>',
    "services": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 12.5h18"/>',
    "systems": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
    "faq": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.3a2.6 2.6 0 1 1 3.7 2.4c-.8.4-1.2.9-1.2 1.8M12 16.8h.01"/>',
    "ask": '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5Z"/>',
    "send": '<path d="M22 2 11 13"/><path d="M22 2 15 22l-4-9-9-4 20-7Z"/>',
    "eye": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
    "grid": '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    "open": '<path d="M14 4h6v6"/><path d="M20 4 10 14"/><path d="M19 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h5"/>',
    "pdf": '<path d="M14 2H6a1 1 0 0 0-1 1v18a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V7l-5-5Z"/><path d="M14 2v5h5M12 11v6M9 14.5l3 3 3-3"/>',
    "phone": '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2Z"/>',
}
# width/height — размер по умолчанию: без них иконка без стилей растягивается на всю ширину
ICONS = {f"i_{k}": f'<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{v}</svg>' for k, v in ICONS.items()}
TG_ICON = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M21.9 4.3 18.8 19c-.2 1-.9 1.3-1.7.8l-4.6-3.4-2.2 2.1c-.3.3-.5.5-1 .5l.3-4.7 8.6-7.8c.4-.3-.1-.5-.6-.2L6.9 13 '
           '2.4 11.6c-1-.3-1-1 .2-1.5L20.5 3.2c.8-.3 1.6.2 1.4 1.1Z"/></svg>')

# Армянская версия на главной: если человек раньше выбрал русский или английский, сразу открываем его язык.
REDIRECT = ("<script>try{var l=localStorage.getItem('lang');if(l==='ru'||l==='en')location.replace('/'+l+'/'+location.hash)}catch(e){}</script>\n")


# Шрифты, которые нужны первому экрану: подгружаем заранее, чтобы текст не «прыгал»
PRELOAD = {
    "hy": ["NotoSansArmenian-var-armenian", "Manrope-var-latin"],
    "ru": ["montserrat-800-cyrillic", "Manrope-var-cyrillic"],
    "en": ["montserrat-800-latin", "Manrope-var-latin"],
}

# Услуги для разметки schema.org (без цен: Азат 2026-12-17 попросил нигде не указывать цены)
OFFERS = ["p1_h", "p2_h", "p3_h", "p4_h", "p5_h", "p6_h", "sys1_h", "sys2_h", "sys3_h", "sys4_h", "sys5_h",
          "sys6_h", "sys7_h", "sys8_h", "sys9_h"]

# Сколько вопросов в блоке #faq (ключи faq1_q/faq1_a … в strings.json)
FAQ_COUNT = 7


def webp_size(path):
    """Ширина и высота картинки WebP (VP8, VP8L, VP8X) по заголовку файла."""
    b = path.read_bytes()[:30]
    kind = b[12:16]
    if kind == b"VP8 ":
        return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF
    if kind == b"VP8L":
        v = int.from_bytes(b[21:25], "little")
        return (v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1
    if kind == b"VP8X":
        return int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1
    return None


def add_img_sizes(page, folder):
    """Проставляет width/height картинкам: браузер заранее знает размер, страница не сдвигается при загрузке."""
    def fix(m):
        tag, src = m.group(0), m.group(1)
        src = src.split("?")[0]
        if " width=" in tag or not src.endswith(".webp"):
            return tag
        size = webp_size((SITE / folder / src).resolve())
        return tag[:-1] + f' width="{size[0]}" height="{size[1]}">' if size else tag
    return re.sub(r'<img [^>]*?src="([^"]+)"[^>]*>', fix, page)


def jsonld(lang, strings, url):
    t = lambda k: strings[k][lang]
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "ProfessionalService",
                "@id": BASE + "#business",
                "name": "EVNWEB",
                "url": url,
                "logo": BASE + "assets/img/logo-180.png",
                "image": BASE + "assets/img/og.png",
                "description": t("ld_desc"),
                "telephone": "+37493401179",
                "email": "vip.azatazat@gmail.com",
                "founder": {"@type": "Person", "name": t("ld_person")},
                "address": {"@type": "PostalAddress", "addressLocality": t("ld_city"), "addressCountry": "AM"},
                "geo": {"@type": "GeoCoordinates", "latitude": 40.1792, "longitude": 44.4991},
                "areaServed": [{"@type": "City", "name": "Yerevan"}, {"@type": "Country", "name": "Armenia"}],
                "availableLanguage": ["hy", "ru", "en"],
                "sameAs": ["https://t.me/+37493401179", "https://www.instagram.com/evnweb/",
                           "https://www.facebook.com/1347280171803827"],
                "contactPoint": {"@type": "ContactPoint", "telephone": "+37493401179", "contactType": "customer service",
                                 "availableLanguage": ["Armenian", "Russian", "English"]},
                "hasOfferCatalog": {
                    "@type": "OfferCatalog",
                    "name": t("ld_catalog"),
                    "itemListElement": [
                        {"@type": "Offer", "itemOffered": {"@type": "Service", "name": t(key)}}
                        for key in OFFERS
                    ],
                },
            },
            {"@type": "WebSite", "@id": BASE + "#website", "url": BASE, "name": "EVNWEB", "inLanguage": ["hy", "ru", "en"],
             "publisher": {"@id": BASE + "#business"}},
            {"@type": "WebPage", "url": url, "name": t("title"), "description": t("description"), "inLanguage": lang,
             "isPartOf": {"@id": BASE + "#website"}, "about": {"@id": BASE + "#business"}},
            # Блок «Частые вопросы» на странице: те же вопросы и ответы для поиска (FAQPage)
            {"@type": "FAQPage", "url": url, "inLanguage": lang, "mainEntity": [
                {"@type": "Question", "name": t(f"faq{i}_q"),
                 "acceptedAnswer": {"@type": "Answer", "text": t(f"faq{i}_a")}}
                for i in range(1, FAQ_COUNT + 1)
            ]},
        ],
    }
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/ld+json">{body}</script>'



SERVICES = json.loads((ROOT / "src/services.json").read_text(encoding="utf-8"))
PROJECTS = json.loads((ROOT / "src/projects.json").read_text(encoding="utf-8"))
HOME_WORKS = ["nf", "star", "iw", "s42", "dg", "fs"]          # шесть работ на главной
CASES = [("star", 1), ("nf", 2), ("s42", 3)]                  # подробные разборы на странице работ
STEPS = ('<ol class="steps">' + "".join(f'<li><h3>{{{{s{i}_h}}}}</h3><p>{{{{s{i}_p}}}}</p></li>' for i in range(1, 5)) + "</ol>")
esc = html.escape


def phone_src(path, lang):
    """Экраны записи есть на армянском и русском, экраны приложения на трёх языках."""
    if "{l}" not in path:
        return path
    own = path.replace("{l}", lang)
    return own if (SITE / "assets/img" / own).exists() else path.replace("{l}", "ru")


def art(s, lang):
    """Иллюстрация услуги: окно сайта с телефоном или три телефона на цветном поле."""
    img = lambda p: f'<img src="{{{{root}}}}assets/img/{p}" alt="">'
    b, p = s["toast"][lang]
    note = f'<div class="note note--1"><b>{esc(b)}</b><span>{esc(p)}</span></div>'
    if s.get("phones"):
        body = "".join(f'<div class="phone">{img(phone_src(x, lang))}</div>' for x in s["phones"])
        return f'<div class="art art--three art--{s["tone"]}" aria-hidden="true">{body}{note}</div>'
    return (f'<div class="art art--{s["tone"]}" aria-hidden="true"><div class="win">{img(s["browser"])}</div>'
            f'<div class="phone">{img(s["phone"])}</div>{note}</div>')


def tile(s, lang, full=False):
    imgs = [phone_src(x, lang) for x in s["phones"][:2]] if s.get("phones") else [s["phone"]]
    shots = "".join(f'<span class="phone"><img src="{{{{root}}}}assets/img/{x}" alt="" loading="lazy"></span>' for x in imgs)
    # на главной в карточке ещё и список: что получает этот бизнес
    feats = '<ul class="tile__list">' + "".join(f'<li>{esc(f[lang][0])}</li>' for f in s["feats"][:4]) + "</ul>" if full else ""
    return (f'    <a class="tile tile--{s["tone"]}" href="{{{{base}}}}{s["slug"]}/"><h3>{esc(s["name"][lang])}</h3><p>{esc(s["short"][lang])}</p>{feats}'
            f'<span class="tile__go">{{{{i_eye}}}}{{{{b_more}}}}</span><span class="tile__art" aria-hidden="true">{shots}</span></a>')


def work(p, level="h3"):
    k = p["key"]
    cap = f'{p["name"]} · {{{{pj_{k}_cat}}}}'
    full = lambda n: f"{{{{root}}}}assets/img/projects/{k}-{n}.webp"
    extra = "".join(f'<button hidden data-full="{full(n)}" data-cap="{cap}" aria-label="{cap}"></button>' for n in range(2, len(p["shots"]) + 1))
    live = f'<a class="link" href="https://{p["domain"]}/" target="_blank" rel="noopener">{{{{i_open}}}}{{{{w_live}}}}</a>' if p.get("live") else ""
    return (f'    <article class="work" data-g><button class="work__shot" data-full="{full(1)}" data-cap="{cap}" aria-label="{cap}">'
            f'<img src="{{{{root}}}}assets/img/projects/{k}-t.webp" alt="{cap}" loading="lazy"></button>{extra}'
            f'<{level}>{p["name"]}</{level}><p class="work__cat">{{{{pj_{k}_cat}}}}</p><p>{{{{pj_{k}_desc}}}}</p>{live}</article>')


def service_page(s, lang):
    a, em, z = s["h1"][lang]
    feats = "".join(f"<li><h3>{esc(f[lang][0])}</h3><p>{esc(f[lang][1])}</p></li>" for f in s["feats"])
    faq = "".join(f'<details class="faq__item"{" open" if i == 0 else ""}><summary><h3>{esc(f[lang][0])}</h3></summary><p>{esc(f[lang][1])}</p></details>'
                  for i, f in enumerate(s["faq"]))
    pdf = f'<a class="link" href="{{{{root}}}}docs/{s["pdf"]}" target="_blank">{{{{i_pdf}}}}{{{{s_pdf}}}}</a>' if s["pdf"] else ""
    shots = ""
    if s["shots"]:
        cells = "".join(f'<figure><button data-full="{{{{root}}}}assets/img/{full}" data-cap="{{{{{cap}}}}}" aria-label="{{{{{cap}}}}}">'
                        f'<img src="{{{{root}}}}assets/img/{prev}" alt="{{{{{cap}}}}}" loading="lazy"></button><figcaption>{{{{{cap}}}}}</figcaption></figure>'
                        for full, prev, cap in s["shots"])
        shots = (f'<section class="section section--soft"><div class="wrap"><div class="head"><h2>{{{{s_look}}}}</h2><p>{{{{s_demo}}}}</p></div>'
                 f'<div class="shots" data-g>{cells}</div></div></section>\n')
    works = "\n".join(work(next(p for p in PROJECTS if p["key"] == k)) for k in s["projects"])
    others = "\n".join(tile(o, lang) for o in SERVICES if o is not s)
    return (f'<section class="hero hero--sub"><div class="wrap hero__in"><div class="hero__text">\n'
            f'<nav class="crumbs"><a href="{{{{home}}}}">{{{{n_home}}}}</a><span aria-hidden="true">/</span><span>{esc(s["name"][lang])}</span></nav>\n'
            f'<h1>{esc(a)}<em>{esc(em)}</em>{esc(z)}</h1><p class="hero__lead">{esc(s["lead"][lang])}</p>\n'
            f'<div class="hero__cta"><a class="btn" href="#lead">{{{{i_ask}}}}{{{{lead_btn}}}}</a><a class="btn btn--line" href="https://t.me/+37493401179" target="_blank" rel="noopener">{{{{tg_icon}}}}Telegram</a></div>{pdf}\n'
            f'</div>{art(s, lang)}</div></section>\n'
            f'<section class="section"><div class="wrap"><div class="head"><h2>{{{{s_feats}}}}</h2></div><ul class="feats feats--{s["tone"]}">{feats}</ul></div></section>\n'
            f'{shots}'
            f'<section class="section"><div class="wrap"><div class="head"><h2>{{{{steps_title}}}}</h2><p>{{{{steps_lead}}}}</p></div>{STEPS}</div></section>\n'
            f'<section class="section section--soft"><div class="wrap"><div class="head"><h2>{{{{s_exist}}}}</h2></div><div class="works">\n{works}\n</div>'
            f'<p class="more"><a class="btn btn--line" href="{{{{works_url}}}}">{{{{i_grid}}}}{{{{w_all}}}}</a></p></div></section>\n'
            f'<section class="section section--faq" id="faq"><div class="wrap faq"><div><h2>{{{{faq_title}}}}</h2><p>{{{{faq_lead}}}}</p></div><div>{faq}</div></div></section>\n'
            f'<section class="section section--last"><div class="wrap"><div class="head"><h2>{{{{s_other}}}}</h2></div><div class="tiles tiles--4">\n{others}\n</div></div></section>\n')


def works_page():
    cases = ""
    for k, n in CASES:
        p = next(x for x in PROJECTS if x["key"] == k)
        cap = f'{p["name"]} · {{{{pj_{k}_cat}}}}'
        shots = "".join(f'<button{" hidden" if i > 1 else ""} data-full="{{{{root}}}}assets/img/projects/{k}-{i}.webp" data-cap="{cap}" aria-label="{cap}">'
                        + (f'<img src="{{{{root}}}}assets/img/projects/{k}-1.webp" alt="{cap}">' if i == 1 else "") + "</button>"
                        for i in range(1, len(p["shots"]) + 1))
        live = f'<a class="link" href="https://{p["domain"]}/" target="_blank" rel="noopener">{{{{i_open}}}}{{{{w_live}}}}</a>' if p.get("live") else ""
        cases += (f'<article class="case"><div class="case__shot" data-g>{shots}</div><div><h3>{p["name"]}</h3><p class="work__cat">{{{{pj_{k}_cat}}}}</p>'
                  f'<h4>{{{{c_task}}}}</h4><p>{{{{c{n}_t}}}}</p><h4>{{{{c_done}}}}</h4><ul>'
                  + "".join(f"<li>{{{{c{n}_{i}}}}}</li>" for i in range(1, 5)) + f"</ul>{live}</div></article>\n")
    rest = "\n".join(work(p) for p in PROJECTS if p["key"] not in dict(CASES))
    return (f'<section class="section section--page"><div class="wrap"><nav class="crumbs"><a href="{{{{home}}}}">{{{{n_home}}}}</a><span aria-hidden="true">/</span><span>{{{{n_works}}}}</span></nav>'
            f'<div class="head"><h1>{{{{w_title}}}}</h1><p>{{{{w_lead}}}}</p></div></div></section>\n'
            f'<section class="section section--soft"><div class="wrap"><div class="head"><h2>{{{{c_title}}}}</h2></div>{cases}</div></section>\n'
            f'<section class="section"><div class="wrap"><div class="head"><h2>{{{{i_grid}}}}{{{{w_all}}}}</h2></div><div class="works">\n{rest}\n</div></div></section>\n')


def page_jsonld(kind, s, lang, strings, url, name):
    """Разметка внутренних страниц: хлебные крошки, а у услуг ещё Service и FAQ."""
    graph = [{"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": strings["n_home"][lang], "item": BASE + LANGS[lang][0]},
        {"@type": "ListItem", "position": 2, "name": name, "item": url}]}]
    if s:
        graph += [{"@type": "Service", "name": s["name"][lang], "description": s["desc"][lang], "url": url, "areaServed": {"@type": "Country", "name": "Armenia"},
                   "provider": {"@type": "ProfessionalService", "@id": BASE + "#business", "name": "EVNWEB", "telephone": "+37493401179", "url": BASE}},
                  {"@type": "FAQPage", "inLanguage": lang, "mainEntity": [
                      {"@type": "Question", "name": f[lang][0], "acceptedAnswer": {"@type": "Answer", "text": f[lang][1]}} for f in s["faq"]]}]
    body = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/ld+json">{body}</script>'


def build():
    base_tpl = (ROOT / "src/base.html").read_text(encoding="utf-8")
    home_tpl = (ROOT / "src/home.html").read_text(encoding="utf-8")
    strings = json.loads((ROOT / "src/strings.json").read_text(encoding="utf-8"))
    for key, tr in strings.items():
        missing = set(LANGS) - set(tr)
        if missing:
            sys.exit(f"strings.json: у ключа {key} нет перевода {sorted(missing)}")

    routes = [("", "home", None)] + [(s["slug"] + "/", "service", s) for s in SERVICES] + [("works/", "works", None)]
    pages, urls = {}, ""
    for path, kind, s in routes:
        alternates = "\n".join(f'<link rel="alternate" hreflang="{code}" href="{BASE}{d}{path}">' for code, (d, _, _) in LANGS.items())
        alternates += f'\n<link rel="alternate" hreflang="x-default" href="{BASE}{path}">'
        xlinks = "".join(f'<xhtml:link rel="alternate" hreflang="{code}" href="{BASE}{d}{path}"/>' for code, (d, _, _) in LANGS.items())
        xlinks += f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE}{path}"/>'
        for lang, (folder, _, locale) in LANGS.items():
            t = lambda k: strings[k][lang]
            here = folder + path
            root = "../" * here.count("/")
            base = root + folder                    # корень языковой версии
            home = base or "./"
            url = BASE + here
            switcher = '<div class="lang">' + "".join(
                f'<a href="{(root + d + path) or "./"}" hreflang="{code}" lang="{code}" data-lang="{code}"'
                + (' class="on" aria-current="page"' if code == lang else "") + f">{label}</a>"
                for code, (d, label, _) in LANGS.items()) + "</div>"
            anchor = "" if kind == "home" else home
            nav = (f'<a href="{anchor}#services">{ICONS["i_services"]}{t("n_services")}</a><a href="{base}works/"{" aria-current=page" if kind == "works" else ""}>{ICONS["i_grid"]}{t("n_works")}</a>'
                   f'<a href="{anchor}#systems">{ICONS["i_systems"]}{t("n_systems")}</a><a href="{anchor if kind != "service" else ""}#faq">{ICONS["i_faq"]}{t("n_faq")}</a>')
            if kind == "home":
                title, desc, og, content = t("title"), t("description"), t("og_description"), home_tpl
                ld = jsonld(lang, strings, url)
            elif kind == "works":
                title, desc, content = t("wp_title"), t("wp_desc"), works_page()
                og, ld = desc, page_jsonld(kind, None, lang, strings, url, t("n_works"))
            else:
                title, desc, content = s["title"][lang], s["desc"][lang], service_page(s, lang)
                og, ld = desc, page_jsonld(kind, s, lang, strings, url, s["name"][lang])
            values = {
                "lang": lang, "root": root, "base": base, "home": home, "url": url, "og_locale": locale,
                "works_url": base + "works/", "nav": nav, "p_title": esc(title), "p_desc": esc(desc), "p_og": esc(og),
                "alternates": alternates, "switcher": switcher, "tg_icon": TG_ICON, **ICONS, "steps": STEPS,
                "video_lang": "hy" if lang == "hy" else "ru",  # английской озвучки нет
                "redirect": REDIRECT if lang == "hy" and kind == "home" else "",
                "og_alternates": "\n".join(f'<meta property="og:locale:alternate" content="{loc}">'
                                           for code, (_, _, loc) in LANGS.items() if code != lang),
                "preload": "\n".join(f'<link rel="preload" href="{root}assets/fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>'
                                     for f in PRELOAD[lang]),
                "jsonld": ld, "content": content,
                "tiles": "\n".join(tile(x, lang, full=True) for x in SERVICES),
                "works6": "\n".join(work(next(p for p in PROJECTS if p["key"] == k)) for k in HOME_WORKS),
                "foot_services": "".join(f'<a href="{base}{x["slug"]}/">{ICONS["i_" + x["slug"]]}{esc(x["name"][lang])}</a>' for x in SERVICES),
            }

            def sub(m):
                key, flt = m.group(1), m.group(2)
                if key in values:
                    return values[key]
                if key not in strings:
                    sys.exit(f"{path or 'home'}: ключа {key} нет в strings.json")
                text = strings[key][lang]
                return urllib.parse.quote(text, safe="!") if flt == "url" else esc(text)

            out = base_tpl
            for _ in range(4):                      # куски страницы сами содержат {{ключи}}
                out = re.sub(r"\{\{(\w+)(?:\|(\w+))?\}\}", sub, out)
            if s:                                   # на странице услуги тип бизнеса уже выбран
                out = out.replace(f'<option value="{s["form"]}">', f'<option value="{s["form"]}" selected>')
            pages[SITE / here / "index.html"] = add_img_sizes(out, here)
            pr = {"home": "1.0", "service": "0.9", "works": "0.7"}[kind]
            urls += f"\n<url><loc>{url}</loc>{xlinks}<changefreq>weekly</changefreq><priority>{pr}</priority></url>"

    pages[SITE / "sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                                   '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
                                   f'{urls}\n</urlset>\n')
    return pages


if __name__ == "__main__":
    pages = build()
    if "--check" in sys.argv:
        stale = [str(p.relative_to(ROOT)) for p, text in pages.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
        if stale:
            sys.exit("Не пересобраны (запустите python3 scripts/build.py): " + ", ".join(stale))
        print("OK: языковые версии совпадают с шаблоном")
    else:
        for path, text in pages.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            print("записан", path.relative_to(ROOT))
