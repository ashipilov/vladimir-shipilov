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
    for body in re.findall(r"<article[^>]*>(.*?)</article>", source, flags=re.S):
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
        for i, ((title, _), slug) in enumerate(zip(poems, slugs), 1)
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

    page = f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{TITLE_PRE} {TITLE_NAME} · {BORN[1]} – {DIED[1]}</title>
  <meta name="description" content="Стихи {NAME_GEN} ({BORN[1][-4:]}–{DIED[1][-4:]}).">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none' stroke='%23d1ad6a' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M32 18c-6-4-15-5-22-3v34c7-2 16-1 22 3 6-4 15-5 22-3V15c-7-2-16-1-22 3z'/%3E%3Cpath d='M32 18v34'/%3E%3Cg stroke-width='2.4' opacity='.75'%3E%3Cpath d='M15 23c4-1 8-1 12 1M15 29c4-1 8-1 12 1M15 35c4-1 8-1 12 1M15 41c3-1 6-1 8 0M37 24c4-2 8-2 12-1M37 30c4-2 8-2 12-1M37 36c4-2 8-2 12-1M37 42c3-1 5-1 8-1'/%3E%3C/g%3E%3C/svg%3E">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant:ital,wght@0,300;0,400;1,400&family=Lora:ital@0;1&display=swap">
  <link rel="stylesheet" href="css/style.css">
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
    <div class="toc-search">
      <input type="search" id="toc-search" placeholder="Найти по названию…" autocomplete="off" aria-label="Поиск стихотворения по названию">
    </div>
    <ol>
{toc}
    </ol>
    <p class="toc-empty" hidden>Ничего не найдено</p>
  </nav>

  <main class="poems">
{chr(10).join(articles)}
  </main>

  <footer class="site-foot">
    <p>Светлая память.</p>
  </footer>
  </div>

  <script>
    /* Поиск по названию в содержании; Enter открывает первое найденное */
    (function () {{
      var input = document.getElementById("toc-search");
      var items = Array.prototype.slice.call(document.querySelectorAll(".toc li"));
      var empty = document.querySelector(".toc-empty");
      function norm(s) {{ return s.toLowerCase().replace(/ё/g, "е").replace(/\\s+/g, " ").trim(); }}
      function visible() {{ return items.filter(function (li) {{ return !li.hidden; }}); }}
      input.addEventListener("input", function () {{
        var q = norm(input.value);
        items.forEach(function (li) {{ li.hidden = q !== "" && norm(li.textContent).indexOf(q) < 0; }});
        empty.hidden = visible().length > 0;
      }});
      input.addEventListener("keydown", function (e) {{
        if (e.key === "Enter") {{
          var first = visible()[0];
          if (first) first.querySelector("a").click();
        }} else if (e.key === "Escape") {{
          input.value = "";
          input.dispatchEvent(new Event("input"));
        }}
      }});
    }})();
  </script>

</body>
</html>
"""
    OUTPUT.write_text(page, encoding="utf-8")
    print(f"index.html: {len(poems)} стихотворений")


if __name__ == "__main__":
    build()
