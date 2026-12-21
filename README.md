# В память о Владимире Георгиевиче Шипилове

Статический сайт со стихами. Без сборщиков и зависимостей: нужен только Python 3.

- `content/poems.html` — тексты стихов (источник).
- `build.py` — собирает `index.html` из `content/poems.html`.
- `css/style.css` — оформление «Свеча».

## Добавить стихи
Допишите блоки `<article><h2>…</h2><p>строка<br>строка</p>…</article>` в конец `content/poems.html`, затем:

    python3 build.py

## Посмотреть локально
Откройте `index.html` в браузере.

## Публикация
Сайт публикуется через GitHub Pages: после `git push` в ветку `main` он обновится на https://vladimir.shipilov.nl через минуту-две.

## Как настроен домен (для справки)
- Репозиторий: https://github.com/ashipilov/vladimir-shipilov, Settings → Pages: ветка `main`, папка `/ (root)`.
- Домен `vladimir.shipilov.nl` указан в файле `CNAME`.
- DNS (SiteGround, зона shipilov.nl): запись `CNAME` `vladimir` → `ashipilov.github.io`.
- HTTPS: Settings → Pages → «Enforce HTTPS».
