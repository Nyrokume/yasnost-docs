---
title: Установка на компьютеры
nav: Установка на компьютеры
description: Как поставить клиент на компьютеры сотрудников: по одному, массово и на Linux.
---

Клиент подключается к серверу по коду отдела. Код создаёт администратор в консоли: «Отделы» → выбрать отдел → «Создать код». В форме задаются подпись, срок действия и лимит компьютеров. Команду установки панель показывает один раз, потом код можно только отозвать.

## Что скачать

Пакеты раздаёт сам сервер: консоль → «Установка». Они же лежат в релизе.

| Файл | Для чего |
|---|---|
| `yasnost-client-1.0.0-setup.exe` | Windows, по одному компьютеру: окно с соглашением, код отдела вшит |
| `yasnost-agent-1.0.0-x64.msi` | Windows, для массовой раскатки |
| `yasnost-agent_1.0.0_amd64.deb`, `yasnost-agent-1.0.0-1.x86_64.rpm` | Linux (X11) |

## Windows

**По одному.** Скачайте клиент из раздела «Установка» своей консоли: код отдела уже внутри. Установщик проходит пять шагов: «Начало», «Соглашение», «Подключение», «Установка», «Готово». На «Начале» сотрудник видит, что будет записываться по настройкам отдела; на «Соглашении» отмечает «Принимаю», дальше всё само. Адрес сервера и сертификат уже внутри установщика, вводить ничего не нужно.

<figure class="shot">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/installer-client-welcome-dark.webp" type="image/webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/installer-client-welcome-dark.png">
  <source srcset="assets/img/installer-client-welcome-light.webp" type="image/webp">
  <img src="assets/img/installer-client-welcome-light.png" alt="Установщик клиента «Ясность», шаг «Начало»: название организации и список того, что записывается" width="1600" height="1280" loading="lazy">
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

Под кнопкой «Скачать» консоль предупреждает:

> Windows может предупредить, что издатель неизвестен: установщик пока без цифровой подписи. Нажмите «Подробнее», затем «Выполнить в любом случае».

Когда у установщика появится цифровая подпись, подсказку уберут.

<figure class="shot">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/console-install-dark.webp" type="image/webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/console-install-dark.png">
  <source srcset="assets/img/console-install-light.webp" type="image/webp">
  <img src="assets/img/console-install-light.png" alt="Консоль «Ясность», «Установка», вкладка «Установщик»: выбор отдела, кнопка «Скачать» и подсказка о неподписанном установщике" width="1440" height="900" loading="lazy">
</picture>
<figcaption>Установка: вкладки сверху, установщик для компьютера выбранного отдела и подсказка про предупреждение Windows.</figcaption>
</figure>

**Массово (GPO, SCCM).** Тихая установка не начнётся без явного согласия с лицензией:

```powershell
yasnost-client-1.0.0-setup.exe /quiet /ACCEPT_EULA=1
msiexec /i yasnost-agent-1.0.0-x64.msi /qn ACCEPT_EULA=1 SERVER=https://сервер:8443 TOKEN=КОД CA_SHA256=ОТПЕЧАТОК
```

Готовые команды с адресом, кодом и отпечатком сертификата сервера панель показывает в окне созданного кода.

## Linux

```bash
sudo dpkg -i yasnost-agent_1.0.0_amd64.deb
sudo yasnost-agent enroll --server https://сервер:8443 --token КОД --ca-sha256 ОТПЕЧАТОК
```

Для `.rpm` вместо `dpkg` — `rpm -i`. Для Ansible панель тоже даёт готовую команду. Сбор работает под X11; под Wayland он не поддержан: `yasnost-agent doctor` предупреждает, сбора нет.

## Что произойдёт после установки

Агент сверяет отпечаток сертификата сервера, регистрируется и получает свой сертификат. Компьютер появляется в выбранном отделе и получает его настройки. На компьютере виден значок «Ясности», что именно сотрудник увидит, на странице [«Окно и значок на компьютере»](client.html).

Если нужно проверить установку, откройте в консоли «Компьютеры»: компьютер должен быть «На связи».
