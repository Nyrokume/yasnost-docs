---
title: Установка на компьютеры
nav: Установка на компьютеры
description: Как поставить клиент на компьютеры сотрудников: по одному, массово и на Linux.
---

Клиент привязывается к отделу через установщик, который собирает панель. Отдельный код вводить на компьютере не нужно: в «Установке» выберите отдел и нажмите «Скачать» — файл уже содержит адрес сервера, привязку к отделу и проверочный код. То же из «Отделов» → «Установщик».

## Что скачать

Пакеты раздаёт сам сервер: панель → «Установка». Они же лежат в релизе.

| Файл | Для чего |
|---|---|
| `yasnost-<отдел>-1.0.0-setup.exe` | Windows, по одному компьютеру или тихо: окно с соглашением, отдел и сервер уже внутри |
| `yasnost-agent-1.0.0-x64.msi` | Windows, голый MSI без привязки (нужны параметры SERVER / TOKEN / CA_SHA256) |
| `yasnost-agent_1.0.0_amd64.deb`, `yasnost-agent-1.0.0-1.x86_64.rpm` | Linux (X11) |

## Windows

Окно установщика называется «Установка «Ясности»». Если установщик не привязан к серверу «Ясности», он отказывается ставить программу и предлагает попросить установщик у администратора панели в разделе «Установка» или обратиться к издателю программы.

**По одному.** В «Установке» выберите отдел и скачайте установщик. Имя файла содержит отдел, например `yasnost-Бухгалтерия-1.0.0-setup.exe`. Установщик проходит пять шагов: «Начало», «Соглашение», «Подключение», «Установка», «Готово». На «Начале» сотрудник видит, что будет записываться по настройкам отдела; на «Соглашении» отмечает «Принимаю», дальше всё само. Адрес сервера и сертификат уже внутри, вводить ничего не нужно.

<figure class="shot">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/installer-client-welcome-dark.webp" type="image/webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/installer-client-welcome-dark.png">
  <source srcset="assets/img/installer-client-welcome-light.webp" type="image/webp">
  <img src="assets/img/installer-client-welcome-light.png" alt="Установщик клиента «Ясность», шаг «Начало»: «Установка на этот компьютер», название организации и плашка о запуске от имени администратора" width="1600" height="1280" loading="lazy">
</picture>
<figcaption>Шаг «Начало»: что будет записываться на этом компьютере.</figcaption>
</figure>

<figure class="shot">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/installer-client-progress-dark.webp" type="image/webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/installer-client-progress-dark.png">
  <source srcset="assets/img/installer-client-progress-light.webp" type="image/webp">
  <img src="assets/img/installer-client-progress-light.png" alt="Установщик клиента «Ясность», шаг «Установка»: полоса хода и три этапа — права администратора, установка, запуск учёта" width="1600" height="1280" loading="lazy">
</picture>
<figcaption>Шаг «Установка»: три этапа установки и общий прогресс.</figcaption>
</figure>

Установщики Windows пока не подписаны сертификатом доверенного издателя, поэтому Windows может показать предупреждение «Неизвестный издатель». Нажмите «Подробнее», затем «Выполнить в любом случае».

<figure class="shot">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/console-install-dark.webp" type="image/webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/console-install-dark.png">
  <source srcset="assets/img/console-install-light.webp" type="image/webp">
  <img src="assets/img/console-install-light.png" alt="Консоль «Ясность», «Установка»: выбор отдела и кнопка «Скачать», ниже «Политика по умолчанию» и «Пакеты»" width="1440" height="900" loading="lazy">
</picture>
<figcaption>Установка: установщик для компьютера выбранного отдела.</figcaption>
</figure>

**Массово (GPO, SCCM).** Берите тот же файл отдела и ставьте тихо — привязка уже внутри:

```powershell
yasnost-Бухгалтерия-1.0.0-setup.exe /quiet /ACCEPT_EULA=1
```

Голый MSI без привязки тоже можно, но тогда нужны `SERVER`, `TOKEN` и `CA_SHA256` (их выдаёт администратор через API):

```powershell
msiexec /i yasnost-agent-1.0.0-x64.msi /qn ACCEPT_EULA=1 SERVER=https://сервер:8443 TOKEN=… CA_SHA256=…
```

## Linux

```bash
sudo dpkg -i yasnost-agent_1.0.0_amd64.deb
sudo yasnost-agent enroll --server https://сервер:8443 --token … --ca-sha256 …
```

Для `.rpm` вместо `dpkg` — `rpm -i`. Те же параметры можно передать при установке пакета переменными `YASNOST_SERVER`, `YASNOST_TOKEN`, `YASNOST_CA_SHA256`. Сбор работает под X11; под Wayland он не поддержан: `yasnost-agent doctor` предупреждает, сбора нет.

## Что произойдёт после установки

Агент сверяет отпечаток сертификата сервера, регистрируется и получает свой сертификат. Компьютер появляется в выбранном отделе и получает его настройки. На компьютере виден значок «Ясности», что именно сотрудник увидит, на странице [«Окно и значок на компьютере»](client.html).

Если нужно проверить установку, откройте в консоли «Компьютеры»: компьютер должен быть «На связи».
