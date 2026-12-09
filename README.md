# MapNav-LE 4.8.20 — Light Edition

A fork of MapNav (original v4.8.18, by Pavel Raev). The goal of this fork is to remove non-functional features, update map servers, and add a function to display current coordinates as text (allowing them to be copied to the clipboard). Built and tested on a Nokia C3-00 (S40 6th Edition Feature Pack 1, CLDC 1.1 / MIDP 2.0).

## Changes compared to the original v4.8.18:
### Removed (non-functional or obsolete features):
Netradar — the netradar.ru server has long been offline. Removed the `netradar/*` classes (7 files), the "NetRadar" option under Settings, the NetRadar button in the main menu, the NetRadar traffic info screen, and the rendering of users on the map.
GT Mode — `misc/GTCanvas.java` and the "GT Mode" option under the "More" menu.
Sport Mode — `misc/SportCanvas.java` and the "Sport Mode" option under the "More" menu.
Flickr — `camera/FlickrList.java`, `camera/CameraTool.java`, and the "Flickr" option under the "More" menu. (The `camera/MD5.java` class has been kept, as it is required for GPX export.)
"Tell a friend" — `misc/SMSRecomend.java` and the corresponding option under the "More" menu.
"Support MapNav" — the "wallet" button under the "More" menu.
KML (WikiMapia) — option under the "More" menu. WikiMapia has shut down.
My POIs (gps-club.ru) — option under the "More" menu. The gps-club.ru service is no longer available.
Take a screenshot (MMS) — `RPMap/ScreenSend.java`, `RPMap/MMSMapSend.java`, `RPMap/FileScreenSend.java`, and the associated form. MMS is obsolete and does not function on modern networks.
TR-102 Mode — `misc/TR102Sender.java`. Emulation of the GlobalSat TR-102 GPS tracker is no longer relevant.
"Refresh" option added to the main map menu. Map tiles are already loaded automatically when scrolling or zooming.
### Added:
"Coordinates for sharing" — a new item under "More" (placed immediately after "Send coordinates" via SMS). It opens a text box containing coordinates in "lat,lon" format, which can be copied using the "Functions → Copy" menu (the standard S40 menu) and pasted into any other application (email, SMS, chat). The coordinates are retrieved from the current GPS fix or, as a fallback, from the center of the visible map area.
### Updated map server URLs (verified via `curl` as of December 2026).
The original URLs all used HTTP; over the past 10+ years, some servers have gone offline, while others have begun redirecting to HTTPS—a protocol that S40 cannot handle when using modern certificates (such as those from Let's Encrypt). Affected services include: Google Satellite, Google Street, Google Hybrid, OSM (main), OSM Render, MapQuest OSM, Yandex Maps, Yahoo Maps, Ask.com, and Bing Virtual Earth.


## License:
MIT (same as the original).


_________________
Форк [MapNav](https://github.com/magdel/MapNav) (оригинал v4.8.18, автор Pavel Raev).
Цель форка — убрать неработающие функции, обновить карту-серверы и добавить
формирование текущих координат в виде текста (для возможности копирования в буфер). Собран и протестирован на Nokia C3-00 (S40 6th
Edition Feature Pack 1, CLDC 1.1 / MIDP 2.0).

## Что изменилось по сравнению с оригиналом 4.8.18

### Удалено (неработающие или устаревшие функции)

- **Netradar** — сервер netradar.ru давно офлайн. Удалены классы `netradar/*`
  (7 файлов), пункт меню Settings → «NetRadar», кнопка NetRadar в главном
  меню, экран информации о трафике NetRadar, отрисовка пользователей на карте.
- **GT Mode** — `misc/GTCanvas.java` и пункт More → «GT Mode».
- **Sport Mode** — `misc/SportCanvas.java` и пункт More → «Sport Mode».
- **Flickr** — `camera/FlickrList.java`, `camera/CameraTool.java` и пункт
  More → «Flickr». (Класс `camera/MD5.java` оставлен — он нужен для GPX
  экспорта.)
- **«Рассказать другу»** — `misc/SMSRecomend.java` и пункт More.
- **«Поддержать MapNav»** — кнопка-кошелёк в More.
- **KML (WikiMapia)** — пункт More. WikiMapia закрылся.
- **Мои POI (gps-club.ru)** — пункт More. Сервис gps-club.ru недоступен.
- **Сделать скриншот (MMS)** — `RPMap/ScreenSend.java`, `RPMap/MMSMapSend.java`,
  `RPMap/FileScreenSend.java` и форма. MMS устарел, на современных сетях
  не работает.
- **TR-102 Mode** — `misc/TR102Sender.java`. Эмуляция GPS-трекера GlobalSat
  TR-102 неактуальна.
- **«Обновить»** в главном меню карты. Загрузка тайлов и так происходит
  автоматически при скролле/зуме.

### Добавлено

- **«Координаты для отправки»** — новый пункт в More (сразу после «Send
  coordinates» по SMS). Открывает TextBox с координатами в формате
  `lat,lon`, которые можно скопировать через меню «Функции → Копировать»
  (стандартное меню S40) и вставить в любое приложение (почта, SMS, чат).
  Координаты берутся из GPS-фикса, либо из центра видимой карты как fallback.

### Обновлены URL карт-серверов (проверены 2026-12 через curl)

Все исходные URL использовали HTTP и за 10+ лет часть серверов умерла,
часть — начала редиректить на HTTPS, который S40 не поддерживает с
современными сертификатами (Let's Encrypt).
Google Satellite
Google Street
Google Hybrid
OSM main
OSM Render
MapQuest OSM
Yandex Maps
Yahoo Maps
Ask.com
Bing Virtual Earth

## Лицензия

MIT (как и оригинал).
