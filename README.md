# EVNWEB — портфолио Азата (evnweb.am)

Статический сайт-портфолио: услуги, демо-проекты со скриншотами, коммерческие предложения (PDF) и контакты.

- `site/` — сам сайт (HTML, CSS, JS, картинки, PDF), выкладывается как есть.
- Три языка: армянский на главной (`/`), русский `/ru/`, английский `/en/`. Страницы собираются командой `python3 scripts/build.py`: общая обёртка `src/base.html`, главная `src/home.html`, страницы услуг из `src/services.json`, работы из `src/projects.json`, тексты в `src/strings.json` (у каждого `hy`/`ru`/`en`). Готовые HTML в `site/` коммитятся; руками их не правим, иначе проверка упадёт.
- `scripts/og_images.cjs` — картинки превью ссылок `og-hy/ru/en.png` (1200×630), запуск `node scripts/og_images.cjs`.
- `scripts/check.py` — проверка ссылок, картинок и разметки. Запускается на каждый PR и перед выкладкой.
- `.github/workflows/deploy.yml` — при каждом изменении `main` заливает `site/` по SFTP на SmartApe.

## Как вносятся изменения

Работа идёт в отдельной ветке → pull request → проверка → слияние в `main` → автоматическая выкладка.

## Настройки (GitHub → Settings → Secrets and variables → Actions)

Секреты: `SFTP_USER`, `SFTP_PASSWORD` (те же, что в репозитории `poschitay-site`).

Переменные (необязательно): `SFTP_PATH` — папка на сервере, по умолчанию `www/evnweb.am` (создаётся, если её нет);
`SFTP_HOST` (`shared-33.smartape.net`), `SFTP_PORT` (`22122`).

Выкладка зеркалит `site/` на сервер: файлы, которых нет в `site/`, удаляются (кроме `.well-known/`).

## Локальный просмотр

    cd site && python3 -m http.server 8080

## Заявки, видео и копия на Cloudflare

- Форма «Оставить заявку» (`#lead`) отправляет заявку в `bot/worker.js` (`/lead`), Азат получает её в Telegram.
- Главное видео для страницы: лёгкие копии в `site/assets/video/` (720×1280), полные ролики остаются в `site/m/portfolio-video/`.
- `cloudflare/` и `.github/workflows/cloudflare-site.yml`: копия сайта на Cloudflare, пока закрыта от поиска. Нужна, потому что SmartApe отдаёт HTML 4–14 секунд.
