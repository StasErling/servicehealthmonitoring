# Агентный мониторинг здоровья сервисов

Проект команды «Котельников». Агент на Linux-машине проверяет службы systemd, HTTP-адреса и время изменения файлов. Центральный сервер отдаёт результаты веб-панели.

В этой ветке можно запустить часть сервера для панели и проверить её на примере из двух машин. Для приёма отчётов агента ещё нужно согласовать схему БД и подключить его маршруты.

## Запуск API локально

Понадобятся Python 3.10 или новее, запущенный PostgreSQL и утилиты createdb и psql. Команды выполняются из корня проекта. Пример рассчитан на Linux и локального пользователя PostgreSQL с правом создания базы.

### 1. Установить зависимости

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Создать отдельную базу для примера

```bash
createdb shm_demo
psql -v ON_ERROR_STOP=1 -d shm_demo -f database/migrations/001_initial_schema.sql
psql -v ON_ERROR_STOP=1 -d shm_demo -f docs/dashboard.sql
psql -v ON_ERROR_STOP=1 -d shm_demo -f docs/example.sql
```

Команды выполняются один раз на пустой базе. Скрипт dashboard.sql добавляет поля check_id и status для локальной проверки. В общей базе его запускать не нужно.

### 3. Запустить сервер

```bash
export DATABASE_URL="postgresql+asyncpg:///shm_demo?host=/var/run/postgresql"
python -m uvicorn app.main:app --reload
```

Адрес выше подходит для стандартного сокета PostgreSQL в Debian. При другой настройке укажите свой адрес в DATABASE_URL. Пароль в репозиторий не добавляйте.

Откройте [сводку](http://127.0.0.1:8000/api/v1/dashboard) или [документацию FastAPI](http://127.0.0.1:8000/docs). У debian-01 есть результаты SSH и HTTP, а debian-02 ещё ждёт первого отчёта. Данные примера статичны, поэтому со временем они устареют.

### 4. Подключить панель

Фронтенд находится в ветке `feat/frontend`. Для запущенной отдельно панели задайте `VITE_MONITOR_URL=http://127.0.0.1:8000/api/v1/dashboard` и перезапустите Vite. По умолчанию сервер разрешает запросы с `http://localhost:5173`. Если адрес панели отличается, задайте FRONTEND_URL перед запуском сервера.

Маршруты чтения пока без авторизации. Для проверки запускайте сервер локально.

## Проверка

```bash
python -m pip install "httpx>=0.27,<1"
python -m unittest discover -s tests
```

## Документация

- [Запросы панели и пример ответа](docs/API_CONTRACT.md)
- [Исходное задание](docs/TASK.md)
- [Схема проекта](ProjectSchema.md)
- [Распределение задач](Domains.md)
- [Правила работы](Rules.md)
