# tiver-dzen

Лента RSS для канала Тивер Групп в Дзене и картинки к статьям.

- `site/articles.json` — все статьи, включая ожидающие публикации (`published_at` в будущем).
- `site/rss.xml` — лента. В неё попадают только статьи, чьё время публикации наступило.
- `<slug>/` — обложка и иллюстрации статьи, раздаются через jsDelivr.
- `.github/workflows/rss.yml` — пересобирает ленту в 07:05 и 12:05 UTC (10:05 и 15:05 МСК).

Адрес ленты для Дзена (после включения GitHub Pages): https://alexander-sivokhin.github.io/tiver-dzen/site/rss.xml
