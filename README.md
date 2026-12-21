# В память о Владимире Георгиевиче Шипилове

Статический сайт со стихами. Без сборщиков и зависимостей: нужен только Python 3.

- `content/poems.html` — тексты стихов (источник).
- `build.py` — собирает `index.html` из `content/poems.html`.
- `css/base.css` — общая структура; `css/paper.css`, `css/candle.css`, `css/autumn.css` — три варианта оформления.

## Добавить стихи
Допишите блоки `<article><h2>…</h2><p>строка<br>строка</p>…</article>` в конец `content/poems.html`, затем:

    python3 build.py

## Посмотреть локально
Откройте `index.html` в браузере. Варианты оформления: `index.html?design=paper`, `?design=candle`, `?design=autumn`.

## Когда дизайн выбран
В `build.py` поставьте `DEFAULT_DESIGN`, удалите из шаблона блок «Переключатель оформления» и лишние файлы в `css/`, пересоберите.

## Публикация на GitHub Pages со своим доменом
1. Создайте публичный репозиторий на GitHub и загрузите в него эти файлы.
2. Settings → Pages → Source: «Deploy from a branch», ветка `main`, папка `/ (root)`.
3. Settings → Pages → Custom domain: впишите домен (например `shipilov.name`). GitHub создаст файл `CNAME`.
4. У регистратора домена добавьте DNS-записи:
   - для корня домена — четыре записи `A`: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`;
   - для `www` — запись `CNAME` на `<ваш-логин>.github.io`.
5. Когда DNS обновится (от минут до суток), включите «Enforce HTTPS».
