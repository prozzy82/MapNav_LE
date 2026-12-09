#!/usr/bin/env python3
"""
Rewrite entry 372 ("Send coordinates by email" -> "Coordinates for sending")
in every .lng file and append new keys 376..385 for the auto-send webhook
feature.

Strategy:
  1. Process EN.lng first - rewrite 372, append 376-385.
  2. For every other .lng file:
     - If shorter than 386 entries, pad with English fallback from EN.lng
       (LangHolder.getString() returns the integer key as a string for
       indices past the array length anyway, so this padding just makes
       the indexing consistent).
     - Replace entry 372 with the language-specific text.
     - Append entries 376-385 with the language-specific text (overwriting
       any English-padded values from step above).
"""
import os
import struct
import sys

LANG_DIR = "/home/z/my-project/MapNav/src/main/resources/lang"

NEW_372 = {
    "EN": "Coordinates for sending",
    "RU": "Координаты для отправки",
    "DE": "Koordinaten zum Senden",
    "PR": "Coordenadas para envio",
    "FI": "Koordinaatit lähetettäväksi",
    "UA": "Координати для відправки",
    "BG": "Координати за изпращане",
    "SK": "Súradnice na odoslanie",
    "LT": "Koordinatės siuntimui",
    "ES": "Coordenadas para enviar",
    "PL": "Współrzędne do wysłania",
    "NO": "Koordinater for sending",
    "TR": "Gönderilecek koordinatlar",
    "AR": "إحداثيات للإرسال",
    "HU": "Küldendő koordináták",
    "FR": "Coordonnées à envoyer",
    "CZ": "Souřadnice k odeslání",
    "IT": "Coordinate da inviare",
}

# New entries to append (indices 376..385).
NEW_ENTRIES = {
    "EN": [
        "Auto-send coordinates",      # 376 menu label
        "Webhook URL",                # 377
        "Interval (sec)",             # 378
        "Duration (min)",             # 379
        "Start",                      # 380
        "Stop",                       # 381
        "Status: ",                   # 382
        "Running, ",                  # 383
        " sec left",                  # 384
        "Stopped",                    # 385
    ],
    "RU": [
        "Авто-отправка координат",
        "URL вебхука",
        "Интервал (сек)",
        "Длительность (мин)",
        "Запустить",
        "Остановить",
        "Статус: ",
        "Работает, ",
        " сек осталось",
        "Остановлено",
    ],
    "DE": [
        "Auto-Koordinatenversand", "Webhook-URL", "Intervall (Sek)",
        "Dauer (Min)", "Start", "Stopp", "Status: ",
        "Läuft, ", " Sek übrig", "Gestoppt",
    ],
    "PR": [
        "Envio automático de coordenadas", "URL do webhook",
        "Intervalo (seg)", "Duração (min)", "Iniciar", "Parar",
        "Estado: ", "Executando, ", " seg restantes", "Parado",
    ],
    "FI": [
        "Automaattinen koordinaattien lähetys", "Webhook-URL",
        "Väli (s)", "Kesto (min)", "Aloita", "Pysäytä", "Tila: ",
        "Käynnissä, ", " s jäljellä", "Pysäytetty",
    ],
    "UA": [
        "Авто-відправка координат", "URL вебхука", "Інтервал (сек)",
        "Тривалість (хв)", "Запустити", "Зупинити", "Статус: ",
        "Працює, ", " сек залишилось", "Зупинено",
    ],
    "BG": [
        "Автоматично изпращане на координати", "URL на webhook",
        "Интервал (сек)", "Продължителност (мин)", "Старт", "Стоп",
        "Състояние: ", "Работи, ", " сек остават", "Спряно",
    ],
    "SK": [
        "Automatické odosielanie súradníc", "URL webhooku",
        "Interval (sek)", "Trvanie (min)", "Štart", "Stop", "Stav: ",
        "Beží, ", " sek ostáva", "Zastavené",
    ],
    "LT": [
        "Automatinis koordinačių siuntimas", "Webhook URL",
        "Intervalas (sek)", "Trukmė (min)", "Pradėti", "Stabdyti",
        "Būsena: ", "Veikia, ", " sek liko", "Sustabdyta",
    ],
    "ES": [
        "Envío automático de coordenadas", "URL del webhook",
        "Intervalo (seg)", "Duración (min)", "Iniciar", "Detener",
        "Estado: ", "Ejecutando, ", " seg restantes", "Detenido",
    ],
    "PL": [
        "Automatyczne wysyłanie współrzędnych", "URL webhooka",
        "Interwał (sek)", "Czas trwania (min)", "Uruchom", "Zatrzymaj",
        "Status: ", "Działa, ", " sek pozostało", "Zatrzymano",
    ],
    "NO": [
        "Automatisk sending av koordinater", "Webhook-URL",
        "Intervall (sek)", "Varighet (min)", "Start", "Stopp", "Status: ",
        "Kjører, ", " sek igjen", "Stoppet",
    ],
    "TR": [
        "Otomatik koordinat gönderimi", "Webhook URL", "Aralık (sn)",
        "Süre (dk)", "Başlat", "Durdur", "Durum: ", "Çalışıyor, ",
        " sn kaldı", "Durduruldu",
    ],
    "AR": [
        "الإرسال التلقائي للإحداثيات", "URL webhook", "الفاصل (ث)",
        "المدة (د)", "ابدأ", "إيقاف", "الحالة: ", "قيد التشغيل، ",
        " ث متبقية", "متوقف",
    ],
    "HU": [
        "Automatikus koordinátaküldés", "Webhook URL",
        "Intervallum (mp)", "Időtartam (perc)", "Indítás", "Leállítás",
        "Állapot: ", "Fut, ", " mp maradt", "Leállítva",
    ],
    "FR": [
        "Envoi automatique des coordonnées", "URL du webhook",
        "Intervalle (s)", "Durée (min)", "Démarrer", "Arrêter",
        "Statut : ", "En cours, ", " s restantes", "Arrêté",
    ],
    "CZ": [
        "Automatické odesílání souřadnic", "URL webhooku",
        "Interval (sek)", "Doba trvání (min)", "Spustit", "Zastavit",
        "Stav: ", "Běží, ", " sek zbývá", "Zastaveno",
    ],
    "IT": [
        "Invio automatico coordinate", "URL webhook", "Intervallo (sec)",
        "Durata (min)", "Avvia", "Ferma", "Stato: ", "In esecuzione, ",
        " sec rimanenti", "Fermato",
    ],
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


def read_all(path):
    with open(path, "rb") as f:
        count = struct.unpack(">H", f.read(2))[0]
        entries = []
        for _ in range(count):
            entries.append(read_utf(f))
    return entries


def write_all(path, entries):
    with open(path, "wb") as f:
        buf = bytearray()
        buf.extend(struct.pack(">H", len(entries)))
        for s in entries:
            write_utf(buf, s)
        f.write(bytes(buf))


def process_en(path):
    """Process EN.lng first - rewrite 372, append 376-385."""
    entries = read_all(path)
    if len(entries) > 372:
        entries[372] = NEW_372["EN"]
    # Append new entries (idempotent: check if already at 386).
    if len(entries) < 376:
        # Shouldn't happen — update_lng.py already grew EN.lng to 376.
        # Pad with empty strings up to 376 to be safe.
        while len(entries) < 376:
            entries.append("")
    if len(entries) < 386:
        for s in NEW_ENTRIES["EN"]:
            entries.append(s)
    write_all(path, entries)
    print(f"EN.lng: total {len(entries)}")
    return entries


def process_other(path, en_entries):
    """Process a non-English .lng file."""
    lang_code = os.path.basename(path).split(".")[0]
    if lang_code == "EN":
        return
    if lang_code not in NEW_372:
        lang_code = "EN"
    entries = read_all(path)
    # Pad with English fallbacks up to 386 entries.
    while len(entries) < 386:
        entries.append(en_entries[len(entries)])
    # Rewrite 372.
    if len(entries) > 372:
        entries[372] = NEW_372[lang_code]
    # Overwrite 376-385 with language-specific text.
    new_strings = NEW_ENTRIES[lang_code]
    for i, s in enumerate(new_strings):
        entries[376 + i] = s
    write_all(path, entries)
    print(f"{os.path.basename(path)}: total {len(entries)}")


def main():
    if not os.path.isdir(LANG_DIR):
        print("lang dir not found:", LANG_DIR, file=sys.stderr)
        sys.exit(1)
    en_path = os.path.join(LANG_DIR, "EN.lng")
    en_entries = process_en(en_path)
    for name in sorted(os.listdir(LANG_DIR)):
        if not name.endswith(".lng") or name == "EN.lng":
            continue
        process_other(os.path.join(LANG_DIR, name), en_entries)


if __name__ == "__main__":
    main()
