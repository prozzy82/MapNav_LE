# MapNav-LE 4.8.20 — Light Edition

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
