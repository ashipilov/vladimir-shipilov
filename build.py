#!/usr/bin/env python3
"""Собирает index.html из content/poems.html.

Запуск:  python3 build.py
Формат content/poems.html: блоки <article><h2>Название</h2><p>строка<br>строка</p>...</article>
Слова в квадратных скобках, например [сможешь?], показываются как неуверенное прочтение.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "content" / "poems.html"
OUTPUT = ROOT / "index.html"

NAME = "Владимир Георгиевич Шипилов"
NAME_GEN = "Владимира Георгиевича Шипилова"  # родительный падеж
TITLE_PRE = "В память о"
TITLE_NAME = "Владимире Георгиевиче Шипилове"
BORN = ("1950-08-05", "05.08.1950")
DIED = ("2009-05-11", "11.05.2009")

DESIGNS = [  # (id, подпись в переключателе)
    ("paper", "Бумага"),
    ("candle", "Свеча"),
    ("autumn", "Осень"),
]
DEFAULT_DESIGN = "paper"

TRANSLIT = dict(zip(
    "абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
    ["a", "b", "v", "g", "d", "e", "e", "zh", "z", "i", "y", "k", "l", "m", "n", "o", "p",
     "r", "s", "t", "u", "f", "kh", "ts", "ch", "sh", "shch", "", "y", "", "e", "yu", "ya"],
))


def slugify(title: str) -> str:
    s = "".join(TRANSLIT.get(c, c) for c in title.lower())
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def render_line(raw: str) -> str:
    text = html.escape(html.unescape(raw.strip()), quote=False)
    text = re.sub(r"\[([^\]]+)\]",
                  r'<span class="uncertain" title="Прочтение неточное">[\1]</span>', text)
    return f'<span class="line">{text}</span>'


def parse(source: str):
    source = re.sub(r"<!--.*?-->", "", source, flags=re.S)
    poems = []
    for body in re.findall(r"<article>(.*?)</article>", source, flags=re.S):
        title = html.unescape(re.search(r"<h2>(.*?)</h2>", body, flags=re.S).group(1).strip())
        stanzas = [
            [line for line in re.split(r"<br\s*/?>", p) if line.strip()]
            for p in re.findall(r"<p>(.*?)</p>", body, flags=re.S)
        ]
        poems.append((title, stanzas))
    return poems


def build():
    poems = parse(SOURCE.read_text(encoding="utf-8"))
    slugs, seen = [], set()
    for title, _ in poems:
        slug = slugify(title) or "poem"
        while slug in seen:
            slug += "-2"
        seen.add(slug)
        slugs.append(slug)

    toc = "\n".join(
        f'        <li><a href="#{slug}">{html.escape(title)}</a></li>'
        for (title, _), slug in zip(poems, slugs)
    )

    articles = []
    for i, ((title, stanzas), slug) in enumerate(zip(poems, slugs), 1):
        st = "\n".join(
            '        <p class="stanza">' + "".join(render_line(l) for l in s) + "</p>"
            for s in stanzas
        )
        articles.append(f"""    <article class="poem" id="{slug}">
      <header class="poem-head">
        <span class="poem-num">{i}</span>
        <h2 class="poem-title">{html.escape(title)}</h2>
      </header>
      <div class="poem-body">
{st}
      </div>
      <a class="to-top" href="#contents">к содержанию</a>
    </article>""")

    design_ids = ", ".join(f'"{d}"' for d, _ in DESIGNS)
    switcher = "\n".join(
        f'    <button type="button" data-design="{d}">{label}</button>' for d, label in DESIGNS
    )

    page = f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{TITLE_PRE} {TITLE_NAME} · {BORN[1]} – {DIED[1]}</title>
  <meta name="description" content="Стихи {NAME_GEN} ({BORN[1][-4:]}–{DIED[1][-4:]}).">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath d='M16 3c3 5 5 8 5 12a5 5 0 0 1-10 0c0-4 2-7 5-12z' fill='%23c9a45c'/%3E%3Crect x='13' y='20' width='6' height='10' rx='1' fill='%23ddd'/%3E%3C/svg%3E">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="css/base.css">
  <link rel="stylesheet" id="design" href="css/{DEFAULT_DESIGN}.css">
  <script>
    /* Выбор оформления (временно, пока выбираем дизайн): ?design=paper|candle|autumn */
    (function () {{
      var ids = [{design_ids}];
      var q = new URLSearchParams(location.search).get("design");
      var d = ids.indexOf(q) >= 0 ? q : (localStorage.getItem("design") || "{DEFAULT_DESIGN}");
      if (ids.indexOf(d) < 0) d = "{DEFAULT_DESIGN}";
      document.getElementById("design").href = "css/" + d + ".css";
      document.documentElement.dataset.design = d;
    }})();
  </script>
</head>
<body>
  <div class="page">
  <header class="hero">
    <!-- Место для фотографии: положите файл в img/portrait.jpg и раскомментируйте строку ниже -->
    <!-- <img class="portrait" src="img/portrait.jpg" alt="{NAME}"> -->
    <h1>
      <span class="hero-pre">{TITLE_PRE}</span>
      <span class="hero-name">{TITLE_NAME}</span>
    </h1>
    <p class="hero-dates"><time datetime="{BORN[0]}">{BORN[1]}</time> <span class="dash">—</span> <time datetime="{DIED[0]}">{DIED[1]}</time></p>
    <p class="hero-sub">Стихи</p>
  </header>

  <nav class="toc" id="contents" aria-label="Содержание">
    <h2 class="toc-title">Содержание</h2>
    <ol>
{toc}
    </ol>
  </nav>

  <main class="poems">
{chr(10).join(articles)}
  </main>

  <footer class="site-foot">
    <p>Светлая память.</p>
  </footer>
  </div>

  <!-- Переключатель оформления: удалить этот блок после выбора дизайна -->
  <div class="design-switcher" role="group" aria-label="Оформление">
    <span>Оформление:</span>
{switcher}
  </div>
  <script>
    (function () {{
      var link = document.getElementById("design");
      var buttons = document.querySelectorAll(".design-switcher button");
      function mark() {{
        buttons.forEach(function (b) {{
          b.setAttribute("aria-pressed", b.dataset.design === document.documentElement.dataset.design);
        }});
      }}
      buttons.forEach(function (b) {{
        b.addEventListener("click", function () {{
          var d = b.dataset.design;
          link.href = "css/" + d + ".css";
          document.documentElement.dataset.design = d;
          localStorage.setItem("design", d);
          var url = new URL(location.href);
          url.searchParams.set("design", d);
          history.replaceState(null, "", url);
          mark();
        }});
      }});
      mark();
    }})();
  </script>
</body>
</html>
"""
    OUTPUT.write_text(page, encoding="utf-8")
    print(f"index.html: {len(poems)} стихотворений")


if __name__ == "__main__":
    build()
