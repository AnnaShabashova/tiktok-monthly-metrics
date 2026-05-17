# TikTok Monthly Metrics

Python-проект для сбора ежемесячных метрик видео через TikTok Display API и генерации Excel-отчета с месячными дельтами.

## Что делает проект

- Читает `TIKTOK_ACCESS_TOKEN` из `.env`.
- Вызывает `POST https://open.tiktokapis.com/v2/video/list/`.
- Запрашивает поля `id,create_time,share_url,video_description,title,view_count,like_count,comment_count,share_count`.
- Обходит пагинацию через `cursor` и `has_more`.
- Добавляет снимки метрик в `data/tiktok_snapshots.csv`.
- Создает `data/tiktok_monthly_report.xlsx` с месячными изменениями по просмотрам, лайкам, комментариям и репостам.

## Установка

Требуется Python 3.11+.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e .
```

Создайте `.env` на основе примера:

```bash
cp .env.example .env
```

Заполните токен:

```env
TIKTOK_ACCESS_TOKEN=your_real_access_token
```

Токен не хардкодится и не должен попадать в Git.

## Сбор месячного снимка

```bash
python -m src.collect_tiktok_snapshots
```

Скрипт добавит строки в `data/tiktok_snapshots.csv` со столбцами:

```text
snapshot_date, video_id, create_time, share_url, title, video_description,
view_count, like_count, comment_count, share_count
```

Запускайте этот скрипт раз в месяц, например вручную или через cron/GitHub Actions/другой планировщик.

## Создание Excel-отчета

```bash
python -m src.create_monthly_report
```

Отчет будет сохранен в:

```text
data/tiktok_monthly_report.xlsx
```

В отчете для каждого видео берется последний снимок внутри месяца, затем считается разница относительно предыдущего месяца по:

- `view_count`
- `like_count`
- `comment_count`
- `share_count`

Для первого месяца видео дельта равна текущему значению метрики.

## Публикация GitHub Pages

В проекте есть статические страницы в папке `docs/`:

- `docs/index.html`
- `docs/terms.html`
- `docs/privacy.html`

Чтобы опубликовать их через GitHub Pages:

1. Загрузите проект в GitHub-репозиторий.
2. Откройте настройки репозитория: `Settings` -> `Pages`.
3. В разделе `Build and deployment` выберите источник `Deploy from a branch`.
4. Выберите ветку, например `main`.
5. В поле папки выберите `/docs`.
6. Нажмите `Save`.

После публикации GitHub покажет URL сайта. Обычно он выглядит так:

```text
https://your-username.github.io/your-repository-name/
```
