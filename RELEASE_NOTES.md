# MapNav-LE 4.8.20 — Light Edition

Форк [MapNav](https://github.com/magdel/MapNav) (оригинал v4.8.18, автор Pavel Raev).
Цель форка — убрать неработающие функции, обновить карту-серверы и добавить
отправку координат по email. Собран и протестирован на Nokia C3-00 (S40 6th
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
- **WebhookSender (авто-отправка координат на n8n)** — функция была добавлена
  и протестирована, но **не работает на Nokia S40** из-за ограничения
  платформы: J2ME Connector framework на S40 не подхватывает активный Wi-Fi
  bearer для HTTP-запросов из неподписанных MIDlet (ошибка «40-Error in HTTP
  operation»). Класс, форма и пункт меню полностью удалены.

### Упрощено

- **Экран «О программе»** — теперь показывает только название и версию
  приложения. Убраны проверка последней версии через интернет, ссылка на
  сайт, отображение свободной памяти и информации о последнем дебаге.

### Добавлено

- **«Координаты для отправки»** — новый пункт в More (сразу после «Send
  coordinates» по SMS). Открывает TextBox с координатами в формате
  `lat,lon`, которые можно скопировать через меню «Функции → Копировать»
  (стандартное меню S40) и вставить в любое приложение (почта, SMS, чат).
  Координаты берутся из GPS-фикса, либо из центра видимой карты как fallback.

### Исправлено

- **Bluetooth GPS monitor** — `BL_BLUETOOTH_MONITOR` по умолчанию был
  включён. Это приводило к тому, что при ~13 сек молчания GPS-приёмника
  приложение рвало BT-соединение и пыталось переподключиться, что на
  неподписанном MIDlet вызывает повторный запрос «Разрешить приложению
  доступ к коммуникационным приложениям?» каждые несколько минут.
  Теперь монитор **принудительно выключен** в коде (`RMSOption.java`),
  даже если в сохранённых настройках было `true`.

### Обновлены URL карт-серверов (проверены 2026-12 через curl)

Все исходные URL использовали HTTP и за 10+ лет часть серверов умерла,
часть — начала редиректить на HTTPS, который S40 не поддерживает с
современными сертификатами (Let's Encrypt).

| Тип карты | Старый URL (мёртвый) | Новый URL (рабочий) |
|---|---|---|
| Google Satellite | `http://khm1.google.com/kh/v=88&x=...` (404) | `http://mt1.google.com/vt/lyrs=s&x=...&y=...&z=...` |
| Google Street | `http://mt1.google.com/vt/lyrs=m@157000000&hl=ru&x=...` | без изменений (работал) |
| Google Hybrid | `http://mt0.google.com/vt/lyrs=h@157000000&hl=en&x=...` | без изменений (работал) |
| OSM main | `http://tile.openstreetmap.org/Z/X/Y.png` (301 → HTTPS) | `http://a.tile.opentopomap.org/Z/X/Y.png` |
| OSM Render | `http://a.tah.openstreetmap.org/Tiles/tile/...` (мёртвый) | `http://a.tile.opentopomap.org/...` (в `stringOptions` по умолчанию) |
| MapQuest OSM | `http://otile1.mqcdn.com/tiles/1.0.0/osm/...` (мёртвый с 2015) | `http://a.tile.opentopomap.org/...` |
| Yandex Maps | `http://vec02.maps.yandex.net/tiles?...` (мёртвый) | OpenTopoMap |
| Yahoo Maps | `png.maps.yimg.com`, `aerial.maps.yimg.com` (мёртвый) | Bing Virtual Earth |
| Ask.com | `mapcache*.ask.com`, `mapstatic*.ask.com` (мёртвый) | Bing Virtual Earth |
| Bing Virtual Earth | `*.ortho.tiles.virtualearth.net` | без изменений (работал) |

### Технические изменения сборки

- **Сборка через JDK 8** с `source 1.4 / target 1.4` (как в оригинале).
  JDK 21 не поддерживает target ниже 8, а target 8 генерирует
  `java/lang/StringBuilder` (появился в Java 5), которого нет в CLDC 1.1
  — на S40 это приводит к `Dexing error` в J2ME Loader или silent crash
  на реальном телефоне. CLDC-совместимый `StringBuffer` генерируется
  только с target 1.4.
- **Preverify через ProGuard 4.4** (`-microedition`). На настоящих S40
  JVM требует атрибуты `StackMap` в `.class` файлах для верификации.
  Оригинал собирался через `j2me-maven-plugin` с `proguardPreverify=true`;
  мой build-скрипт делает то же самое через `proguard-preverify.pro` и
  `scripts/build_jar.py`. ProGuard 7 падает на `jsr/ret` инструкциях
  (`NegativeStackSizeException`), поэтому pinned к 4.4.
- **`MIDlet-Push-1` убран из манифеста/JAD**. Эта инструкция заставляла
  S40 регистрировать push-registry для входящих SMS при установке, что
  в эмуляторе J2ME Loader вызывало ошибку установки «From:24789 sms».
- **`MIDlet-Name = MapNav-LE`, `MIDlet-Vendor = Community`, `MIDlet-Version = 4.8.20`**.
  Оригинал был `MapNav / Pavel Raev / 4.8.18`. Новые идентификаторы
  позволяют держать обе версии рядом на телефоне (S40 идентифицирует
  MIDlet-suite по паре Name+Vendor) и не конфликтуют с RMS оригинала.

## Структура меню More (11 пунктов)

| # | Пункт | Назначение |
|---|---|---|
| 0 | GeoCache | Кэши из geocaching.ru |
| 1 | Поиск | Поиск места по названию |
| 2 | Поиск маршрута | Поиск маршрута через KML/CloudMade |
| 3 | Внутренние карты | Меню внутренних карт |
| 4 | Внешние карты | Меню внешних карт |
| 5 | Отправить координаты (SMS) | Отправка координат по SMS |
| 6 | Координаты для отправки | TextBox с координатами, копирование в буфер |
| 7 | Точное местоположение | GPS-статистика |
| 8 | Сервис | Backup/restore настроек |
| 9 | Справка | Help |
| 10 | О программе | Только имя и версия |

## Файлы сборки

- `mapnav-le-4.8.20.jar` — приложение (preverified, 567 КБ)
- `mapnav-le-4.8.20.jad` — дескриптор установки

## Сборка из исходников

```bash
# Зависимости:
#  - JDK 8 (Temurin 8u432 работает)
#  - Maven 3.9
#  - ProGuard 4.4 (для preverify)

# 1. Клонировать репозиторий
git clone <this-fork-url> MapNav-LE
cd MapNav-LE

# 2. Установить JDK 8 и ProGuard 4.4, указать пути в scripts/build_jar.py
#    (по умолчанию /home/z/jdk8/jdk8u432-b06 и
#     /home/z/proguard/proguard4.4/lib/proguard.jar)

# 3. Скомпилировать и собрать JAR
mvn -o clean compile
python3 scripts/build_jar.py

# 4. Забрать файлы из download/
```

Скрипты:
- `scripts/build_jar.py` — компилирует классы, добавляет ресурсы,
  подписывает манифест, прогоняет JAR через ProGuard 4.4 для preverify,
  генерирует JAD с правильным размером.
- `scripts/update_lng.py` — добавляет Lang-ключи 372–375 (sendcemail,
  emailrec, copy, copyhint) во все 17 `.lng` файлов.
- `scripts/update_lng_v2.py` — переименовывает ключ 372 и добавляет
  ключи 376–385 (webhook — сейчас не используются, но Lang-файлы
  содержат записи на случай если функция вернётся).

## Лицензия

MIT (как и оригинал).
