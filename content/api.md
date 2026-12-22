---
title: API
nav: API
description: Какие входы есть у сервера, как к ним обращаться и какие группы маршрутов есть у консоли.
---

У сервера два входа. **Приём клиентов** на порту 8443 (HTTPS и взаимная проверка сертификатов) и **REST API консоли** на порту 8080 (JSON, вход хранится в cookie). Через API консоли можно работать скриптами: всё, что делает консоль, она делает этими же запросами. Описание в формате OpenAPI лежит в исходном коде: `server/api/openapi.json`.

## Как обращаться к API консоли

1. Войдите: `POST /api/auth/login` с логином, паролем и, если включена двухфакторная проверка, кодом. В ответ придёт cookie `ys_session`.
2. Запросы, которые меняют данные, отправляйте с заголовком `X-Yasnost-Csrf: 1`.
3. Права проверяются по активной роли: без нужного права сервер ответит отказом ([Роли и права](roles.html)).
4. Открытие снимка, поиск и выгрузка табеля требуют поле `reason` с причиной. Причина пишется в журнал ([Как защищена система](security.html)).

```bash
curl -c jar -H 'Content-Type: application/json' \
  -d '{"login":"ЛОГИН","password":"ПАРОЛЬ"}' http://сервер:8080/api/auth/login
curl -b jar http://сервер:8080/api/version
```

## Группы маршрутов консоли

| Группа | Основные маршруты | Право |
|---|---|---|
| Служебное | `GET /healthz`, `GET /readyz`, `GET /metrics` (Prometheus), `GET /api/version` | не нужно |
| Вход | `POST /api/auth/login`, `/logout`, `GET /api/auth/me`, `POST /api/auth/password`, `/totp/setup`, `/totp/enable`, `/totp/disable` | по ситуации |
| Первый запуск | `GET /api/setup/status`, `POST /api/setup/bootstrap`, `/api/license`, `POST /api/license/accept` | владелец |
| Метрики и данные | `GET /api/overview`, `/api/employees/{id}/day`, `/api/timesheet`, `POST /api/timesheet/export` (xlsx или 1c), `POST /api/search` | `activity.view`, `timesheet.*`, `search.ocr` |
| Снимки | `GET /api/cameras`, `/api/devices/{id}/archive`, `POST /api/snapshots/{id}/open`, `POST/DELETE /api/devices/{id}/live`, `POST /api/devices/{id}/live/next` (ждёт новый кадр до 25 с) | `snapshots.view` |
| Мои данные | `GET /api/me`, `/api/me/day`, `/api/me/access-log`, `/api/me/requests` | `me.view` |
| Отделы и люди | `/api/departments`, `/api/employees`, `/api/users`, `/api/departments/{id}/tokens` | `org.manage`, `users.manage` |
| Компьютеры | `GET /api/devices`, `PATCH /api/devices/{id}`, `POST /api/devices/{id}/revoke`, `/jobs`, `/update` | `agents.manage` |
| Настройки учёта | `/api/policies`, черновики, `publish`, `rollback`, `GET /api/policy-file` | `policies.*` |
| Правила разбора | `/api/rules`, `/api/rules/overrides`, `POST /api/rules/preview` | `rules.manage` |
| Каталог программ | `GET /api/rules/catalog` (параметры `days` от 1 до 365, `category`, `q`), `POST /api/rules/catalog` (`exes` — от 1 до 500 имён файлов и `category`) | `rules.manage` |
| Запросы | `/api/acknowledgements`, `/api/subject-requests` | `acks.manage`, `requests.manage` |
| Журнал | `GET /api/audit`, `GET /api/audit/verify` | `audit.view` |
| Интеграции | `/api/integrations` (ad, siem, mail, webhook, sso), `/api/settings/retention` | `integrations.manage`, `retention.manage` |
| Установка | `GET /api/install/preflight`, `POST /api/install/client`, `GET /api/downloads` | `install.manage` |
| Бренд | `/api/branding`, `PUT /api/auth/prefs` | `org.manage` |

Каталог программ отвечает списком: по каждой программе `exe`, `path`, `signer`, `app`, `category`, `ruleId` (если есть правило), `computers`, `firstSeen` и `lastSeen`; сначала те, что стоят на большем числе компьютеров, затем по имени. `category` принимает `work`, `neutral`, `offtask` или `unlabeled`. `POST` возвращает обновлённые строки.

В названиях маршрутов осталось слово «cameras»: раздел «Экраны» раньше назывался «Камеры». Звук и видео с камеры система не собирает.

## Приём клиентов

Для клиента, а не для скриптов. Все маршруты, кроме первых двух, требуют сертификата компьютера.

| Маршрут | Назначение |
|---|---|
| `GET /agent/v1/ca` | сертификат внутреннего удостоверяющего центра (доверие даёт сверка отпечатка) |
| `POST /agent/v1/enroll` | регистрация по коду отдела |
| `POST /agent/v1/events` | пакет событий: до 5 000 штук и 4 МБ, время от 30 суток назад до 10 минут вперёд |
| `POST /agent/v1/snapshots` | снимок экрана: PNG или JPEG до 8 МБ, метаданные в заголовках `X-Yasnost-*` |
| `POST /agent/v1/heartbeat` | связь с сервером: версия, очередь, пауза, применённая версия настроек; в ответе всё, что сервер хочет передать |
| `POST /agent/v1/wait` | долгий запрос до 25 с: сервер отвечает сразу, как только для компьютера включили или выключили живой просмотр |
| `GET /agent/v1/policy` | подписанные настройки |
| `POST /agent/v1/inventory` | сведения о компьютере |
| `POST /agent/v1/jobs/result` | результат удалённого действия |
| `GET /agent/v1/update`, `/update/file/{file}` | манифест и пакет обновления |
| `GET /agent/v1/me` | сведения для окна «Ясность» |

Событие и снимок несут возрастающий номер `seq`, повтор пары «компьютер и `seq`» сервер игнорирует. Версия протокола стоит в пути (`v1`), неизвестные поля обе стороны игнорируют.
