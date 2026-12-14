---
title: Установка сервера
nav: Установка сервера
description: Как поставить сервер «Ясности» на Linux или Windows и войти в консоль.
---

Сервер ставится один раз, в закрытом контуре, интернет не нужен: всё необходимое лежит в установщике. Компьютеры сотрудников подключаются потом установщиком отдела ([Установка на компьютеры](install-client.html)).

## Что скачать

| Файл | Для чего |
|---|---|
| `yasnost-server-1.0.0-linux-amd64.tar.gz` | сервер для Linux x86_64: `install.sh`, встроенная PostgreSQL 17, консоль, пакеты для компьютеров |
| `yasnost-server_1.0.0_amd64.deb` | тот же сервер пакетом для Debian и Ubuntu |
| `yasnost-server-1.0.0-setup.exe` | сервер для Windows: установщик с мастером |
| `SHA256SUMS` | контрольные суммы всех файлов релиза |

Перед установкой проверьте файлы: положите `SHA256SUMS` рядом и выполните `sha256sum -c SHA256SUMS` (на Windows — `Get-FileHash` и сравнение суммы глазами). Установщики Windows пока не подписаны сертификатом доверенного издателя, поэтому Windows может показать предупреждение «Неизвестный издатель». Нажмите «Подробнее», затем «Выполнить в любом случае».

## Linux

```bash
tar -xzf yasnost-server-1.0.0-linux-amd64.tar.gz
sudo ./yasnost-server-1.0.0-linux-amd64/install.sh
```

Или пакетом: `sudo apt install ./yasnost-server_1.0.0_amd64.deb`.

Установщик ставит службы systemd (запуск при загрузке, перезапуск при сбое), встроенную PostgreSQL 17, создаёт внутренний удостоверяющий центр и сертификаты, включает ротацию журналов и ежедневную резервную копию. В конце он спрашивает логин и пароль владельца и печатает адрес консоли. Логин может содержать только латиницу, цифры, точку, дефис и подчёркивание, от 2 до 64 символов. Пароль не короче 12 символов.

Без терминала: `--owner-login ЛОГИН --owner-password-file ФАЙЛ --accept-license`. Свою PostgreSQL указывает `--db-url`; остальные параметры (адрес сервера, порты, организация, часовой пояс) показывает `./install.sh --help`.

Распознавание текста на снимках работает, если поставить `sudo apt install tesseract-ocr tesseract-ocr-rus`. Без него всё остальное работает, но поиска по тексту снимков не будет.

## Windows

Запустите `yasnost-server-1.0.0-setup.exe` от имени администратора. Окно называется «Установка сервера „Ясности“». Мастер проходит шесть шагов:

1. **Начало.** Что будет поставлено: служба «Ясность — сервер», встроенная PostgreSQL 17 или своя (15 и новее), два порта в брандмауэре, папка данных. Здесь же лицензии компонентов.
2. **Соглашение.** Дальше можно идти после отметки «Принимаю».
3. **Параметры.** Адрес сервера в сети, порт панели (по умолчанию 8080), порт для компьютеров (8443), встроенная или своя PostgreSQL, название организации и папка программы. Папку можно выбрать кнопкой «Выбрать…».
4. **Владелец.** Логин, имя и пароль владельца панели. Правила те же, что на Linux: логин из латиницы, цифр, точки, дефиса и подчёркивания, пароль не короче 12 символов.
5. **Установка.** Мастер ставит библиотеку Visual C++ для встроенной PostgreSQL, раскладывает файлы, открывает порты в брандмауэре, запускает службу, создаёт владельца и ярлыки.
6. **Готово.** Адрес панели, состояние службы и папки программы и данных.

<figure class="shot">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/installer-server-params-dark.webp" type="image/webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/installer-server-params-dark.png">
  <source srcset="assets/img/installer-server-params-light.webp" type="image/webp">
  <img src="assets/img/installer-server-params-light.png" alt="Установщик сервера «Ясность», шаг «Параметры»: адрес сервера, порты панели и компьютеров, выбор встроенной или своей PostgreSQL, название организации, папка программы" width="1600" height="1280" loading="lazy">
</picture>
<figcaption>Шаг «Параметры»: адрес, порты и база данных.</figcaption>
</figure>

<figure class="shot">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/installer-server-owner-dark.webp" type="image/webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/installer-server-owner-dark.png">
  <source srcset="assets/img/installer-server-owner-light.webp" type="image/webp">
  <img src="assets/img/installer-server-owner-light.png" alt="Установщик сервера «Ясность», шаг «Владелец»: поля «Логин», «Имя», «Пароль» и «Повторите пароль»" width="1600" height="1280" loading="lazy">
</picture>
<figcaption>Шаг «Владелец»: логин и пароль для первого входа в панель.</figcaption>
</figure>

<figure class="shot">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/installer-server-done-dark.webp" type="image/webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/img/installer-server-done-dark.png">
  <source srcset="assets/img/installer-server-done-light.webp" type="image/webp">
  <img src="assets/img/installer-server-done-light.png" alt="Установщик сервера «Ясность», шаг «Готово»: заголовок «Сервер работает», адрес панели управления, состояние службы, владелец, папки программы и данных" width="1600" height="1280" loading="lazy">
</picture>
<figcaption>Шаг «Готово»: адрес панели и состояние службы.</figcaption>
</figure>

## Порты и каталоги

| Порт | Что | Кто подключается |
|---|---|---|
| 8080 | консоль и API | браузеры администраторов |
| 8443 | приём данных, HTTPS с взаимной проверкой сертификатов | компьютеры сотрудников |

Откройте оба порта в брандмауэре. Консоль отдаётся по обычному HTTP. Чтобы закрыть её HTTPS, поставьте перед ней обратный прокси с сертификатом организации и включите `YASNOST_SECURE_COOKIES=1`; без этого пароли ходят по сети открытым текстом. Пошаговая настройка: [«HTTPS для консоли»](https.html), а что ещё защищено и что нет — [«Как защищена система»](security.html).

На Linux программа лежит в `/opt/yasnost/current`, настройки в `/etc/yasnost/yasnost.env`, данные в `/var/lib/yasnost` (снимки, база, копии), журналы в `/var/log/yasnost`.

## Управление и копии

`sudo yasnostctl status | start | stop | restart | logs -f | backup | restore ФАЙЛ | owner-create | setup-url | version | uninstall [--purge]`. Владельца без терминала создаёт `owner-create --login ЛОГИН --password-file ФАЙЛ --accept-license`. Ежедневная копия делается сама и по умолчанию хранится 14 штук (`YASNOST_BACKUP_KEEP`). Вручную: `sudo yasnostctl backup`. Удаление без `--purge` оставляет данные.

## Первый вход

Откройте адрес консоли, который показал установщик, и войдите с логином и паролем, которые вы задали при установке. Дальше: создайте отделы («Отделы»), в «Установке» скачайте установщик для отдела и поставьте клиент на компьютеры. Начните с одного отдела и нескольких компьютеров: убедитесь, что они появились в «Компьютерах» со статусом «На связи» и получили настройки.
