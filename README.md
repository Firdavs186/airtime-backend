# Air Time — бэкенд (Django + API + Swagger)

## Где что открывать

При запущенном **React** (http://localhost:5173) все запросы к админке и API идут через него (прокси на Django):

| Что | URL |
|-----|-----|
| **Сайт** | http://localhost:5173 |
| **Django-админка** | **http://localhost:5173/admin** (логин `admin`, пароль `ynI8$5`) |
| Управление контентом (React) | http://localhost:5173/manage |
| **API** | http://localhost:5173/api/ |
| **Swagger** | http://localhost:5173/api/docs/ |

Прямой доступ к Django (если не используете прокси): http://localhost:8000/admin/ и http://localhost:8000/api/docs/

---

## Запуск (Docker: backend + PostgreSQL)

```bash
cd backend
docker compose build
docker compose up -d
```
Если при `docker compose up -d --build` появляется *unknown flag: --build* — используйте две команды выше (сначала `build`, затем `up -d`).

Поднимаются контейнеры **db** (PostgreSQL) и **backend** (Django). Миграции и создание суперпользователя выполняются при старте. Пароль БД по умолчанию: `airtime_secret` (задаётся через `POSTGRES_PASSWORD` в `.env` при необходимости).

Далее запустите фронт и заходите в админку по **http://localhost:5173/admin** .

---

## Запуск без Docker (SQLite)

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py setup_admin
python manage.py runserver
```

Админка: http://127.0.0.1:8000/admin/ (логин `admin`, пароль `ynI8$5`). Чтобы открывать её через localhost:5173, нужен запущенный фронт с прокси (см. корневой README).

---

## Swagger

По адресу **http://localhost:5173/api/docs/** (или http://localhost:8000/api/docs/) доступна документация API. Через «Try it out» можно проверять эндпоинты и смотреть, где возникает ошибка (backend или frontend).

---

## Языки админки

В шапке Django-админки переключатель: Русский / Oʻzbekcha / English. Для перевода подписей приложения выполните: `pip install Babel && python manage.py compile_locale` (или `python manage.py compilemessages` при установленном gettext).

---

## Продакшен (домен)

Используйте **docker-compose.prod.yml**: PostgreSQL + gunicorn, переменные и `ALLOWED_HOSTS` задайте под свой домен (см. комментарии в файле и .env.example).

**CORS и CSRF для реального домена:** чтобы запросы с фронта (на другом домене или поддомене) к API и админке не блокировались, задайте в `.env`:

- **Один origin:** `FRONTEND_URL=https://yourdomain.com`
- **Несколько:** `CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com` и то же для `CSRF_TRUSTED_ORIGINS`

Без этих переменных в режиме DEBUG подставляются localhost:5173; в продакшене без них CORS/CSRF будут пустыми — запросы с фронта будут отклоняться.
