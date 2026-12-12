# ЛР 15 — Электронный журнал
Учебный локальный проект, не предназначен для размещения реальных персональных данных. Веб-интерфейс, Python API, PostgreSQL, Nginx, Docker Compose, GitHub Actions, Pytest, резервирование и мониторинг.

## Быстрый запуск (PowerShell)
Открыть именно папку 15_electronic-journal в VS Code. Запустить Docker Desktop.
1. `docker compose up -d --build --wait`
2. `docker compose ps` — три healthy сервиса.
3. Открыть http://localhost:8085; добавить оценку через форму. Скрин интерфейса и данных.
4. `curl.exe -i http://localhost:8085/health`; `curl.exe http://localhost:8085/api/grades` — скрин API.
5. `docker compose down`; `docker compose up -d --wait`; обновить сайт и проверить добавленную запись — скрин сохранности.
6. `powershell -ExecutionPolicy Bypass -File .\scripts\backup.ps1` — скрин размера дампа; `Get-ChildItem backups`.
7. `powershell -ExecutionPolicy Bypass -File .\scripts\restore.ps1` — скрин записей восстановленной отдельной БД. Сравнить с исходной: `docker compose exec -T db psql -U university_user -d university -c "SELECT * FROM grades ORDER BY id;"`.
8. `docker stats --no-stream`; `docker compose logs --tail=30`; `curl.exe -i http://localhost:8085/missing` — скрины метрик и логов.
9. `docker compose exec backend id`; `docker compose exec nginx id`; `docker compose exec db ps -o user,pid,comm -p 1`; `git check-ignore .env` (после git init); `docker compose ps` — скрины аудита. PostgreSQL использует штатный entrypoint, который сбрасывает права при запуске сервера; backend и nginx запускаются без root.

## GitHub и CI
Из папки 15_electronic-journal (не из всего архива):
```powershell
git init -b main
git add .
git commit -m "Initial electronic journal DevOps project"
git switch -c develop
git switch -c feature/docs
Add-Content README.md "`nLocal verification: Docker Compose and API."
git add README.md
git commit -m "Document local verification"
git switch develop
git merge --no-ff feature/docs -m "Merge feature documentation"
git switch main
git merge --no-ff develop -m "Merge develop"
git log --oneline --graph --all
```
Создать пустой репозиторий на GitHub, без README. Вместо URL подставить свой адрес:
```powershell
git remote add origin https://github.com/YOUR_LOGIN/YOUR_REPO.git
git push -u origin --all
```
Вкладка Actions → DevOps CI. После успешного выполнения сделать скрин зеленого запуска. Pipeline автоматически выполняет checkout, установку зависимостей, ruff, pytest, docker build и проверку API с БД. Это CI и автоматизированное тестовое развертывание; публикация в production не настроена.
Локальные тесты необязательны, если Actions выполнились: `python -m pip install -r app/requirements.txt pytest ruff`; `python -m ruff check app tests`; `python -m pytest -q`.

## Архитектура
```mermaid
flowchart LR
    U[Браузер / Frontend] -->|8085| N[Nginx]
    N -->|frontend network| B[Python Backend API]
    B -->|isolated database network| D[PostgreSQL]
    D --> V[(postgres_data)]
    D --> S[SQL backup / 30 days]
```

## Аудит и ограничения
Порт БД не опубликован; сеть database внутренняя; .env игнорируется Git и исключается из build context; SQL параметризован; ввод валидируется; backend и nginx non-root. Для реального production нужны HTTPS, аутентификация/RBAC, secret manager, аудит CVE, сервер WSGI/ASGI вместо учебного HTTPServer, внешний бэкап и тесты нагрузки. Пароль в .env — только для локальной демонстрации; не использовать в других системах. Ротация SQL-копий — 30 дней, скрипт запускается вручную или по планировщику; целевые RPO 24 ч, RTO 1 ч при ежедневном запуске и проверке восстановления. Фактические показатели измеряются отдельно.

## Протокол тестов (заполнить после запуска)
| Проверка | Ожидается | Фактически |
|---|---|---|
| Compose | 3 healthy | |
| API | 200 GET, 201 POST, 400 неверный ввод, 404 неизвестный путь | |
| БД | добавленная запись читается | |
| Перезапуск | данные сохранены | |
| Бэкап | SQL-файл | |
| Восстановление | записи совпадают | |
| Мониторинг | CPU/RAM и логи | |
| CI | все шаги успешны | |
| Безопасность | backend/nginx non-root, БД изолирована | |
