#!/usr/bin/env python3
"""Генератор документации «Ясность». Markdown → статический HTML в site/."""
import html, json, os, re, shutil
from pathlib import Path
import markdown
from markdown.extensions.toc import slugify

TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
    ["a","b","v","g","d","e","e","zh","z","i","i","k","l","m","n","o","p","r","s","t","u","f","kh","ts","ch","sh","shch","","y","","e","iu","ia"]))

def slug_ru(value, separator):
    value = "".join(TR.get(c, c) for c in value.lower())
    return slugify(value, separator)
from pygments import highlight
from pygments.lexers import get_lexer_by_name, TextLexer
from pygments.formatters import HtmlFormatter

ROOT = Path(__file__).parent
SRC, OUT, ASSETS = ROOT / "content", ROOT / "site", ROOT / "assets"
FAVICON_V = "zrachok"  # cache-busting для иконок вкладки: меняйте при смене знака
REPO = "Nyrokume/yasnost-docs"

NAV = [
    ("Обзор", ["index", "can"]),
    ("Установка", ["install", "https", "install-client", "update", "requirements"]),
    ("Работа в консоли", ["console", "roles", "role-owner", "role-manager", "role-security", "role-employee", "policies"]),
    ("Клиент на компьютере", ["client"]),
    ("Приватность и закон", ["privacy", "law"]),
    ("Безопасность", ["security"]),
    ("Устройство системы", ["architecture", "data-flow", "versions"]),
    ("API", ["api"]),
    ("Версии и изменения", ["release", "roadmap"]),
    ("Вопросы", ["faq"]),
]

# Старые адреса страниц → новые: внешние ссылки не должны ломаться
REDIRECTS = {
    "functions": "can", "simple-mode": "can",
    "how": "architecture", "foundation": "architecture",
    "data-pipeline": "data-flow",
    "examples": "policies",
    "spec": "requirements", "platforms": "requirements",
    "deploy": "install", "installer": "install",
    "sources": "law",
}

def _ico(inner):
    return ('<svg aria-hidden="true" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + inner + '</g></svg>')

GROUP_ICONS = {
    "Обзор": _ico('<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>'),
    "Установка": _ico('<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/>'),
    "Работа в консоли": _ico('<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>'),
    "Клиент на компьютере": _ico('<rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8"/><path d="M12 17v4"/>'),
    "Приватность и закон": _ico('<path d="M12 3 4 6v6c0 5 3.4 8.4 8 9 4.6-.6 8-4 8-9V6l-8-3Z"/><path d="m9 12 2 2 4-4"/>'),
    "Безопасность": _ico('<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>'),
    "Устройство системы": _ico('<line x1="6" y1="3" x2="6" y2="15"/><circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/>'),
    "API": _ico('<path d="m8 7-5 5 5 5"/><path d="m16 7 5 5-5 5"/><path d="m14 4-4 16"/>'),
    "Версии и изменения": _ico('<circle cx="12" cy="12" r="10"/><path d="M12 7v5l3 2"/>'),
    "Вопросы": _ico('<circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>'),
}

def parse(path):
    raw = path.read_text(encoding="utf-8")
    meta, body = {}, raw
    if raw.startswith("---"):
        _, fm, body = raw.split("---", 2)
        for line in fm.strip().splitlines():
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, body.strip() + "\n"

FENCE = re.compile(r"^```([\w+-]*)[ \t]*([^\n]*)\n(.*?)^```[ \t]*$", re.M | re.S)
LABELS = {"text": "", "bash": "bash", "sh": "bash", "powershell": "PowerShell", "yaml": "YAML", "json": "JSON",
          "sql": "SQL", "go": "Go", "proto": "Protobuf", "toml": "TOML", "http": "HTTP"}

def stash_blocks(body, store):
    def repl(m):
        lang, title, code = m.group(1) or "text", m.group(2).strip(), m.group(3)
        key = f"XBLOCKX{len(store)}X"
        if lang == "mermaid":
            store[key] = (f'<figure class="diagram"><div class="diagram-scroll" tabindex="0" role="region" aria-label="Диаграмма: {html.escape(title or 'схема', quote=True)}"><pre class="mermaid" data-src="{html.escape(code, quote=True)}">'
                          f'{html.escape(code)}</pre></div>' + (f'<figcaption>{html.escape(title)}</figcaption>' if title else "") + "</figure>")
        else:
            try:
                lexer = get_lexer_by_name(lang)
            except Exception:
                lexer = TextLexer()
            hl = highlight(code, lexer, HtmlFormatter(nowrap=True))
            label = title or LABELS.get(lang, lang)
            head = (f'<div class="code-h"><span>{html.escape(label)}</span>'
                    f'<button class="copy" type="button" aria-label="Скопировать код" data-tip="Скопировать код"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><rect x="8.5" y="8.5" width="11" height="11" rx="2.2" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M15.5 8.5V6.7a2.2 2.2 0 0 0-2.2-2.2H6.7a2.2 2.2 0 0 0-2.2 2.2v6.6a2.2 2.2 0 0 0 2.2 2.2h1.8" fill="none" stroke="currentColor" stroke-width="1.7"/></svg><svg class="i-ok" viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></svg></button></div>')
            store[key] = f'<div class="code">{head}<pre tabindex="0" role="region" aria-label="Код: {html.escape(label or lang, quote=True)}"><code class="language-{lang}">{hl}</code></pre></div>'
        return f"\n\n{key}\n\n"
    return FENCE.sub(repl, body)

def strip_tags(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()

def href_of(s):
    return "./" if s == "index" else f"{s}.html"

# Подвал один на все страницы: колонки разделов строятся из того же NAV, что и боковое меню.
LANDING = "https://nyrokume.github.io/yasnost-landing/"
# Разделы «Версии и изменения» и «Вопросы» стоят в колонке «Справка», поэтому в колонках разделов их нет.
FOOT_OTHER_GROUPS = {"Версии и изменения", "Вопросы"}
FOOT_COLS = [
    ["Обзор", "Установка"],
    ["Работа в консоли"],
    ["Клиент на компьютере", "Приватность и закон", "Безопасность", "Устройство системы", "API"],
]
# Тот же список, что PAGES в yasnost-landing: src/lib/links.ts.
LANDING_PAGES = [
    ("features.html", "Возможности"),
    ("security.html", "Безопасность и данные"),
    ("install.html", "Установка"),
    ("faq.html", "Частые вопросы"),
]
FOOT_PHRASE = "Открытый учёт рабочего времени. Данные и снимки экрана хранятся на вашем сервере."
FOOT_LEGAL = "Пояснения о законе не заменяют консультацию юриста"

def footer_html(pages):
    groups = dict(NAV)
    placed = [g for col in FOOT_COLS for g in col]
    assert sorted(placed + list(FOOT_OTHER_GROUPS)) == sorted(groups), "подвал: разделы NAV и колонки разошлись"
    def label(s):
        return html.escape(pages[s]["meta"].get("nav", pages[s]["meta"]["title"]))
    cols = []
    for col in FOOT_COLS:
        parts = ['<div class="foot-col">']
        for g in col:
            parts.append(f'<div class="foot-g"><p class="foot-ct">{html.escape(g)}</p><ul>')
            for s in groups[g]:
                # единственная страница с тем же названием, что и раздел (API): ссылка — сам заголовок, без повтора
                if len(groups[g]) == 1 and label(s) == html.escape(g):
                    parts[-1] = f'<div class="foot-g"><p class="foot-ct"><a href="{href_of(s)}">{label(s)}</a></p><ul>'
                    continue
                parts.append(f'<li><a href="{href_of(s)}">{label(s)}</a></li>')
            parts.append("</ul></div>")
        parts.append("</div>")
        cols.append("".join(parts))
    other = [
        (LANDING, "О продукте", False),
        *[(LANDING + page, html.escape(title), False) for page, title in LANDING_PAGES],
        (href_of(groups["Версии и изменения"][0]), "Версии и изменения", False),
        (href_of("faq"), label("faq"), False),
        (LANDING + "license.html", "Лицензионное соглашение", False),
        (f"https://github.com/{REPO}", "Исходный код документации", True),
    ]
    items = "".join(
        f'<li><a href="{h}"' + (' target="_blank" rel="noopener"' if ext else "") + f'>{t}</a></li>'
        for h, t, ext in other)
    cols.append(f'<div class="foot-col"><div class="foot-g"><p class="foot-ct">Справка</p><ul>{items}</ul></div></div>')
    return (
        '<footer class="foot"><div class="foot-in"><div class="foot-grid">'
        '<div class="foot-brand"><a class="brand" href="./"><img src="assets/mark.svg" alt="" width="28" height="28">'
        f'<span class="brand-n">Ясность</span></a><p class="foot-note">{FOOT_PHRASE}</p></div>'
        '<nav class="foot-cols" aria-label="Разделы документации">' + "".join(cols) + "</nav>"
        '</div><div class="foot-bottom"><p>© 2026 Nyrokume Studio</p>'
        f'<p>{FOOT_LEGAL}</p></div></div></footer>'
    )

REDIRECT_TPL = """<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><title>Страница переехала · Ясность</title>
<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url={to}">
<link rel="canonical" href="https://nyrokume.github.io/yasnost-docs/{to}">
<script>location.replace("{to}"+location.hash)</script></head>
<body><p>Страница переехала: <a href="{to}">{to}</a>.</p></body></html>
"""

def check_site(order):
    """Сборка падает, если в готовом сайте есть битая ссылка, картинка или якорь."""
    from html.parser import HTMLParser
    class P(HTMLParser):
        def __init__(s):
            super().__init__(); s.ids, s.refs = set(), []
        def handle_starttag(s, tag, attrs):
            a = dict(attrs)
            if a.get("id"): s.ids.add(a["id"])
            for k in ("href", "src", "srcset"):
                if a.get(k) and tag != "link" or (tag == "link" and k == "href" and a.get("rel") in ("stylesheet", "preload")):
                    s.refs.append(a[k])
    parsed = {}
    for f in OUT.glob("*.html"):
        p = P(); p.feed(f.read_text(encoding="utf-8")); parsed[f.name] = p
    bad = []
    for name, p in parsed.items():
        for ref in p.refs:
            ref = ref.split(" ")[0]
            if re.match(r"^(https?:|mailto:|tel:|data:|#?$|javascript:)", ref) or "{{" in ref:
                continue
            base = os.environ.get("YASNOST_BASE", "/")
            if ref.startswith(base):
                ref = ref[len(base):] or "./"
            elif ref.startswith("/"):
                bad.append(f"{name}: ссылка вне сайта {ref}"); continue
            path, _, frag = ref.partition("#")
            path = path or name
            if path in ("./", ""):
                path = "index.html"
            tgt = OUT / path
            if not tgt.exists():
                bad.append(f"{name}: нет файла {ref}"); continue
            if frag and path.endswith(".html"):
                ids = parsed.get(path).ids if path in parsed else set()
                if frag not in ids:
                    bad.append(f"{name}: нет якоря {ref}")
    for rec in json.loads((OUT / "assets" / "search.json").read_text(encoding="utf-8")):
        path, _, frag = rec["u"].partition("#")
        path = "index.html" if path in ("./", "") else path
        if path not in parsed or (frag and frag not in parsed[path].ids):
            bad.append(f"search.json: {rec['u']}")
    if bad:
        print("БИТЫЕ ССЫЛКИ:")
        for x in sorted(set(bad)): print("  ", x)
        raise SystemExit(1)

# Запрещённые слова в тексте страниц: «агент» (программу на компьютере сотрудника называем «клиент»)
# и «сессия» в значении отрезка времени («сессии» → «отрезки»).
# Проверяются content/*.md (включая подписи схем mermaid и alt картинок), заголовки меню и шаблоны.
# Код в блоках ``` и во встроенных `...` не проверяется: там технические имена вроде yasnost-agent.
# Проверка «сессии» включена: исключение только для security.md, «Сессия живёт в cookie `ys_session`».
SESSION_CHECK_ENABLED = True
WORD_CHECKS = [
    ("агент", re.compile(r"\bагент\w*", re.IGNORECASE), "программу на компьютере сотрудника называем «клиент»"),
]
if SESSION_CHECK_ENABLED:
    WORD_CHECKS.append(("сессия", re.compile(r"\bсесси\w*", re.IGNORECASE), "отрезки времени называем «отрезками»"))
# Исключение только для одной строки одного файла: вход в консоль — это действительно сессия.
WORD_EXCEPTIONS = {("сессия", "content/security.md"): "Сессия живёт в cookie `ys_session`"}

def _blank_inline_code(line):
    return re.sub(r"(`+)(.+?)\1", lambda m: " " * len(m.group(0)), line)

def check_agent_word():
    found = {name: [] for name, _, _ in WORD_CHECKS}
    def scan(path, lines, raw_lines, skip_code_fences):
        fence = None  # None — вне блока, иначе язык открывающего блока
        for no, (line, raw) in enumerate(zip(lines, raw_lines), 1):
            text = line
            if skip_code_fences:
                m = re.match(r"^\s*(`{3,}|~{3,})\s*([\w+-]*)", line)
                if fence is None and m:
                    fence = m.group(2).lower() or "text"
                    if fence != "mermaid":
                        continue
                    text = line[m.end():]  # подпись схемы видна читателю
                elif fence is not None:
                    if m and m.group(1):
                        fence = None
                        continue
                    if fence != "mermaid":
                        continue
                text = _blank_inline_code(text)
            for name, rx, hint in WORD_CHECKS:
                exc = WORD_EXCEPTIONS.get((name, path))
                if exc and exc in raw:
                    continue
                for mm in rx.finditer(text):
                    found[name].append(f"{path}:{no}: «{mm.group(0)}» — {hint}")
    for md in sorted(SRC.glob("*.md")):
        raw = md.read_text(encoding="utf-8").splitlines()
        scan(f"content/{md.name}", raw, raw, True)
    for tpl in sorted((ROOT / "templates").glob("*.html")):
        raw = tpl.read_text(encoding="utf-8").splitlines()
        lines = [re.sub(r"<(code|pre)\b.*?</\1>", lambda m: " " * len(m.group(0)), l) for l in raw]
        scan(f"templates/{tpl.name}", lines, raw, False)
    bl = (ROOT / "build.py").read_text(encoding="utf-8").splitlines()
    try:
        start = bl.index("NAV = [")
        end = next(i for i in range(start, len(bl)) if bl[i] == "]")
        for i in range(start, end + 1):
            for name, rx, hint in WORD_CHECKS:
                for mm in rx.finditer(bl[i]):
                    found[name].append(f"build.py:{i+1}: «{mm.group(0)}» — {hint}")
    except (ValueError, StopIteration):
        pass
    bad = False
    for name, items in found.items():
        if items:
            bad = True
            print(f"ЗАПРЕЩЁННОЕ СЛОВО «{name.upper()}» В ТЕКСТЕ ДОКУМЕНТАЦИИ:")
            for x in items:
                print("  ", x)
    if bad:
        raise SystemExit(1)

def build():
    check_agent_word()
    pages, order = {}, [s for _, slugs in NAV for s in slugs]
    for slug in order:
        meta, body = parse(SRC / f"{slug}.md")
        pages[slug] = {"meta": meta, "body": body}
    group_of = {s: g for g, slugs in NAV for s in slugs}

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    shutil.copytree(ASSETS, OUT / "assets")
    tpl = (ROOT / "templates" / "page.html").read_text(encoding="utf-8")
    index = []

    for i, slug in enumerate(order):
        p = pages[slug]; meta = p["meta"]
        store = {}
        body = stash_blocks(p["body"], store)
        md = markdown.Markdown(extensions=["tables", "toc", "attr_list", "admonition", "md_in_html", "sane_lists", "def_list"],
                               extension_configs={"toc": {"slugify": slug_ru, "toc_depth": "2-3", "permalink": "#", "permalink_class": "hlink", "permalink_title": "Ссылка на раздел"}})
        out = md.convert(body)
        for k, v in store.items():
            out = out.replace(f"<p>{k}</p>", v).replace(k, v)
        out = re.sub(r"<table>(.*?)</table>", lambda m: ('<div class="table wide" tabindex="0" role="region" aria-label="Таблица">' if m.group(1).split("</tr>")[0].count("<th") > 6 else '<div class="table" tabindex="0" role="region" aria-label="Таблица">') + "<table>" + m.group(1) + "</table></div>", out, flags=re.S)
        # подписи прокручиваемых областей уникальны на странице: «Таблица 1», «Таблица 2»
        labels = re.findall(r'role="region" aria-label="([^"]+)"', out)
        seen = {}
        def uniq(m):
            n = labels.count(m.group(1))
            seen[m.group(1)] = seen.get(m.group(1), 0) + 1
            return m.group(0) if n < 2 else f'role="region" aria-label="{m.group(1)} {seen[m.group(1)]}"'
        out = re.sub(r'role="region" aria-label="([^"]+)"', uniq, out)
        out = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', out)

        toc_items = []
        for t in md.toc_tokens:
            toc_items.append(f'<li><a href="#{t["id"]}">{t["name"]}</a></li>')
            for c in t.get("children", []):
                toc_items.append(f'<li class="l3"><a href="#{c["id"]}">{c["name"]}</a></li>')
        toc = ('<nav class="toc" aria-label="На этой странице"><p class="toc-t">На этой странице</p><ul>'
               + "".join(toc_items) + "</ul></nav>") if toc_items else ""
        toc_m = ('<details class="toc-m"><summary>На этой странице</summary><ul>' + "".join(toc_items) + "</ul></details>") if toc_items else ""
        toc_items_clean = None

        side = []
        for g, slugs in NAV:
            side.append(f'<div class="nav-g"><p class="nav-gt">{GROUP_ICONS.get(g,"")}{g}</p><ul>')
            for s in slugs:
                cur = ' aria-current="page"' if s == slug else ""
                side.append(f'<li><a href="{href_of(s)}"{cur}>{pages[s]["meta"].get("nav", pages[s]["meta"]["title"])}</a></li>')
            side.append("</ul></div>")

        def first_sentence(t):
            mm = re.match(r"(.+?[.!?])(\s|$)", t)
            return mm.group(1) if mm else t
        def link(s, cls, label, desc=None):
            if not s:
                return "<span></span>"
            m = pages[s]["meta"]
            arrow = '<svg class="pg-a" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="' + ("M10 3 5 8l5 5" if cls == "prev" else "M6 3l5 5-5 5") + '" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>'
            return (f'<a class="pg {cls}" href="{href_of(s)}" data-ab-ev="pagination_click"><span class="pg-l">{arrow if cls=="prev" else ""}{label}{arrow if cls=="next" else ""}</span>'
                    f'<span class="pg-t">{m.get("nav", m["title"])}</span><span class="pg-d">{desc or first_sentence(m.get("description",""))}</span></a>')
        g = group_of[slug]
        first = next(sl for gg, sls in NAV if gg == g for sl in sls[:1])
        crumbs = (f'<nav class="crumbs" aria-label="Путь"><a href="{href_of(first)}">{g}</a>'
                  f'<svg viewBox="0 0 16 16" width="12" height="12" aria-hidden="true"><path d="M6 3l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
                  f'<span aria-current="page">{meta.get("nav", meta["title"])}</span></nav>')
        hero = ""
        if slug == "index":
            hero = ((ROOT / "templates" / "hero.html").read_text(encoding="utf-8")
                    .replace("{{title}}", html.escape(meta["title"])).replace("{{description}}", html.escape(meta.get("description", ""))))
        prev_s = order[i-1] if i > 0 else None
        next_s = order[i+1] if i < len(order)-1 else None
        pager = f'<nav class="pager" aria-label="Соседние страницы">{link(prev_s,"prev","Назад")}{link(next_s or "index","next","Дальше", None if next_s else "Вернуться к началу документации")}</nav>'

        html_out = (tpl.replace("{{title}} · Ясность", html.escape(meta.get("seo_title", meta["title"]))) if slug == "index" else tpl)
        html_out = (html_out.replace("{{title}}", html.escape(meta["title"]))
                    .replace("{{description}}", html.escape(meta.get("description", "")))
                    .replace("{{crumbs}}", crumbs)
                    .replace("{{toc_m}}", toc_m)
                    .replace("{{hero}}", hero)
                    .replace("{{bodyclass}}", "is-home" if slug == "index" else "")
                    .replace("{{sidebar}}", "".join(side))
                    .replace("{{toc}}", toc)
                    .replace("{{pager}}", pager)
                    .replace("{{slug}}", slug)
                    .replace("{{footer}}", footer_html(pages))
                    .replace("{{repo}}", REPO)
                    .replace("{{content}}", out))
        if slug == "index":
            html_out = re.sub(r"<!--top-->.*?<!--/top-->", "", html_out, flags=re.S)
        fname = "index.html" if slug == "index" else f"{slug}.html"
        (OUT / fname).write_text(html_out, encoding="utf-8")

        url = href_of(slug)
        parts = re.split(r'(<h[23] id="[^"]+">.*?</h[23]>)', out)
        state = {"id": "", "head": meta["title"], "buf": []}
        def flush():
            text = strip_tags(" ".join(state["buf"]))
            if text:
                index.append({"p": meta.get("nav", meta["title"]), "h": strip_tags(state["head"]),
                              "u": url + (f"#{state['id']}" if state["id"] else ""), "t": text[:1500]})
        for part in parts:
            m = re.match(r'<h[23] id="([^"]+)">(.*?)</h[23]>', part)
            if m:
                flush(); state.update(id=m.group(1), head=re.sub(r'<a class="hlink".*?</a>', "", m.group(2)), buf=[])
            else:
                state["buf"].append(part)
        flush()

    (OUT / "assets" / "search.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    for sp in ["404.html", "error.html"]:
        (OUT / sp).write_text((ROOT / "templates" / sp).read_text(encoding="utf-8").replace("{{base}}", os.environ.get("YASNOST_BASE", "/"))
                              .replace("{{footer}}", footer_html(pages)), encoding="utf-8")
    for page in OUT.glob("*.html"):
        page.write_text(page.read_text(encoding="utf-8").replace("{{favv}}", FAVICON_V), encoding="utf-8")
    for old, new in REDIRECTS.items():
        assert old not in order and new in order, (old, new)
        (OUT / f"{old}.html").write_text(REDIRECT_TPL.format(to=href_of(new)), encoding="utf-8")
    orphans = sorted(p.stem for p in SRC.glob("*.md") if p.stem not in order)
    if orphans:
        print("Страницы вне меню:", ", ".join(orphans)); raise SystemExit(1)
    check_site(order)
    (OUT / ".nojekyll").write_text("")
    print(f"ok: {len(order)} pages, {len(index)} search records")

if __name__ == "__main__":
    build()
