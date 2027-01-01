"""Build the journal in place. Article HTML remains the source of the text."""
from datetime import date
from html import escape, unescape
from pathlib import Path
import json
import math
import re

SRC = Path(__file__).resolve().parents[1] / "src"
BASE = "https://www.davlgd.fr/"
MONTHS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
SERIES = {"janvier": "Nouvel An", "octobre": "Anniversaires", "autres": "Autres billets"}
ART = {
    "2027": "tellurium", "2026": "calendrier", "2025": "saturne",
    "2024": "lettre", "2023": "soleil", "44": "ecran", "43": "disque",
    "Thierry": "television", "42": "livres", "42-ia": "stylo",
    "on-my-way-to-42": "boussole", "40": "montre", "39": "sablier",
    "une-nouvelle-aventure": "nuage", "une-page-se-tourne": "journal",
}
BEGIN, END = "<!-- texte -->", "<!-- /texte -->"


def plain(value):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", value)).split())


def image(name):
    return f'<img class="engraving" alt="" src="assets/gravures/{name}.svg">'


def save(path, text):
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


class Post:
    def __init__(self, path):
        self.path = path
        self.url = escape(path.name)
        raw = path.read_text(encoding="utf-8")
        head = raw.split("<head>", 1)[1].split("</head>", 1)[0]
        self.metadata = head.split('<link rel="stylesheet"', 1)[0].strip()
        self.metadata = self.metadata.split("<!-- journal -->", 1)[0].strip()
        self.metadata = re.sub(r'<meta name="theme-color"[^>]*>', '', self.metadata)
        self.metadata = re.sub(r'<link rel="canonical"[^>]*>', '', self.metadata)
        self.metadata = re.sub(r'<meta\s+name="(og:|article:)', r'<meta property="\1', self.metadata)
        self.metadata = re.sub(r'\n[ \t]*\n', '\n', self.metadata)
        self.metadata = self.metadata.replace('</script><meta', '</script>\n  <meta')
        self.title = plain(re.search(r"<title>(.*?)</title>", head, re.S)[1])
        self.subtitle = unescape(re.search(r'name="description"\s+content="(.*?)"', head, re.S)[1])
        self.date = date.fromisoformat(re.search(r'"datePublished":\s*"([^T"]+)', head)[1])
        self.markdown = path.with_suffix(".html.md")
        self.metadata = self.article_schema()
        self.series = ("janvier" if re.fullmatch(r"\d{4}", path.stem) else
                       "octobre" if (self.date.month, self.date.day) == (10, 2) else "autres")
        self.title_class = ' class="long"' if len(self.title) > 4 else ""
        self.art = ART.get(path.stem, "plume")
        if BEGIN in raw:
            if raw.count(BEGIN) != 1 or raw.count(END) != 1:
                raise ValueError(f"{path}: invalid article markers")
            text = raw.split(BEGIN, 1)[1].split(END, 1)[0].strip()
        else:
            text = raw.split('<main class="article">', 1)[1].split('</main>', 1)[0]
            text = text.split('</h1>', 1)[1].strip()
        if not text:
            raise ValueError(f"{path}: empty article")
        self.toc = []

        def section(match):
            ident = match[1] or f"section-{len(self.toc) + 1}"
            self.toc.append((ident, plain(match[2])))
            return f'<h2 id="{ident}">{match[2]}</h2>'

        self.text = re.sub(r'<h2(?: id="([^"]+)")?>(.*?)</h2>', section, text, flags=re.S)
        self.minutes = max(1, math.ceil(len(plain(text).split()) / 220))

    def article_schema(self):
        pattern = r'(<script type="application/ld\+json">)(.*?)(</script>)'

        def update(match):
            article = json.loads(match[2])
            if article.get("@type") not in {"NewsArticle", "Article", "BlogPosting"}:
                return match[0]
            article.update({
                "@type": "BlogPosting", "inLanguage": "fr",
                "mainEntityOfPage": BASE + self.path.name,
                "headline": self.title, "description": self.subtitle,
                "author": {"@type": "Person", "name": "David Legrand",
                           "alternateName": "davlgd", "url": BASE},
            })
            image = re.search(r'property="og:image"\s+content="([^"]+)"', self.metadata)
            if image:
                article["image"] = unescape(image[1])
            data = json.dumps(article, ensure_ascii=False, indent=2).replace("<", r"\u003c")
            return match[1] + "\n" + data + "\n  " + match[3]

        return re.sub(pattern, update, self.metadata, flags=re.S)

    def when(self):
        day = "1ᵉʳ" if self.date.day == 1 else self.date.day
        return f'<time datetime="{self.date}">{day} {MONTHS[self.date.month-1]} {self.date.year}</time>'

    def info(self):
        return f'<div class="info">{self.when()}<span>{SERIES[self.series]}</span><span>{self.minutes} min</span></div>'

    def row(self, latest=False):
        hidden = ' hidden' if latest else ''
        return f'''<li data-series="{self.series}"{hidden}>
  <a class="entry" href="{self.url}">
    {self.when()}
    {image(self.art)}
    <div><h3>{escape(self.title)}</h3><p>{escape(self.subtitle)}</p></div>
    <span class="duration">{self.minutes} min</span>
  </a>
</li>'''

    def feature(self):
        para = re.search(r'<p[^>]*>(.*?)</p>', self.text, re.S)
        excerpt = plain(para[1]) if para else ""
        if len(excerpt) > 176:
            end = max((i for i, c in enumerate(excerpt[:176]) if c in '!?….'), default=-1)
            excerpt = excerpt[:end+1] if end >= 65 else excerpt[:165].rsplit(" ", 1)[0] + "…"
        return f'''<a href="{self.url}" class="feature">
  <div>
    {self.info()}
    <h1{self.title_class}>{escape(self.title)}</h1>
    <p class="subtitle">{escape(self.subtitle)}</p>
    <p class="excerpt">{escape(excerpt)}</p>
    <span class="read">Lire le billet <span aria-hidden="true">⟶</span></span>
  </div>
  {image(self.art)}
</a>'''

    def render(self, posts):
        home = 'index.html#billets'
        side = ''
        if self.toc:
            entries = ''.join(f'<a href="#{ref}"><span>{i:02}</span>{escape(title)}</a>'
                              for i, (ref, title) in enumerate(self.toc, 1))
            side = f'<nav class="contents" aria-label="Sommaire"><h2>Sommaire</h2>{entries}</nav>'
        if self.markdown.is_file():
            side += f'<a class="source" href="{self.url}.md">Version Markdown</a>'
        group = [p for p in posts if p.series == self.series]
        position = group.index(self)
        others = sorted((p for p in group if p != self), key=lambda p: abs(group.index(p) - position))
        related = ''.join(p.row() for p in others[:3])
        series = SERIES[self.series]
        title = escape(self.title)
        return f'''<main id="journal">
<article>
  <div class="opening">
    <div>
      {self.info()}
      <h1{self.title_class}>{title}</h1>
      <p class="subtitle">{escape(self.subtitle)}</p>
    </div>
    {image(self.art)}
  </div>
  <div class="reading">
    <aside><div class="rail">{side}</div></aside>
    <div class="prose">
{BEGIN}
{self.text}
{END}
    </div>
  </div>
</article>
<section class="related">
  <div class="section-title"><h2>{series}</h2><a href="{home}">Tous les billets →</a></div>
  <ul>{related}</ul>
</section>
</main>'''


def build():
    template = (SRC / "index.template.html").read_text(encoding="utf-8")
    posts = [
        Post(f) for f in SRC.glob("*.html")
        if not f.name.startswith("index.") and '"datePublished"' in f.read_text(encoding="utf-8")
    ]
    if not posts:
        raise ValueError("No dated posts in src/")
    posts.sort(key=lambda p: (p.date, p.path.stem != "42-ia", p.url), reverse=True)
    filters = ''.join(f'<button type="button" data-choice="{key}" aria-pressed="false">{label}</button>'
                      for key, label in SERIES.items())
    home = (template.replace("<!-- feature -->", posts[0].feature())
            .replace("<!-- filters -->", filters)
            .replace("<!-- posts -->", "\n".join(p.row(i == 0) for i, p in enumerate(posts))))
    home = home.replace("<!-- canonical -->", '<link rel="canonical" href="https://www.davlgd.fr/">')
    output = {SRC / "index.html": home}
    links = [
        "# Blog de David Legrand (davlgd)", "",
        "> Journal personnel en français. David Legrand, VP of AI chez Clever Cloud, "
        "y publie ses billets de début d’année, d’anniversaire et ses réflexions.", "",
        "## Billets de blog", "",
    ]
    for post in posts:
        before = template.split('<!-- metadata -->', 1)[0]
        after = template.split('<!-- journal -->', 1)[1]
        shell = before + post.metadata + '\n<!-- journal -->' + after
        discovery = f'<link rel="canonical" href="{BASE}{post.url}">'
        target = post.path.name
        if post.markdown.is_file():
            target = post.markdown.name
            discovery += f'\n        <link rel="alternate" type="text/markdown" href="{post.url}.md">'
        links.append(f"- [{post.title}]({BASE}{target}): {post.date.isoformat()} · {post.subtitle}")
        shell = shell.replace("<!-- canonical -->", discovery)
        shell = shell.replace('href="#billets"', 'href="index.html#billets"').replace('href="#a-propos"', 'href="index.html#a-propos"')
        output[post.path] = shell.split('<main id="journal">', 1)[0] + post.render(posts) + shell.split('</main>', 1)[1]
    links.extend(["", "## Optional", "",
                  "- [Labs](https://labs.davlgd.com/llms.txt): Mon blog technique en anglais."])
    output[SRC / "llms.txt"] = "\n".join(links) + "\n"
    for path, content in output.items():
        save(path, content)
    print(f"Journal · {len(posts)} billets")


if __name__ == "__main__":
    build()
