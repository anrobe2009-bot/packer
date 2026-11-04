# Packer, Linux-Weg (Abschnitt 1): baut aus einem Python-Projekt ein .tar.gz
# mit Installationsanleitung (Text) und Text-Installer (Shell-Skript).
#
# Aufruf:  python3 packer.py PROJEKTORDNER [--einstieg DATEI] [--name NAME]
#                            [--ausgabe ORDNER] [--version 1.0] [--logo PNG]
# Der Windows-Weg in packer.py bleibt unberuehrt; die Weiche steht am Ende
# von packer.py.

import argparse
import io
import json
import logging
import os
import re
import shlex
import shutil
import sys
import tarfile
import tempfile

LOG = logging.getLogger("packer_linux")


def _logging_einrichten():
    """Fehler-Logging in packer_linux.log (Ort per PACKER_LINUX_LOG aenderbar)."""
    if LOG.handlers:
        return
    pfad = os.environ.get("PACKER_LINUX_LOG") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "packer_linux.log")
    LOG.setLevel(logging.INFO)
    try:
        h = logging.FileHandler(pfad, encoding="utf-8")
    except OSError:
        h = logging.StreamHandler(sys.stderr)
    h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    LOG.addHandler(h)


def _slug(name):
    """Dateisystemtauglicher Kurzname: a-z, 0-9, Bindestrich."""
    s = name.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        s = s.replace(a, b)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "programm"


# ---------------------------------------------------------------- Vorlagen
# Platzhalter @@NAME@@ werden mit shlex.quote ersetzt, damit kein Wert
# das Skript aufbrechen kann.

INSTALLER = r'''#!/usr/bin/env bash
# Text-Installer fuer @@ANZEIGE_KLAR@@
# Alles wird als Text ausgegeben; keine Farben, keine Fenster.
# Mit --vorgaben werden alle Fragen mit der genannten Vorgabe beantwortet.
set -u

NAME=@@NAME@@
ANZEIGE=@@ANZEIGE@@
EINSTIEG=@@EINSTIEG@@
ICON=@@ICON@@
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ZIEL="${HOME}/.local/share/${NAME}"
ANWENDUNGEN="${HOME}/.local/share/applications"
VORGABEN=0
[ "${1:-}" = "--vorgaben" ] && VORGABEN=1
SCHRITTE=6

fehler() { echo "FEHLER: $*"; exit 1; }

frage() {   # frage "Text" j|n   -> Rueckgabe 0 = Ja, 1 = Nein
    local text="$1" vor="$2" a hinweis
    if [ "$vor" = j ]; then hinweis="Nur Eingabetaste bedeutet Ja."
    else hinweis="Nur Eingabetaste bedeutet Nein."; fi
    if [ "$VORGABEN" = 1 ]; then
        echo "Frage: $text Vorgabe wird genommen: $([ "$vor" = j ] && echo Ja || echo Nein)."
        [ "$vor" = j ]; return
    fi
    while true; do
        echo
        echo "Frage: $text"
        echo "Antworten Sie mit j fuer Ja oder n fuer Nein und druecken Sie die Eingabetaste. $hinweis"
        if ! read -r a; then echo "Eingabe beendet. Installation abgebrochen."; exit 1; fi
        a="$(printf '%s' "$a" | tr '[:upper:]' '[:lower:]')"
        [ -z "$a" ] && a="$vor"
        case "$a" in
            j|ja|y|yes) echo "Antwort: Ja."; return 0 ;;
            n|nein|no)  echo "Antwort: Nein."; return 1 ;;
            *) echo "Das habe ich nicht verstanden. Bitte j oder n eingeben." ;;
        esac
    done
}

haftung() {
    # PLATZHALTER (Abschnitt 2): Hier kommt der Haftungsbildschirm, der
    # aktiv bestaetigt werden muss, mit der Lizenzangabe KI Stammtisch
    # Cologne. In dieser Fassung wird nur ein Hinweis ausgegeben.
    echo "Haftungshinweis: Dieser Abschnitt ist in dieser Fassung noch nicht eingebaut."
}

echo "Installation von $ANZEIGE"
echo "Dieser Installer arbeitet nur mit Text. Zu jedem Schritt wird der Zustand ausgegeben."
haftung

# --- Schritt 1: Voraussetzungen
echo
echo "Schritt 1 von $SCHRITTE: Voraussetzungen pruefen."
command -v python3 >/dev/null 2>&1 || fehler "python3 wurde nicht gefunden. Installieren Sie es mit: sudo apt install python3"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' \
    || fehler "Python 3.9 oder neuer wird gebraucht. Gefunden: $(python3 --version 2>&1)"
echo "Python gefunden: $(python3 --version 2>&1). Erledigt."
[ -d "$HIER/app" ] || fehler "Der Ordner app fehlt neben dem Installer. Archiv vollstaendig entpackt?"

# --- Schritt 2: Fragen
echo
echo "Schritt 2 von $SCHRITTE: Fragen."
echo "Installationsordner ist: $ZIEL"
frage "Soll $ANZEIGE dort installiert werden?" j || { echo "Installation abgebrochen. Es wurde nichts veraendert."; exit 0; }
if [ -e "$ZIEL" ]; then
    echo "Hinweis: Der Ordner existiert schon."
    frage "Soll die vorhandene Installation ersetzt werden? Der alte Ordner wird nur umbenannt, nicht geloescht." j \
        || { echo "Installation abgebrochen. Es wurde nichts veraendert."; exit 0; }
fi
PAKETE=0
if [ -f "$HIER/app/requirements.txt" ]; then
    echo "Das Programm nennt Zusatzpakete in requirements.txt. Sie werden mit pip aus dem Internet geladen und in einer eigenen Python-Umgebung abgelegt."
    frage "Sollen die Zusatzpakete jetzt installiert werden?" j && PAKETE=1
fi
EINTRAG=0
frage "Soll ein Eintrag im Anwendungsmenue angelegt werden?" j && EINTRAG=1

# --- Schritt 3: Dateien kopieren
echo
echo "Schritt 3 von $SCHRITTE: Dateien kopieren."
if [ -e "$ZIEL" ]; then
    ALT="${ZIEL}.alt-$(date +%Y%m%d-%H%M%S)"
    mv "$ZIEL" "$ALT" || fehler "Der alte Ordner konnte nicht umbenannt werden."
    echo "Alte Installation umbenannt nach: $ALT"
fi
mkdir -p "$ZIEL" || fehler "Der Ordner $ZIEL konnte nicht angelegt werden."
cp -a "$HIER/app" "$ZIEL/app" || fehler "Kopieren der Programmdateien ist fehlgeschlagen."
cp -a "$HIER/start.sh" "$HIER/deinstallieren.sh" "$ZIEL/" || fehler "Kopieren der Skripte ist fehlgeschlagen."
for f in ANLEITUNG.txt LICENSE; do [ -f "$HIER/$f" ] && cp -a "$HIER/$f" "$ZIEL/"; done
[ -n "$ICON" ] && [ -f "$HIER/$ICON" ] && cp -a "$HIER/$ICON" "$ZIEL/"
chmod +x "$ZIEL/start.sh" "$ZIEL/deinstallieren.sh"
echo "Dateien kopiert nach $ZIEL. Erledigt."

# --- Schritt 4: Zusatzpakete
echo
echo "Schritt 4 von $SCHRITTE: Zusatzpakete."
if [ "$PAKETE" = 1 ]; then
    echo "Python-Umgebung wird angelegt."
    python3 -m venv "$ZIEL/.venv" || fehler "Die Python-Umgebung konnte nicht angelegt werden. Installieren Sie: sudo apt install python3-venv"
    echo "Pakete werden geladen. Das kann einige Minuten dauern."
    if "$ZIEL/.venv/bin/python" -m pip install --disable-pip-version-check -r "$ZIEL/app/requirements.txt"; then
        echo "Zusatzpakete installiert. Erledigt."
    else
        echo "WARNUNG: Nicht alle Zusatzpakete konnten installiert werden. Das Programm startet eventuell nicht."
        echo "Nachholen: $ZIEL/.venv/bin/python -m pip install -r $ZIEL/app/requirements.txt"
    fi
else
    echo "Uebersprungen."
fi

# --- Schritt 5: Menueeintrag
echo
echo "Schritt 5 von $SCHRITTE: Menueeintrag."
if [ "$EINTRAG" = 1 ]; then
    mkdir -p "$ANWENDUNGEN" || fehler "Der Ordner $ANWENDUNGEN konnte nicht angelegt werden."
    DESK="$ANWENDUNGEN/$NAME.desktop"
    {
        echo "[Desktop Entry]"
        echo "Type=Application"
        echo "Name=$ANZEIGE"
        echo "Comment=$ANZEIGE starten"
        echo "Exec=\"$(printf '%s' "$ZIEL/start.sh" | sed 's/%/%%/g')\""
        echo "Path=$ZIEL/app"
        [ -n "$ICON" ] && [ -f "$ZIEL/$ICON" ] && echo "Icon=$ZIEL/$ICON"
        echo "Terminal=false"
        echo "Categories=Utility;"
    } > "$DESK" || fehler "Der Menueeintrag konnte nicht geschrieben werden."
    chmod +x "$DESK"
    command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$ANWENDUNGEN" >/dev/null 2>&1
    echo "Menueeintrag angelegt: $DESK. Erledigt."
else
    echo "Uebersprungen."
fi

# --- Schritt 6: Abschluss
echo
echo "Schritt 6 von $SCHRITTE: Abschluss."
echo "Installation fertig."
echo "Starten: $ZIEL/start.sh"
echo "Fehlermeldungen beim Start stehen in: ${XDG_STATE_HOME:-$HOME/.local/state}/$NAME/start.log"
echo "Deinstallieren: $ZIEL/deinstallieren.sh"
exit 0
'''

START = r'''#!/usr/bin/env bash
# Startet @@ANZEIGE_KLAR@@. Fehler landen im Protokoll, nicht im Nichts.
NAME=@@NAME@@
EINSTIEG=@@EINSTIEG@@
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOGORDNER="${XDG_STATE_HOME:-$HOME/.local/state}/$NAME"
mkdir -p "$LOGORDNER" 2>/dev/null
PY="$HIER/.venv/bin/python"
[ -x "$PY" ] || PY="$(command -v python3)"
[ -n "$PY" ] || { echo "python3 fehlt." >> "$LOGORDNER/start.log"; echo "python3 fehlt." >&2; exit 1; }
cd "$HIER/app" || exit 1
export PYTHONPATH="$HIER/app:$HIER/app/$(dirname "$EINSTIEG")${PYTHONPATH:+:$PYTHONPATH}"
echo "$(date '+%F %T') Start: $PY $EINSTIEG" >> "$LOGORDNER/start.log"
exec "$PY" "$HIER/app/$EINSTIEG" "$@" 2>> "$LOGORDNER/start.log"
'''

DEINSTALLER = r'''#!/usr/bin/env bash
# Text-Deinstallation fuer @@ANZEIGE_KLAR@@
NAME=@@NAME@@
ANZEIGE=@@ANZEIGE@@
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ERWARTET="${HOME}/.local/share/${NAME}"
echo "Deinstallation von $ANZEIGE"
if [ "$HIER" != "$ERWARTET" ]; then
    echo "FEHLER: Dieses Skript liegt nicht im erwarteten Ordner $ERWARTET. Es wird nichts geloescht."
    exit 1
fi
echo "Frage: Soll der Ordner $HIER samt Python-Umgebung und der Menueeintrag entfernt werden?"
echo "Antworten Sie mit j fuer Ja oder n fuer Nein und druecken Sie die Eingabetaste. Nur Eingabetaste bedeutet Nein."
read -r a
a="$(printf '%s' "$a" | tr '[:upper:]' '[:lower:]')"
case "$a" in
    j|ja|y|yes) ;;
    *) echo "Abgebrochen. Es wurde nichts veraendert."; exit 0 ;;
esac
rm -f "${HOME}/.local/share/applications/$NAME.desktop"
echo "Menueeintrag entfernt."
cd "$HOME" && rm -rf -- "$HIER"
echo "Programmordner entfernt. Deinstallation fertig."
'''

ANLEITUNG = '''INSTALLATIONSANLEITUNG - @@ANZEIGE_KLAR@@
Version @@VERSION_KLAR@@

Voraussetzung: Linux (getestet auf Zorin/Ubuntu 24.04) mit python3 ab 3.9.
Fuer Zusatzpakete: Internetzugang und das Paket python3-venv
(sudo apt install python3-venv).

1. Archiv entpacken:
   tar -xzf @@ARCHIV_KLAR@@
2. In den entstandenen Ordner wechseln:
   cd @@ORDNER_KLAR@@
3. Installer starten:
   ./installieren.sh
   Der Installer stellt Ja/Nein-Fragen. Antworten: j oder n, dann Eingabetaste.
   Jeder Schritt meldet seinen Zustand als Text. Farben werden nicht benutzt.
   Mit "./installieren.sh --vorgaben" werden alle Fragen mit ihrer Vorgabe
   beantwortet.

Installiert wird nach ~/.local/share/@@NAME_KLAR@@ und, wenn Sie es
bejahen, mit Eintrag im Anwendungsmenue.

Starten:       ~/.local/share/@@NAME_KLAR@@/start.sh
Deinstallieren: ~/.local/share/@@NAME_KLAR@@/deinstallieren.sh
Fehlermeldungen beim Start: ~/.local/state/@@NAME_KLAR@@/start.log

Hinweis: Der Haftungsbildschirm mit aktiver Bestaetigung ist in dieser
Fassung noch nicht eingebaut.
'''


def _fuellen(vorlage, werte):
    """Ersetzt @@KEY@@ (Shell-quotiert) und @@KEY_KLAR@@ (Klartext)."""
    for k, v in werte.items():
        vorlage = vorlage.replace("@@" + k + "@@", shlex.quote(v))
        vorlage = vorlage.replace("@@" + k + "_KLAR@@", v)
    return vorlage


def _einstieg_finden(projekt, einstieg):
    if einstieg:
        return einstieg.replace("\\", "/")
    try:
        with open(os.path.join(projekt, "paket.json"), encoding="utf-8") as f:
            e = json.load(f).get("einstieg")
            if e:
                return e.replace("\\", "/")
    except (OSError, ValueError):
        pass
    import packer
    e = packer._guess_entry(projekt)
    if e:
        return os.path.relpath(e, projekt).replace(os.sep, "/") \
            if os.path.isabs(e) else str(e).replace("\\", "/")
    raise ValueError("Kein Einstieg gefunden. Bitte --einstieg angeben.")


def _tar_filter(ti):
    ti.uid = ti.gid = 0
    ti.uname = ti.gname = "root"
    return ti


def bauen(projekt, ausgabe, name=None, einstieg=None, version="1.0",
          logo=None, log=print):
    """Baut das Tarball. Gibt den Pfad des .tar.gz zurueck."""
    import packer  # Filter und Geheimnispruefung des Windows-Wegs wiederverwenden

    projekt = os.path.abspath(projekt)
    if not os.path.isdir(projekt):
        raise ValueError("Projektordner nicht gefunden: " + projekt)
    anzeige = name or os.path.basename(projekt)
    kurz = _slug(anzeige)
    einstieg = _einstieg_finden(projekt, einstieg)
    if not os.path.isfile(os.path.join(projekt, einstieg)):
        raise ValueError("Einstiegsdatei fehlt im Projekt: " + einstieg)

    log("Schritt 1: Dateien sammeln (Filter und Geheimnispruefung wie unter Windows).")
    dateien, weg = packer._project_files(projekt, mit_grund=True)
    log("%d Dateien aufgenommen, %d ausgelassen." % (len(dateien), len(weg)))
    LOG.info("Sammeln %s: %d Dateien, %d ausgelassen", projekt, len(dateien), len(weg))
    verdacht = packer._geheimnis_verdacht(dateien)
    if verdacht:
        raise ValueError("Moegliche Zugangsdaten in: " + ", ".join(
            "%s (%s)" % t for t in verdacht))

    icon = ""
    if logo:
        if not os.path.isfile(logo):
            raise ValueError("Logo nicht gefunden: " + logo)
        icon = "icon.png"

    ordner = "%s-%s" % (kurz, version)
    archiv = ordner + ".tar.gz"
    werte = {"NAME": kurz, "ANZEIGE": anzeige, "EINSTIEG": einstieg,
             "ICON": icon, "VERSION": version, "ARCHIV": archiv,
             "ORDNER": ordner}

    os.makedirs(ausgabe, exist_ok=True)
    ziel = os.path.join(os.path.abspath(ausgabe), archiv)
    work = tempfile.mkdtemp(prefix="packer_linux_")
    try:
        stage = os.path.join(work, ordner)
        os.makedirs(os.path.join(stage, "app"))
        log("Schritt 2: Paketordner zusammenstellen.")
        for p in dateien:
            rel = os.path.relpath(p, projekt)
            z = os.path.join(stage, "app", rel)
            os.makedirs(os.path.dirname(z), exist_ok=True)
            shutil.copy2(p, z)
        for fn, vorlage, mode in (("installieren.sh", INSTALLER, 0o755),
                                  ("start.sh", START, 0o755),
                                  ("deinstallieren.sh", DEINSTALLER, 0o755),
                                  ("ANLEITUNG.txt", ANLEITUNG, 0o644)):
            pfad = os.path.join(stage, fn)
            with io.open(pfad, "w", encoding="utf-8", newline="\n") as f:
                f.write(_fuellen(vorlage, werte))
            os.chmod(pfad, mode)
        if icon:
            shutil.copy2(logo, os.path.join(stage, icon))
            os.chmod(os.path.join(stage, icon), 0o644)
        lic = os.path.join(projekt, "LICENSE")
        if os.path.isfile(lic):
            shutil.copy2(lic, os.path.join(stage, "LICENSE"))

        log("Schritt 3: Tarball schreiben.")
        tmp = ziel + ".teil"
        with tarfile.open(tmp, "w:gz") as tar:
            tar.add(stage, arcname=ordner, filter=_tar_filter)
        os.replace(tmp, ziel)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    log("Fertig: %s (%.1f MB)" % (ziel, os.path.getsize(ziel) / 1e6))
    LOG.info("Fertig: %s", ziel)
    return ziel


def main(argv=None):
    _logging_einrichten()
    ap = argparse.ArgumentParser(
        description="Baut ein Linux-Tarball mit Text-Installer.")
    ap.add_argument("projekt", nargs="?", help="Projektordner")
    ap.add_argument("--einstieg", help="Startdatei relativ zum Projekt")
    ap.add_argument("--name", help="Anzeigename")
    ap.add_argument("--ausgabe", default=os.getcwd(), help="Zielordner")
    ap.add_argument("--version", default="1.0")
    ap.add_argument("--logo", help="PNG fuer den Menueeintrag")
    a = ap.parse_args(argv)
    if not a.projekt:
        ap.print_usage()
        print("Unter Linux gibt es noch kein Fenster; bitte den Projektordner angeben.")
        return 2
    try:
        bauen(a.projekt, a.ausgabe, a.name, a.einstieg, a.version, a.logo)
        return 0
    except Exception as e:
        LOG.exception("Bauen fehlgeschlagen")
        print("FEHLER: %s" % e)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
