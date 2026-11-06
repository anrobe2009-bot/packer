"""Reine Textaufbereitung ohne GUI, Netzwerk oder Originalimporte."""
import logging
import re

LOG = logging.getLogger(__name__)
MAX_ZEICHEN = 700
STANDARD_STIMME = "de-DE-KatjaNeural"
MARKE = "KI Stammtisch Cologne"
HINWEIS = ("Dieses Fenster erscheint nur beim ersten Start. "
           "Mit der Eingabetaste geht es weiter. "
           "Mit der Leertaste hört die Stimme auf.")
ERSATZ = ("Zu diesem Programm liegt keine Beschreibung bei. "
          "Näheres steht in der Datei LIESMICH.md im Programmordner.")
HAFTUNG = ("Dieses Programm wird ohne Gewährleistung bereitgestellt, "
           "die Nutzung erfolgt auf eigene Gefahr.")


def kuerzen(text, grenze=MAX_ZEICHEN):
    if grenze < 1:
        raise ValueError("Die Textgrenze muss positiv sein.")
    text = text.strip()
    if len(text) <= grenze:
        return text
    anfang = text[:grenze]
    for ende in (". ", "! ", "? ", ".\n"):
        stelle = anfang.rfind(ende)
        if stelle > grenze // 2:
            return anfang[:stelle + 1].strip()
    stelle = anfang.rfind(" ")
    return (anfang[:stelle] if stelle > 0 else anfang).strip()


def bereinigen(text):
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return " ".join(re.sub(r"[`*_#>]+", "", text).split())


def aus_markdown(text):
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    absaetze = []
    for block in text.split("\n\n"):
        if block.strip().startswith(("|", ">", "---", "===")):
            continue
        teile = []
        for zeile in block.strip().splitlines():
            zeile = zeile.strip()
            if not zeile or zeile.startswith(("|", ">", "---", "===")):
                continue
            if zeile.startswith("#"):
                zeile = zeile.lstrip("#").strip()
                if not zeile.endswith("?"):
                    continue
            teile.append(zeile)
        satz = re.sub(r"[*_`]", "", " ".join(teile))
        satz = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", satz)
        satz = re.sub(r"^\s*[-*]\s+", "", satz)
        satz = " ".join(satz.split())
        if len(satz) > 25:
            absaetze.append(satz)
        if sum(map(len, absaetze)) > MAX_ZEICHEN:
            break
    return "\n\n".join(absaetze)


def erster_absatz(text, maximal=420):
    for absatz in re.split(r"\n\s*\n", text):
        zeilen = [z for z in absatz.splitlines() if z.strip()
                  and not z.lstrip().startswith(("#", "```", "|", "-", "!["))]
        satz = bereinigen(" ".join(zeilen))
        if len(satz) >= 40:
            if len(satz) > maximal:
                satz = satz[:maximal].rsplit(" ", 1)[0].rstrip(",;:") + "."
            return satz
    return ""


def einfuehrungstexte(name, text):
    kurz = kuerzen(text or ERSATZ)
    dateitext = f"{name}\n{'-' * len(name)}\n\n{kurz}\n\n{HINWEIS}\n"
    sprachtext = f"{name} ist installiert und startet jetzt. {kurz} {HINWEIS}"
    return dateitext, sprachtext


def splash_text(name, marke=None):
    marke = marke or {}
    autor = str(marke.get("autor", "")).strip()
    lizenz = str(marke.get("lizenz", "MIT")).strip() or "MIT"
    teile = [name + "."]
    if autor:
        teile.append("Ein Werkzeug von " + autor + ".")
    teile.extend((f"Lizenz {lizenz}.", HAFTUNG,
                  "Weitergabe erwünscht – bitte vollständig, mit LICENSE.txt und NOTICE.txt.",
                  "Mit der Eingabetaste geht es weiter, sonst nach mindestens zehn Sekunden von selbst."))
    web = str(marke.get("web", "")).strip()
    if web:
        teile.insert(1, web + ".")
    return " ".join(teile)


def entwurf(anzeige, version, beschreibung):
    teile = [f"Willkommen bei {anzeige}, einem Werkzeug der {MARKE} Community."]
    if beschreibung:
        teile.append(beschreibung if beschreibung.endswith((".", "!", "?")) else beschreibung + ".")
    teile.extend((
        f"{anzeige} ist kostenlos. Auf dieser Seite können Sie das Programm in Fassung {version} für Linux herunterladen.",
        "So richten Sie es ein: Entpacken Sie die heruntergeladene ZIP-Datei und starten Sie darin die Datei installieren Punkt S H. Es öffnet sich ein Fenster, das Sie Schritt für Schritt durch die Installation führt. Zuerst erscheint ein Haftungsausschluss, den Sie ausdrücklich bestätigen. Danach fragt der Installer, ob installiert werden soll, und legt auf Wunsch einen Eintrag im Anwendungsmenü an.",
        f"Das Programm wird nur in Ihrem Benutzerordner eingerichtet und verändert keine Systemdateien. Die Nutzung erfolgt auf eigene Gefahr, ohne Gewährleistung. Viel Freude mit {anzeige}."))
    return " ".join(teile)


def woerter(text):
    return len(text.split())


def wartezeit(dauer_ms=0):
    return max(10000, max(0, int(dauer_ms)) + 1000)
