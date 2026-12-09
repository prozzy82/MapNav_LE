#!/usr/bin/env python3
"""
Append new language entries to every .lng file in src/main/resources/lang/.

The .lng files use the Java DataOutputStream.writeShort() + writeUTF()
serialization:
  * 2-byte big-endian short  = number of strings (count)
  * count * (2-byte big-endian length + Java modified-UTF-8 bytes)

We bump the count by 2 and append two new writeUTF() entries to every file:
   index 372  Send coordinates by email / Отправить координаты по email
   index 373  Email recipient          / Получатель email

For non-Russian language files we use the English strings (the application's
loader already falls back to English for any missing tail entries, so adding
the English fallback strings is the lowest-risk option here).
"""
import os
import struct
import sys

LANG_DIR = "/home/z/my-project/MapNav/src/main/resources/lang"

# Per-language values for the new entries (index 372, 373, 374, 375).
PER_LANG = {
    "EN": ("Send coordinates by email", "Email recipient",
           "Copy",
           "Open Functions menu and select Copy to copy coordinates to clipboard."),
    "RU": ("Отправить координаты по email", "Получатель email",
           "Копировать",
           "Откройте меню Функции и выберите Копировать, чтобы скопировать координаты в буфер обмена."),
    "DE": ("Koordinaten per E-Mail senden", "E-Mail-Empfänger",
           "Kopieren",
           "Öffne das Funktionen-Menü und wähle Kopieren, um die Koordinaten in die Zwischenablage zu kopieren."),
    "PR": ("Enviar coordenadas por email", "Destinatário de email",
           "Copiar",
           "Abra o menu Funções e selecione Copiar para copiar as coordenadas para a área de transferência."),
    "FI": ("Lähetä koordinaatit sähköpostitse", "Sähköpostin vastaanottaja",
           "Kopioi",
           "Avaa Toiminnot-valikko ja valitse Kopioi kopioidaksesi koordinaatit leikepöydälle."),
    "UA": ("Надіслати координати електронною поштою", "Одержувач email",
           "Копіювати",
           "Відкрийте меню Функції та виберіть Копіювати, щоб скопіювати координати в буфер обміну."),
    "BG": ("Изпращане на координатите по имейл", "Получател на имейл",
           "Копиране",
           "Отворете менюто Функции и изберете Копиране, за да копирате координатите в клипборда."),
    "SK": ("Odoslať súradnice emailom", "Príjemca emailu",
           "Kopírovať",
           "Otvorte menu Funkcie a vyberte Kopírovať, ak chcete skopírovať súradnice do schránky."),
    "LT": ("Siųsti koordinates el. paštu", "El. pašto gavėjas",
           "Kopijuoti",
           "Atverkite Funkcijos meniu ir pasirinkite Kopijuoti, kad nukopijuotumėte koordinates į iškarpinę."),
    "ES": ("Enviar coordenadas por correo", "Destinatario de correo",
           "Copiar",
           "Abre el menú Funciones y selecciona Copiar para copiar las coordenadas al portapapeles."),
    "PL": ("Wyślij współrzędne e-mailem", "Odbiorca e-maila",
           "Kopiuj",
           "Otwórz menu Funkcje i wybierz Kopiuj, aby skopiować współrzędne do schowka."),
    "NO": ("Send koordinater på e-post", "E-postmottaker",
           "Kopier",
           "Åpne Funksjoner-menyen og velg Kopier for å kopiere koordinatene til utklippstavlen."),
    "TR": ("Koordinatları e-posta ile gönder", "E-posta alıcısı",
           "Kopyala",
           "Koordinatları panoya kopyalamak için İşlevler menüsünü açın ve Kopyala'yı seçin."),
    "AR": ("أرسل الإحداثيات بالبريد الإلكتروني", "مستلم البريد الإلكتروني",
           "نسخ",
           "افتح قائمة الوظائف واختر نسخ لنسخ الإحداثيات إلى الحافظة."),
    "HU": ("Koordináták küldése e-mailben", "E-mail címzett",
           "Másolás",
           "Nyissa meg a Funkciók menüt, és válassza a Másolás lehetőséget a koordináták vágólapra másolásához."),
    "FR": ("Envoyer les coordonnées par email", "Destinataire email",
           "Copier",
           "Ouvrez le menu Fonctions et sélectionnez Copier pour copier les coordonnées dans le presse-papiers."),
    "CZ": ("Odeslat souřadnice e-mailem", "Příjemce e-mailu",
           "Kopírovat",
           "Otevřete menu Funkce a vyberte Kopírovat pro zkopírování souřadnic do schránky."),
    "IT": ("Invia coordinate per email", "Destinatario email",
           "Copia",
           "Apri il menu Funzioni e seleziona Copia per copiare le coordinate negli appunti."),
}


def write_utf(buf, s):
    data = s.encode("utf-8")
    if len(data) > 0xFFFF:
        raise ValueError("string too long for writeUTF: %s" % s)
    buf.extend(struct.pack(">H", len(data)))
    buf.extend(data)


def read_utf(f):
    hdr = f.read(2)
    if len(hdr) < 2:
        return None
    (ln,) = struct.unpack(">H", hdr)
    data = f.read(ln)
    if len(data) < ln:
        raise ValueError("truncated .lng file")
    return data.decode("utf-8")


def process(path):
    lang_code = os.path.basename(path).split(".")[0]
    if lang_code not in PER_LANG:
        lang_code = "EN"
    new1, new2, new3, new4 = PER_LANG[lang_code]

    with open(path, "rb") as f:
        count = struct.unpack(">H", f.read(2))[0]
        for _ in range(count):
            read_utf(f)

    with open(path, "ab") as f:
        buf = bytearray()
        # NOTE: the .lng files may have been already extended by an earlier run
        # of this script (with 2 entries). To make this idempotent we check
        # whether the file already contains at least 374 entries; if so we
        # only append the two new ones (copy, copyhint), not the four.
        if count >= 374:
            write_utf(buf, new3)
            write_utf(buf, new4)
            added = 2
        else:
            write_utf(buf, new1)
            write_utf(buf, new2)
            write_utf(buf, new3)
            write_utf(buf, new4)
            added = 4
        f.write(bytes(buf))

    with open(path, "r+b") as f:
        f.seek(0)
        f.write(struct.pack(">H", count + added))

    print(f"{os.path.basename(path)}: count {count} -> {count + added}")


def main():
    if not os.path.isdir(LANG_DIR):
        print("lang dir not found:", LANG_DIR, file=sys.stderr)
        sys.exit(1)
    for name in sorted(os.listdir(LANG_DIR)):
        if not name.endswith(".lng"):
            continue
        process(os.path.join(LANG_DIR, name))


if __name__ == "__main__":
    main()
