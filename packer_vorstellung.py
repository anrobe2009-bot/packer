# Packer, Linux-Weg: gesprochene Vorstellung fuer die Webseite.
#
# Dieselbe Erzeugung wie bei den vorhandenen Paketen: Edge TTS, Stimme
# de-DE-KatjaNeural (packer_einfuehrung.sprich_text). Der Text wird zuerst
# als Entwurf geschrieben und gezeigt; gesprochen wird erst nach Freigabe
# (--vorstellung-freigeben oder --vorstellung-text DATEI). Ist Edge TTS nicht
# erreichbar, wird das nur gemeldet - es wird nichts erfunden und keine
# Ersatzdatei angelegt.

import ast
import json
import logging
import os
import re

LOG = logging.getLogger("packer_linux.vorstellung")

MARKE = "KI Stammtisch Cologne"


def _bereinigen(text):
    """Markdown und Zeilenumbrueche entfernen, damit die Stimme Fliesstext liest."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[`*_#>]+", "", text)
    return " ".join(text.split())


def _erster_absatz(text, maximal=420):
    for absatz in re.split(r"\n\s*\n", text):
        zeilen = [z for z in absatz.splitlines() if z.strip() and not z.lstrip().startswith(("#", "```", "|", "-", "!["))]
        s = _bereinigen(" ".join(zeilen))
        if len(s) >= 40:
            if len(s) > maximal:
                s = s[:maximal].rsplit(" ", 1)[0].rstrip(",;:") + "."
            return s
    return ""


def meta_lesen(pfad):
    """kurz, beschreibung und stimme aus einer vorhandenen paket.json (nur lesen)."""
    try:
        with open(pfad, encoding="utf-8") as f:
            m = json.load(f)
        return {k: str(m.get(k, "")).strip() for k in ("kurz", "beschreibung", "stimme")}
    except (OSError, ValueError) as e:
        LOG.error("paket.json nicht lesbar: %s: %s", pfad, e)
        return {}


def beschreibung_finden(projekt, einstieg_pfad, kurz=None):
    """Kurze Beschreibung des Programms: --kurz, paket.json, README, Docstring."""
    if kurz:
        return _bereinigen(kurz)
    if projekt and os.path.isdir(projekt):
        m = meta_lesen(os.path.join(projekt, "paket.json"))
        b = m.get("beschreibung") or m.get("kurz")
        if b:
            return _bereinigen(b)
        for n in ("README.md", "readme.md", "README.txt", "README"):
            p = os.path.join(projekt, n)
            if os.path.isfile(p):
                try:
                    with open(p, encoding="utf-8", errors="replace") as f:
                        s = _erster_absatz(f.read())
                    if s:
                        return s
                except OSError as e:
                    LOG.error("README nicht lesbar: %s", e)
    if einstieg_pfad and os.path.isfile(einstieg_pfad):
        try:
            with open(einstieg_pfad, encoding="utf-8", errors="replace") as f:
                doc = ast.get_docstring(ast.parse(f.read()))
            if doc:
                s = _erster_absatz(doc, 300) or _bereinigen(doc)[:300]
                if s:
                    return s
        except (OSError, SyntaxError) as e:
            LOG.error("Docstring nicht lesbar: %s", e)
    return ""


def entwurf(anzeige, version, beschreibung):
    """Vorstellungstext von etwa einer Minute (rund 150 Woerter)."""
    teile = ["Willkommen bei %s, einem Werkzeug der %s Community." % (anzeige, MARKE)]
    if beschreibung:
        teile.append(beschreibung if beschreibung.endswith((".", "!", "?")) else beschreibung + ".")
    teile.append("%s ist kostenlos, der Quellcode liegt offen. Auf dieser Seite können Sie das "
                 "Programm in Fassung %s für Linux herunterladen." % (anzeige, version))
    teile.append("So richten Sie es ein: Entpacken Sie die heruntergeladene ZIP-Datei und starten Sie "
                 "darin die Datei installieren Punkt S H. Es öffnet sich ein Fenster, das Sie Schritt "
                 "für Schritt durch die Installation führt. Zuerst erscheint ein Haftungsausschluss, "
                 "den Sie ausdrücklich bestätigen. Danach fragt der Installer, ob installiert werden "
                 "soll, und legt auf Wunsch einen Eintrag im Anwendungsmenü an.")
    teile.append("Das Programm wird nur in Ihrem Benutzerordner eingerichtet und verändert keine "
                 "Systemdateien. Die Nutzung erfolgt auf eigene Gefahr, ohne Gewährleistung. "
                 "Viel Freude mit %s." % anzeige)
    return " ".join(teile)


def woerter(text):
    return len(text.split())


def sprechen(text, ziel_mp3, stimme=None, log=print):
    """Spricht den Text mit Edge TTS. Gibt True zurueck, wenn eine brauchbare
    MP3 entstanden ist; sonst False und eine Meldung - nichts wird erfunden."""
    meldungen = []
    try:
        import packer_einfuehrung as pe
    except Exception as e:
        LOG.error("packer_einfuehrung nicht ladbar: %s", e)
        log("Keine gesprochene Vorstellung: packer_einfuehrung nicht ladbar (%s)." % type(e).__name__)
        return False
    pfad = pe.sprich_text(ziel_mp3, text, stimme=stimme, log=meldungen.append)
    for m in meldungen:
        LOG.info("sprich_text: %s", m)
    if pfad and os.path.isfile(ziel_mp3):
        log("Vorstellung gesprochen (Edge TTS, %s): %s" % (stimme or pe.STANDARD_STIMME, ziel_mp3))
        return True
    log("Keine gesprochene Vorstellung erzeugt (Edge TTS nicht erreichbar oder nicht installiert). "
        + (meldungen[-1] if meldungen else ""))
    return False
