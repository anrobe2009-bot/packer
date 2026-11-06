# Packer, Linux-Weg: baut aus einem Python-Projekt oder aus einzelnen
# Python-Dateien ein .tar.gz mit Fenster-Installer (zenity, Rueckfall: Text).
#
# Aufruf:  python3 packer.py PROJEKTORDNER | DATEI [DATEI ...]
#              [--einstieg DATEI] [--name NAME] [--ausgabe ORDNER]
#              [--version 1.0] [--logo PNG] [--kurz TEXT]
#              [--pfade-neutralisieren] [--webseite ORDNER] [--vorstellung MP3]
# Der Windows-Weg in packer.py bleibt unberuehrt; die Weiche steht am Ende
# von packer.py.
#
# Blank packen: Vor dem Bau und nach dem Bau werden alle Textdateien auf
# Zugangsdaten und persoenliche Pfade durchsucht (packer_blank.py). Bei
# Verdacht bricht der Bau ab und nennt Datei und Zeile.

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
import zipfile

import packer_blank
import packer_vorstellung

LOG = logging.getLogger("packer_linux")

MARKE = "KI Stammtisch Cologne"
AUTOR = "Robert Elbel"
# Ablage der Webseiten-Pakete (lokal; hochgeladen wird nie etwas)
WEBSEITEN_ORDNER = "/home/robert/maxfriends/pakete"


class Abbruch(Exception):
    """Der Bau wird absichtlich abgebrochen (Verdacht auf Geheimnisse u. a.)."""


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
# das Skript aufbrechen kann. @@NAME_KLAR@@ ist der Klartext (nur Anleitung).

INSTALLER = r'''#!/usr/bin/env bash
# Installer fuer @@ANZEIGE_KLAR@@
# Mit Fenster (zenity), wenn eine Bildschirmumgebung und zenity da sind;
# sonst als Text im Terminal. Erzwingen: ./installieren.sh --text
# Fuer automatische Tests: --vorgaben (Fragen mit Vorgabe beantworten) und
# --haftung-akzeptiert (Haftungsausschluss ausdruecklich bestaetigt).
set -u

NAME=@@NAME@@
ANZEIGE=@@ANZEIGE@@
VERSION=@@VERSION@@
TKINTER=@@TKINTER@@
ICON=@@ICON@@
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ZIEL="${HOME}/.local/share/${NAME}"
ANWENDUNGEN="${HOME}/.local/share/applications"
LOGORDNER="${XDG_STATE_HOME:-$HOME/.local/state}/$NAME"
TITEL="Installation von $ANZEIGE"
VORGABEN=0; HAFTUNG_OK=0; TEXTMODUS=0; FUER_MICH=0
for arg in "$@"; do
    case "$arg" in
        --vorgaben) VORGABEN=1 ;;
        --haftung-akzeptiert) HAFTUNG_OK=1 ;;
        --text) TEXTMODUS=1 ;;
        # Der Packer installiert das eigene Programm fuer den Entwickler:
        # alle Fragen mit Vorgabe, kein Haftungsfenster.
        --fuer-mich) FUER_MICH=1; VORGABEN=1; HAFTUNG_OK=1 ;;
    esac
done
FENSTER=0
if [ "$TEXTMODUS" = 0 ] && [ "$VORGABEN" = 0 ] && command -v zenity >/dev/null 2>&1 \
   && { [ -n "${DISPLAY:-}" ] || [ -n "${WAYLAND_DISPLAY:-}" ]; }; then
    FENSTER=1
fi
FEHLERDATEI="$(mktemp 2>/dev/null || echo /tmp/installer-fehler.$$)"
trap 'rm -f "$FEHLERDATEI" "${HAFTUNGSDATEI:-}"' EXIT

# --- Ein- und Ausgabe: Fenster oder Text ------------------------------
zen() { zenity --title="$TITEL" --no-markup "$@"; }

hinweis() {   # hinweis "Text"
    if [ "$FENSTER" = 1 ]; then zen --info --text="$1" >/dev/null 2>&1
    else echo; echo "$1"; fi
}

abbruch_meldung() {   # Fehlermeldung vor der Installation, beendet das Skript
    if [ "$FENSTER" = 1 ]; then zen --error --text="$1" >/dev/null 2>&1
    else echo "FEHLER: $1"; fi
    exit 1
}

frage() {   # frage "Text" j|n   -> Rueckgabe 0 = Ja, 1 = Nein
    local text="$1" vor="$2" a hinweistext
    if [ "$FENSTER" = 1 ]; then
        local extra=""
        [ "$vor" = n ] && extra="--default-cancel"
        zen --question --ok-label="Ja" --cancel-label="Nein" $extra --text="$text" >/dev/null 2>&1
        return
    fi
    if [ "$VORGABEN" = 1 ]; then
        echo "Frage: $text Vorgabe wird genommen: $([ "$vor" = j ] && echo Ja || echo Nein)."
        [ "$vor" = j ]; return
    fi
    if [ "$vor" = j ]; then hinweistext="Nur Eingabetaste bedeutet Ja."
    else hinweistext="Nur Eingabetaste bedeutet Nein."; fi
    while true; do
        echo
        echo "Frage: $text"
        echo "Antworten Sie mit j fuer Ja oder n fuer Nein und druecken Sie die Eingabetaste. $hinweistext"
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

melde() {   # Fortschrittsmeldung: im Fenster als Text des Fortschrittsdialogs
    if [ "$FENSTER" = 1 ]; then echo "# $1"; else echo "$1"; fi
}

fehler() {   # nur innerhalb von installieren(): Meldung merken, abbrechen
    printf '%s\n' "$*" > "$FEHLERDATEI"
    [ "$FENSTER" = 1 ] || echo "FEHLER: $*"
    exit 1
}

ruhig() {   # Befehl im Fenster-Modus ins Protokoll statt auf den Bildschirm
    if [ "$FENSTER" = 1 ]; then
        mkdir -p "$LOGORDNER" && "$@" >> "$LOGORDNER/install.log" 2>&1
    else "$@"; fi
}

# --- Haftungsausschluss: Installation nur nach ausdruecklicher Bestaetigung
haftung() {
    HAFTUNGSDATEI="$(mktemp 2>/dev/null || echo /tmp/haftung.$$)"
    cat > "$HAFTUNGSDATEI" <<HAFTUNGSTEXT
Haftungsausschluss

$ANZEIGE wird von der KI Stammtisch Cologne Community kostenlos und ohne Gewährleistung bereitgestellt. Die Nutzung erfolgt auf eigene Gefahr. Für Schäden, Datenverlust oder andere Folgen der Installation oder der Nutzung wird keine Haftung übernommen.

Der Installer schreibt nur in Ihren Benutzerordner und verändert keine Systemdateien.

Lizenz: KI Stammtisch Cologne. Die Lizenzbedingungen stehen in der beiliegenden Datei LICENSE, falls sie dem Paket beiliegt. Weitergabe ist erwünscht, bitte vollständig und mit allen Lizenzdateien.
HAFTUNGSTEXT
    if [ "$FENSTER" = 1 ]; then
        if ! zen --text-info --filename="$HAFTUNGSDATEI" \
             --checkbox="Ich habe den Haftungsausschluss gelesen und bin einverstanden." \
             --ok-label="Weiter" --cancel-label="Abbrechen" >/dev/null 2>&1; then
            hinweis "Ohne Bestätigung des Haftungsausschlusses wird nichts installiert. Die Installation wurde beendet."
            exit 0
        fi
        return
    fi
    if [ "$FUER_MICH" = 1 ]; then
        echo "Eigene Installation durch den Packer: Der Haftungsausschluss entfaellt."
        return
    fi
    echo; cat "$HAFTUNGSDATEI"; echo
    if [ "$HAFTUNG_OK" = 1 ]; then
        echo "Der Haftungsausschluss wurde mit --haftung-akzeptiert ausdruecklich bestaetigt."
        return
    fi
    if [ "$VORGABEN" = 1 ]; then
        echo "Ohne ausdrueckliche Bestaetigung wird nichts installiert. Zum Bestaetigen mit --vorgaben bitte --haftung-akzeptiert angeben."
        exit 1
    fi
    echo "Zum Bestaetigen tippen Sie die Worte: ich stimme zu"
    echo "und druecken die Eingabetaste. Alles andere beendet die Installation, ohne etwas zu veraendern."
    read -r antwort || antwort=""
    antwort="$(printf '%s' "$antwort" | tr '[:upper:]' '[:lower:]')"
    if [ "$antwort" != "ich stimme zu" ]; then
        echo "Nicht bestaetigt. Es wurde nichts veraendert."
        exit 0
    fi
    echo "Bestaetigt."
}

# --- Ablauf ---------------------------------------------------------
hinweis "Willkommen bei der Installation von $ANZEIGE, Fassung $VERSION.

Als Nächstes erscheint der Haftungsausschluss. Danach werden Sie gefragt, ob installiert werden soll. Vorher wird nichts verändert."
haftung

command -v python3 >/dev/null 2>&1 \
    || abbruch_meldung "python3 wurde nicht gefunden. Installieren Sie es mit: sudo apt install python3"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' \
    || abbruch_meldung "Python 3.9 oder neuer wird gebraucht. Gefunden: $(python3 --version 2>&1)"
[ -d "$HIER/app" ] || abbruch_meldung "Der Ordner app fehlt neben dem Installer. Ist das Archiv vollständig entpackt?"

frage "Soll $ANZEIGE jetzt installiert werden?

Installationsordner: $ZIEL" j \
    || { hinweis "Installation abgebrochen. Es wurde nichts verändert."; exit 0; }
if [ -e "$ZIEL" ]; then
    frage "Der Ordner $ZIEL existiert schon. Soll die vorhandene Installation ersetzt werden? Der alte Ordner wird nur umbenannt, nicht gelöscht." j \
        || { hinweis "Installation abgebrochen. Es wurde nichts verändert."; exit 0; }
fi
PAKETE=0
if [ -f "$HIER/app/requirements.txt" ]; then
    frage "Das Programm nennt Zusatzpakete in requirements.txt. Sie werden mit pip aus dem Internet geladen und in einer eigenen Python-Umgebung abgelegt. Jetzt installieren?" j && PAKETE=1
fi
EINTRAG=0
frage "Soll ein Eintrag im Anwendungsmenü angelegt werden?" j && EINTRAG=1

# Schreibtisch-Ordner: xdg-user-dir, sonst Schreibtisch oder Desktop im Home
SCHREIBTISCH=""
if command -v xdg-user-dir >/dev/null 2>&1; then SCHREIBTISCH="$(xdg-user-dir DESKTOP 2>/dev/null)"; fi
[ "$SCHREIBTISCH" = "$HOME" ] && SCHREIBTISCH=""
if [ -z "$SCHREIBTISCH" ] || [ ! -d "$SCHREIBTISCH" ]; then
    SCHREIBTISCH=""
    for d in "$HOME/Schreibtisch" "$HOME/Desktop"; do [ -d "$d" ] && { SCHREIBTISCH="$d"; break; }; done
fi
VERKNUEPFUNG=0
if [ -n "$SCHREIBTISCH" ]; then
    frage "Soll eine Verknüpfung auf dem Schreibtisch angelegt werden?" j && VERKNUEPFUNG=1
fi

desktop_schreiben() {   # desktop_schreiben DATEI: .desktop-Datei, ausfuehrbar markiert
    local d="$1"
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
    } > "$d" || return 1
    chmod +x "$d" || return 1
    printf '%s\n' "$d" >> "$ZIEL/.verknuepfungen"
}

installieren() {
    melde "Dateien werden kopiert."
    [ "$FENSTER" = 1 ] && echo 10
    if [ -e "$ZIEL" ]; then
        ALT="${ZIEL}.alt-$(date +%Y%m%d-%H%M%S)"
        mv "$ZIEL" "$ALT" || fehler "Der alte Ordner konnte nicht umbenannt werden."
        melde "Alte Installation umbenannt nach: $ALT"
    fi
    mkdir -p "$ZIEL" || fehler "Der Ordner $ZIEL konnte nicht angelegt werden."
    cp -a "$HIER/app" "$ZIEL/app" || fehler "Kopieren der Programmdateien ist fehlgeschlagen."
    cp -a "$HIER/start.sh" "$HIER/deinstallieren.sh" "$ZIEL/" || fehler "Kopieren der Skripte ist fehlgeschlagen."
    for f in ANLEITUNG.txt LICENSE; do [ -f "$HIER/$f" ] && cp -a "$HIER/$f" "$ZIEL/"; done
    [ -n "$ICON" ] && [ -f "$HIER/$ICON" ] && cp -a "$HIER/$ICON" "$ZIEL/"
    chmod +x "$ZIEL/start.sh" "$ZIEL/deinstallieren.sh"
    melde "Dateien kopiert nach $ZIEL."
    [ "$FENSTER" = 1 ] && echo 40

    if [ "$PAKETE" = 1 ]; then
        melde "Python-Umgebung wird angelegt."
        ruhig python3 -m venv "$ZIEL/.venv" \
            || fehler "Die Python-Umgebung konnte nicht angelegt werden. Installieren Sie: sudo apt install python3-venv"
        melde "Zusatzpakete werden geladen. Das kann einige Minuten dauern."
        if ruhig "$ZIEL/.venv/bin/python" -m pip install --disable-pip-version-check -r "$ZIEL/app/requirements.txt"; then
            melde "Zusatzpakete installiert."
        else
            melde "WARNUNG: Nicht alle Zusatzpakete konnten installiert werden. Das Programm startet eventuell nicht."
            echo "Nicht alle Zusatzpakete konnten installiert werden. Nachholen: $ZIEL/.venv/bin/python -m pip install -r $ZIEL/app/requirements.txt" >> "$FEHLERDATEI.warnung"
        fi
    fi
    [ "$FENSTER" = 1 ] && echo 80

    if [ "$TKINTER" = 1 ]; then
        PYX="python3"; [ -x "$ZIEL/.venv/bin/python" ] && PYX="$ZIEL/.venv/bin/python"
        if ! "$PYX" -c "import tkinter" >/dev/null 2>&1; then
            melde "WARNUNG: tkinter fehlt."
            echo "Das Programm braucht tkinter. Installieren Sie: sudo apt install python3-tk" >> "$FEHLERDATEI.warnung"
        fi
    fi
    # Angelegte Verknuepfungen merkt sich der Installer, die Deinstallation
    # entfernt genau diese Dateien.
    : > "$ZIEL/.verknuepfungen"
    if [ "$EINTRAG" = 1 ]; then
        melde "Menüeintrag wird angelegt."
        mkdir -p "$ANWENDUNGEN" || fehler "Der Ordner $ANWENDUNGEN konnte nicht angelegt werden."
        desktop_schreiben "$ANWENDUNGEN/$NAME.desktop" || fehler "Der Menüeintrag konnte nicht geschrieben werden."
        command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$ANWENDUNGEN" >/dev/null 2>&1
        melde "Menüeintrag angelegt."
    fi
    if [ "$VERKNUEPFUNG" = 1 ]; then
        melde "Verknüpfung auf dem Schreibtisch wird angelegt."
        desktop_schreiben "$SCHREIBTISCH/$ANZEIGE.desktop" || fehler "Die Verknüpfung auf dem Schreibtisch konnte nicht geschrieben werden."
        # Dateimanager (GNOME, Zorin) fragen sonst bei jedem Start nach Vertrauen
        command -v gio >/dev/null 2>&1 && gio set "$SCHREIBTISCH/$ANZEIGE.desktop" metadata::trusted true >/dev/null 2>&1
        melde "Verknüpfung auf dem Schreibtisch angelegt."
    fi
    [ "$FENSTER" = 1 ] && echo 100
    exit 0
}

if [ "$FENSTER" = 1 ]; then
    installieren | zen --progress --pulsate --auto-close --no-cancel --text="Installation läuft. Bitte warten." >/dev/null 2>&1
    RC=${PIPESTATUS[0]}
else
    ( installieren )
    RC=$?
fi
if [ "$RC" -ne 0 ]; then
    MELDUNG="Die Installation ist fehlgeschlagen."
    [ -s "$FEHLERDATEI" ] && MELDUNG="$MELDUNG
$(cat "$FEHLERDATEI")"
    if [ "$FENSTER" = 1 ]; then zen --error --text="$MELDUNG" >/dev/null 2>&1; fi
    exit 1
fi

FERTIG="Die Installation von $ANZEIGE ist fertig.

Starten: im Anwendungsmenü oder mit $ZIEL/start.sh
Deinstallieren: $ZIEL/deinstallieren.sh
Fehlermeldungen beim Start stehen in: $LOGORDNER/start.log"
[ -s "$FEHLERDATEI.warnung" ] && FERTIG="$FERTIG

Achtung: $(cat "$FEHLERDATEI.warnung")"
rm -f "$FEHLERDATEI.warnung"
hinweis "$FERTIG"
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
# Deinstallation fuer @@ANZEIGE_KLAR@@ (Fenster mit zenity, sonst Text)
NAME=@@NAME@@
ANZEIGE=@@ANZEIGE@@
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ERWARTET="${HOME}/.local/share/${NAME}"
FENSTER=0
if [ "${1:-}" != "--text" ] && command -v zenity >/dev/null 2>&1 \
   && { [ -n "${DISPLAY:-}" ] || [ -n "${WAYLAND_DISPLAY:-}" ]; }; then FENSTER=1; fi
if [ "$HIER" != "$ERWARTET" ]; then
    MELDUNG="Dieses Skript liegt nicht im erwarteten Ordner $ERWARTET. Es wird nichts gelöscht."
    if [ "$FENSTER" = 1 ]; then zenity --error --no-markup --title="Deinstallation von $ANZEIGE" --text="$MELDUNG"
    else echo "FEHLER: $MELDUNG"; fi
    exit 1
fi
FRAGE="Soll $ANZEIGE entfernt werden? Der Ordner $HIER samt Python-Umgebung, der Menüeintrag und die Verknüpfung auf dem Schreibtisch werden gelöscht."
if [ "$FENSTER" = 1 ]; then
    zenity --question --no-markup --default-cancel --ok-label="Ja" --cancel-label="Nein" \
        --title="Deinstallation von $ANZEIGE" --text="$FRAGE" || exit 0
else
    echo "Frage: $FRAGE"
    echo "Antworten Sie mit j fuer Ja oder n fuer Nein und druecken Sie die Eingabetaste. Nur Eingabetaste bedeutet Nein."
    read -r a
    a="$(printf '%s' "$a" | tr '[:upper:]' '[:lower:]')"
    case "$a" in
        j|ja|y|yes) ;;
        *) echo "Abgebrochen. Es wurde nichts veraendert."; exit 0 ;;
    esac
fi
rm -f "${HOME}/.local/share/applications/$NAME.desktop"
# Verknuepfungen (Menue und Schreibtisch): nur Dateien entfernen, die auf
# genau dieses Programm zeigen.
if [ -f "$HIER/.verknuepfungen" ]; then
    while IFS= read -r v; do
        case "$v" in
            *.desktop) [ -f "$v" ] && grep -qF "$HIER/start.sh" "$v" && rm -f -- "$v" ;;
        esac
    done < "$HIER/.verknuepfungen"
fi
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "${HOME}/.local/share/applications" >/dev/null 2>&1
cd "$HOME" && rm -rf -- "$HIER"
if [ "$FENSTER" = 1 ]; then
    zenity --info --no-markup --title="Deinstallation von $ANZEIGE" --text="$ANZEIGE wurde entfernt."
else
    echo "Menueeintrag und Programmordner entfernt. Deinstallation fertig."
fi
'''

ANLEITUNG = '''INSTALLATIONSANLEITUNG - @@ANZEIGE_KLAR@@
Fassung @@VERSION_KLAR@@

Voraussetzung: Linux (getestet auf Zorin/Ubuntu 24.04) mit python3 ab 3.9.
Fuer Zusatzpakete: Internetzugang und das Paket python3-venv
(sudo apt install python3-venv). Fuer das Installationsfenster: zenity
(sudo apt install zenity); ohne zenity laeuft der Installer als Text.

1. Heruntergeladene Datei entpacken:
   ZIP von der Webseite:  unzip @@ZIP_KLAR@@
                          (oder im Dateimanager "Hier entpacken")
   tar.gz:                tar -xzf @@ARCHIV_KLAR@@
2. In den entstandenen Ordner wechseln:
   cd @@ORDNER_KLAR@@
3. Installer starten:
   ./installieren.sh
   (Ist die Datei nicht ausfuehrbar: bash installieren.sh)
   Es erscheint ein Fenster: Willkommen, Haftungsausschluss (muss
   ausdruecklich bestaetigt werden), Frage ob installiert werden soll,
   Fortschritt, Fertig-Meldung. Ohne Bestaetigung des Haftungsausschlusses
   wird nichts installiert.
   Als Text im Terminal: ./installieren.sh --text

Installiert wird nach ~/.local/share/@@NAME_KLAR@@ und, wenn Sie es
bejahen, mit Eintrag im Anwendungsmenue und einer Verknuepfung auf dem
Schreibtisch. Das Programm wird nur in Ihrem Benutzerordner eingerichtet
und veraendert keine Systemdateien. Die Nutzung erfolgt auf eigene Gefahr,
ohne Gewaehrleistung.

Starten:        ~/.local/share/@@NAME_KLAR@@/start.sh
Deinstallieren: ~/.local/share/@@NAME_KLAR@@/deinstallieren.sh
Fehlermeldungen beim Start: ~/.local/state/@@NAME_KLAR@@/start.log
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


# ------------------------------------------------------------ Sammeln

def _sammeln_projekt(projekt, einstieg, log):
    """Projektmodus: Liste (voller Pfad, relativer Pfad) und Einstieg."""
    import packer
    if not os.path.isdir(projekt):
        raise ValueError("Projektordner nicht gefunden: " + projekt)
    einstieg = _einstieg_finden(projekt, einstieg)
    if not os.path.isfile(os.path.join(projekt, einstieg)):
        raise ValueError("Einstiegsdatei fehlt im Projekt: " + einstieg)
    dateien, weg = packer._project_files(projekt, mit_grund=True)
    paare = []
    for p in dateien:
        rel = os.path.relpath(p, projekt).replace(os.sep, "/")
        grund = packer_blank.zusatz_grund(rel)
        if grund:
            weg.append((rel, grund))
            continue
        paare.append((p, rel))
    for name, grund in weg:
        LOG.info("ausgelassen: %s (%s)", name, grund)
    log("%d Dateien aufgenommen, %d ausgelassen (Gruende im Protokoll)." % (len(paare), len(weg)))
    return paare, einstieg


def _sammeln_einzeln(dateien, einstieg, log):
    """Einzelmodus: ausdruecklich genannte Dateien. Was der Filter ablehnen
    wuerde, bricht den Bau ab - es wird nie still ausgelassen."""
    import packer
    paare, namen = [], set()
    for d in dateien:
        voll = os.path.abspath(d)
        if not os.path.isfile(voll):
            raise ValueError("Datei nicht gefunden: " + d)
        rel = os.path.basename(voll)
        if rel in namen:
            raise ValueError("Zwei Dateien heissen gleich: " + rel)
        namen.add(rel)
        grund = (packer._geheim_grund(rel, leser=None) or packer._skip_grund(rel)
                 or packer_blank.zusatz_grund(rel))
        if grund:
            raise Abbruch("%s darf nicht ins Paket (%s). Entfernen Sie die Datei "
                          "aus der Liste." % (rel, grund))
        paare.append((voll, rel))
    if einstieg:
        einstieg = einstieg.replace("\\", "/")
    else:
        py = [r for _, r in paare if r.endswith(".py")]
        if not py:
            raise ValueError("Keine Python-Datei dabei. Bitte --einstieg angeben.")
        einstieg = py[0]
    if einstieg not in namen:
        raise ValueError("Einstiegsdatei ist nicht unter den Dateien: " + einstieg)
    log("%d Einzeldatei(en) aufgenommen." % len(paare))
    return paare, einstieg


# ------------------------------------------------------------ Bauen

def _blank_pruefen(paare, neutralisieren, log, projekt_name=None):
    """Inhaltspruefung. Gibt {rel: neuer_text} fuer neutralisierte Dateien zurueck.
    Bekannte Fehlalarme (packer_blank_ausnahmen.json) werden namentlich gemeldet."""
    treffer, unpruefbar = packer_blank.pruefe_dateien(paare)
    LOG.info("Nicht pruefbar: %s", unpruefbar)
    if unpruefbar:
        log("%d Datei(en) nicht als Text pruefbar (Binaerdaten oder sehr gross), Liste im Protokoll." % len(unpruefbar))
    treffer, ausnahmen = packer_blank.ausnahmen_anwenden(treffer, projekt_name)
    for t, grund in ausnahmen:
        log("Bekannter Fehlalarm uebergangen: %s (%s). Grund: %s" % (t, t.art, grund))
        LOG.info("Ausnahme angewandt: %s Zeile %d (%s)", t.rel, t.zeile, grund)
    schluessel = [t for t in treffer if t.kategorie == "schluessel"]
    pfade = [t for t in treffer if t.kategorie == "pfad"]
    if schluessel:
        raise Abbruch("Moegliche Zugangsdaten im Paket, Bau abgebrochen:\n"
                      + packer_blank.bericht(schluessel)
                      + ("\nAusserdem persoenliche Pfade:\n" + packer_blank.bericht(pfade)
                         if pfade else "")
                      + "\nEntfernen Sie die Stellen aus dem Programm (Umgebungsvariable "
                        "oder Einstellung des Nutzers) und bauen Sie neu. Es wurde nichts mitgenommen.")
    ersetzt = {}
    if pfade:
        if not neutralisieren:
            raise Abbruch("Persoenliche Pfade im Paket, Bau abgebrochen:\n"
                          + packer_blank.bericht(pfade)
                          + "\nAendern Sie die Stellen, oder bauen Sie mit "
                            "--pfade-neutralisieren (der Benutzername wird dann im Paket "
                            "durch 'benutzer' ersetzt, Ihre Originaldateien bleiben unveraendert).")
        for voll, rel in paare:
            if not any(t.rel == rel for t in pfade):
                continue
            with open(voll, "rb") as f:
                text = f.read().decode("utf-8", errors="replace")
            neu, n = packer_blank.pfade_neutralisieren(text)
            ersetzt[rel] = neu
            log("Pfade neutralisiert in %s: %d Stelle(n) (nur im Paket, nicht im Projekt)." % (rel, n))
            LOG.info("neutralisiert: %s (%d)", rel, n)
    return ersetzt


def _endkontrolle_funde(eintraege, projekt_name):
    """eintraege: Iterable (relativer Pfad, Bytes). Gibt die Funde ohne bekannte Ausnahmen zurueck."""
    funde = []
    for rel, daten in eintraege:
        t = packer_blank.pruefe_bytes(rel, daten)
        funde.extend(t or [])
    funde, _ = packer_blank.ausnahmen_anwenden(funde, projekt_name)
    return funde


def _endkontrolle(archiv, projekt_name=None):
    """Liest das fertige .tar.gz und sucht darin noch einmal."""
    def lauf():
        with tarfile.open(archiv, "r:gz") as tar:
            for m in tar.getmembers():
                if m.isfile() and "/app/" in "/" + m.name:
                    yield m.name.split("/app/", 1)[-1], tar.extractfile(m).read(packer_blank.MAX_BYTES + 1)
    return _endkontrolle_funde(lauf(), projekt_name)


def _endkontrolle_zip(archiv, projekt_name=None):
    """Liest die fertige ZIP und sucht darin noch einmal."""
    def lauf():
        with zipfile.ZipFile(archiv) as zf:
            for i in zf.infolist():
                if not i.is_dir() and "/app/" in "/" + i.filename:
                    yield i.filename.split("/app/", 1)[-1], zf.read(i)[:packer_blank.MAX_BYTES + 1]
    return _endkontrolle_funde(lauf(), projekt_name)


def _zip_schreiben(stage, ordner, ziel_zip):
    """ZIP des Paketordners mit erhaltenen Ausfuehrungsrechten (installieren.sh)."""
    with zipfile.ZipFile(ziel_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for wurzel, dirs, dateien in os.walk(stage):
            dirs.sort()
            for fn in sorted(dateien):
                voll = os.path.join(wurzel, fn)
                arc = os.path.join(ordner, os.path.relpath(voll, stage)).replace(os.sep, "/")
                zi = zipfile.ZipInfo.from_file(voll, arc)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = (0o100000 | (os.stat(voll).st_mode & 0o777)) << 16
                with open(voll, "rb") as f:
                    zf.writestr(zi, f.read())


def _abhaengigkeiten(paare, stage, log, zusatz=None):
    """Sorgt dafuer, dass die Python-Pakete des Programms mitinstalliert werden.

    Liegt eine requirements.txt im Projekt, gilt sie. Sonst werden die
    Importe gelesen (Standardbibliothek und eigene Module fallen weg) und eine
    requirements.txt im Paket erzeugt. Gibt (benoetigt_tkinter) zurueck."""
    import packer
    py = [p for p, rel in paare if rel.endswith(".py")]
    eigene = set()
    for _, rel in paare:
        teile = rel.split("/")
        eigene.update(os.path.splitext(t)[0] for t in teile)
    benoetigt = {}
    try:
        benoetigt = packer._scan_requirements(py)
    except Exception:
        LOG.exception("Import-Analyse fehlgeschlagen")
    tk = "tkinter" in benoetigt or any(
        re.search(r"^\s*(import tkinter|from tkinter)", open(p, encoding="utf-8", errors="replace").read(), re.M)
        for p in py)
    benoetigt = {k: v for k, v in benoetigt.items() if k not in eigene and k != "tkinter"}
    # Nur Namen, die als Paket bekannt sind (Zuordnungstabelle des Packers oder
    # hier installiert). Ein Modul, das nur in einem anderen Projekt liegt
    # (z. B. "modelle"), darf nicht als PyPI-Name an pip gehen: dort koennte
    # ein fremdes Paket gleichen Namens liegen.
    try:
        import importlib.metadata as _md
        installiert = _md.packages_distributions()
    except Exception:
        LOG.exception("Paketliste nicht lesbar")
        installiert = {}
    unbekannt = []
    for k in list(benoetigt):
        if k in packer.PIP_NAMES:
            continue
        if k in installiert:
            benoetigt[k] = installiert[k][0]
        else:
            unbekannt.append(k)
            del benoetigt[k]
    if unbekannt:
        log("Nicht in requirements.txt aufgenommen (weder bekannt noch hier installiert): %s." % ", ".join(sorted(unbekannt)))
        LOG.warning("Importe ohne Paketnamen: %s", unbekannt)
    req =os.path.join(stage, "app", "requirements.txt")
    if any(rel == "requirements.txt" for _, rel in paare):
        log("requirements.txt des Projekts wird verwendet.")
        vorhanden = open(req, encoding="utf-8", errors="replace").read().lower().replace("_", "-")
        fehlend = sorted(v for k, v in benoetigt.items()
                         if v.lower().replace("_", "-") not in vorhanden
                         and k.lower().replace("_", "-") not in vorhanden)
        if fehlend:
            log("Hinweis: In requirements.txt fehlen vermutlich: %s." % ", ".join(fehlend))
            LOG.warning("requirements.txt unvollstaendig: %s", fehlend)
    elif benoetigt:
        with io.open(req, "w", encoding="utf-8", newline="\n") as f:
            f.write("# Vom Packer aus den Importen des Programms erzeugt.\n")
            if unbekannt:
                f.write("# Ohne Paketnamen nicht aufgenommen: %s\n" % ", ".join(sorted(unbekannt)))
            for v in sorted(set(benoetigt.values())):
                f.write(v + "\n")
        log("requirements.txt aus den Importen erzeugt: %s." % ", ".join(sorted(set(benoetigt.values()))))
    else:
        log("Keine Zusatzpakete noetig.")
    if zusatz:
        # Ergaenzung nur im Paket (nie im Projekt): geprueft vom Entwickler,
        # nur Pakete mit sicher bekanntem PyPI-Namen.
        with io.open(zusatz, encoding="utf-8") as f:
            z = f.read().rstrip() + "\n"
        with io.open(req, "a", encoding="utf-8", newline="\n") as f:
            f.write("\n# Vom Packer ergaenzt (Datei %s):\n%s" % (os.path.basename(zusatz), z))
        log("requirements.txt ergaenzt aus %s." % os.path.basename(zusatz))
    return tk


def bauen(quellen, ausgabe, name=None, einstieg=None, version="1.0",
          logo=None, kurz=None, neutralisieren=False, webseite=None,
          vorstellung=None, log=print, ziel_art="beide", webname=None,
          beschreibung=None, stimme=None, vorstellung_text=None,
          vorstellung_freigeben=False, paketjson=None, requirements_zusatz=None,
          ersetzen=False):
    """Baut das Paket.

    ziel_art: "mich" (Installation fuer den Entwickler), "webseite" (ZIP im
    Aufbau der Webseite) oder "beide". Hochgeladen wird nie etwas.
    Gibt den Pfad des .tar.gz zurueck (bei "mich" nur den Namen im Temp-Ordner)."""
    if ziel_art not in ("mich", "webseite", "beide"):
        raise ValueError("Unbekanntes Ziel: %r" % ziel_art)
    if isinstance(quellen, str):
        quellen = [quellen]
    meta = packer_vorstellung.meta_lesen(paketjson) if paketjson else {}
    kurz = kurz or meta.get("kurz") or None
    beschreibung = beschreibung or meta.get("beschreibung") or None
    stimme = stimme or meta.get("stimme") or None
    projekt = None
    if len(quellen) == 1 and os.path.isdir(quellen[0]):
        projekt = os.path.abspath(quellen[0])
        anzeige = name or os.path.basename(projekt)
        log("Modus: ganzes Projekt.")
        paare, einstieg = _sammeln_projekt(projekt, einstieg, log)
        lic_quelle = projekt
        projekt_name = os.path.basename(projekt)
    else:
        log("Modus: einzelne Dateien.")
        paare, einstieg = _sammeln_einzeln(quellen, einstieg, log)
        anzeige = name or os.path.splitext(paare[0][1])[0]
        lic_quelle = os.path.dirname(paare[0][0])
        projekt_name = os.path.basename(lic_quelle)
    kurzname = _slug(anzeige)
    netzname = webname or kurzname

    web_ordner = None
    if ziel_art in ("webseite", "beide"):
        web_ordner = os.path.join(os.path.abspath(webseite or WEBSEITEN_ORDNER), netzname)
        if os.path.exists(web_ordner) and ersetzen:
            # Nur ein Ordner, den dieser Packer selbst angelegt hat (Linux-Paket),
            # darf in seinen drei Dateien erneuert werden; nichts wird geloescht.
            try:
                with io.open(os.path.join(web_ordner, "paket.json"), encoding="utf-8") as f:
                    eigener = json.load(f).get("plattform") == "Linux"
            except (OSError, ValueError):
                eigener = False
            if not eigener:
                raise Abbruch("%s stammt nicht von diesem Packer (kein Linux-Paket); "
                              "er wird nicht ersetzt." % web_ordner)
        elif os.path.exists(web_ordner):
            raise Abbruch("Der Ordner %s gibt es schon. Vorhandene Pakete werden nie ueberschrieben; "
                          "waehlen Sie einen anderen Webseiten-Ordner oder Namen." % web_ordner)

    log("Pruefung auf Zugangsdaten und persoenliche Pfade.")
    ersetzt = _blank_pruefen(paare, neutralisieren, log, projekt_name)

    icon = ""
    if logo:
        if not os.path.isfile(logo):
            raise ValueError("Logo nicht gefunden: " + logo)
        icon = "icon.png"

    ordner = "%s-%s" % (kurzname, version)
    archiv = ordner + ".tar.gz"
    werte = {"NAME": kurzname, "ANZEIGE": anzeige, "EINSTIEG": einstieg,
             "ICON": icon, "VERSION": version, "ARCHIV": archiv,
             "ORDNER": ordner, "ZIP": netzname + ".zip"}

    work = tempfile.mkdtemp(prefix="packer_linux_")
    if ziel_art == "mich":
        ausgabe = os.path.join(work, "aus")
    os.makedirs(ausgabe, exist_ok=True)
    ziel = os.path.join(os.path.abspath(ausgabe), archiv)
    zip_pfad = os.path.join(work, netzname + ".zip")
    try:
        stage = os.path.join(work, ordner)
        os.makedirs(os.path.join(stage, "app"))
        log("Paketordner zusammenstellen.")
        for p, rel in paare:
            z = os.path.join(stage, "app", rel)
            os.makedirs(os.path.dirname(z), exist_ok=True)
            if rel in ersetzt:
                with io.open(z, "w", encoding="utf-8", newline="") as f:
                    f.write(ersetzt[rel])
                shutil.copymode(p, z)
            else:
                shutil.copy2(p, z)
        tk = _abhaengigkeiten(paare, stage, log, requirements_zusatz)
        werte["TKINTER"] = "1" if tk else "0"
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
        lic = os.path.join(lic_quelle, "LICENSE")
        if os.path.isfile(lic):
            shutil.copy2(lic, os.path.join(stage, "LICENSE"))

        log("Tarball schreiben.")
        tmp = ziel + ".teil"
        with tarfile.open(tmp, "w:gz") as tar:
            tar.add(stage, arcname=ordner, filter=_tar_filter)
        funde = _endkontrolle(tmp, projekt_name)
        if funde:
            os.remove(tmp)
            raise Abbruch("Endkontrolle im fertigen Archiv: noch Funde, Archiv verworfen:\n"
                          + packer_blank.bericht(funde))
        os.replace(tmp, ziel)
        if web_ordner:
            log("ZIP fuer die Webseite schreiben.")
            _zip_schreiben(stage, ordner, zip_pfad)
            funde = _endkontrolle_zip(zip_pfad, projekt_name)
            if funde:
                raise Abbruch("Endkontrolle in der ZIP: noch Funde, nichts abgelegt:\n"
                              + packer_blank.bericht(funde))
        log("Endkontrolle im Archiv: keine Zugangsdaten, keine persoenlichen Pfade.")
        log("Fertig: %s (%.1f MB)" % (ziel if ziel_art != "mich" else archiv,
                                      os.path.getsize(ziel) / 1e6))
        LOG.info("Fertig: %s", ziel)

        if ziel_art in ("mich", "beide"):
            fuer_mich_installieren(ziel, log)
        if web_ordner:
            text_pfad = os.path.join(os.path.abspath(ausgabe), "%s-vorstellung-entwurf.txt" % kurzname)
            webseite_ablegen(web_ordner, netzname, anzeige, version, kurz, beschreibung,
                             zip_pfad, vorstellung, vorstellung_text, vorstellung_freigeben,
                             stimme, projekt, os.path.join(stage, "app", einstieg),
                             text_pfad, log)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return ziel


def fuer_mich_installieren(tar_pfad, log=print):
    """Installiert das gebaute Paket fuer den Entwickler (Home des aufrufenden
    Nutzers): Menue, Schreibtisch-Verknuepfung, Python-Umgebung."""
    import subprocess
    tmp = tempfile.mkdtemp(prefix="packer_linux_inst_")
    try:
        with tarfile.open(tar_pfad, "r:gz") as tar:
            tar.extractall(tmp, filter="data") if sys.version_info >= (3, 12) else tar.extractall(tmp)
        ordner = os.path.join(tmp, os.listdir(tmp)[0])
        log("Installation fuer mich ...")
        r = subprocess.run(["bash", os.path.join(ordner, "installieren.sh"), "--fuer-mich"],
                           capture_output=True, text=True, timeout=1800)
        for zeile in r.stdout.splitlines():
            if zeile.strip():
                log("  " + zeile)
        if r.returncode != 0:
            LOG.error("Installation fuer mich fehlgeschlagen: %s", r.stderr[-500:])
            raise ValueError("Die Installation fuer mich ist fehlgeschlagen (Code %d)." % r.returncode)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def webseite_ablegen(ordner, netzname, anzeige, version, kurz, beschreibung, zip_pfad,
                     vorstellung, vorstellung_text, freigeben, stimme, projekt,
                     einstieg_pfad, entwurf_pfad, log=print):
    """Legt das Paket im Aufbau der vorhandenen Webseiten-Pakete ab (nur lokal):
        ORDNER/paket/NAME.zip
        ORDNER/audio/vorstellung.mp3   (nur mit freigegebenem Text oder fertiger MP3)
        ORDNER/paket.json
    Es wird nichts hochgeladen. Der Vorstellungstext wird immer als Entwurf neben
    das Archiv geschrieben (nie in den Webseiten-Ordner)."""
    os.makedirs(os.path.join(ordner, "paket"), exist_ok=True)
    ziel_zip = os.path.join(ordner, "paket", netzname + ".zip")
    shutil.copy2(zip_pfad, ziel_zip + ".teil")
    os.replace(ziel_zip + ".teil", ziel_zip)
    kurztext = kurz or "Werkzeug der %s Community" % MARKE
    langtext = beschreibung or kurztext
    meta = {"titel": "%s %s" % (MARKE, anzeige), "marke": MARKE, "autor": AUTOR,
            "version": version, "plattform": "Linux", "kurz": kurztext,
            "installer": "installieren.sh", "beschreibung": langtext}
    with io.open(os.path.join(ordner, "paket.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
        f.write("\n")

    # Vorstellung
    if vorstellung:
        if not os.path.isfile(vorstellung):
            raise ValueError("Vorstellung nicht gefunden: " + vorstellung)
        os.makedirs(os.path.join(ordner, "audio"), exist_ok=True)
        shutil.copy2(vorstellung, os.path.join(ordner, "audio", "vorstellung.mp3"))
        log("Vorstellung aus fertiger MP3 uebernommen.")
    else:
        if vorstellung_text:
            with io.open(vorstellung_text, encoding="utf-8") as f:
                text = f.read().strip()
            freigeben = True
        else:
            b = packer_vorstellung.beschreibung_finden(projekt, einstieg_pfad, langtext if beschreibung or kurz else None)
            text = packer_vorstellung.entwurf(anzeige, version, b)
        with io.open(entwurf_pfad, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        log("Vorstellungstext (%d Woerter) als Entwurf: %s" % (packer_vorstellung.woerter(text), entwurf_pfad))
        if freigeben:
            mp3 = os.path.join(ordner, "audio", "vorstellung.mp3")
            if not packer_vorstellung.sprechen(text, mp3, stimme, log):
                log("Das Paket liegt ohne gesprochene Vorstellung bereit.")
        else:
            log("Gesprochen wird erst nach Freigabe des Textes (--vorstellung-freigeben).")
    log("Webseiten-Ordner angelegt: %s (nichts hochgeladen)." % ordner)
    LOG.info("Webseitenordner: %s", ordner)


# ------------------------------------------------------------ Zielwahl

ZIELE = (("mich", "Nur für mich: auf diesem Rechner installieren, mit Menüeintrag und Schreibtisch-Verknüpfung"),
         ("webseite", "Nur für die Webseite: ZIP mit Fassung und Vorstellung im Webseiten-Ordner ablegen"),
         ("beide", "Beides"))


def ziel_waehlen(titel):
    """Fragt die Zielwahl per zenity-Fenster, sonst im Terminal.
    Gibt "mich", "webseite", "beide" oder None zurueck (keine Wahl = nichts bauen)."""
    import subprocess
    if shutil.which("zenity") and (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        cmd = ["zenity", "--list", "--radiolist", "--no-markup", "--title", "Packer: " + titel,
               "--text", "Wofür soll %s gepackt werden?" % titel,
               "--column", "Auswahl", "--column", "Kurzname", "--column", "Ziel",
               "--hide-column", "2", "--print-column", "2",
               "--ok-label", "Packen", "--cancel-label", "Abbrechen"]
        for i, (k, t) in enumerate(ZIELE):
            cmd += ["TRUE" if i == 0 else "FALSE", k, t]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True)
        except OSError:
            LOG.exception("zenity nicht startbar")
            r = None
        if r is not None:
            wahl = r.stdout.strip().split("|")[0].strip()
            return wahl if r.returncode == 0 and wahl in dict(ZIELE) else None
    if not sys.stdin.isatty():
        return None
    print("Wofür soll %s gepackt werden?" % titel)
    for i, (k, t) in enumerate(ZIELE, 1):
        print("  %d: %s" % (i, t))
    print("Zahl eingeben und Eingabetaste drücken. Alles andere bricht ab, es wird nichts gebaut.")
    try:
        n = int(input().strip())
    except (ValueError, EOFError):
        return None
    return ZIELE[n - 1][0] if 1 <= n <= len(ZIELE) else None


def main(argv=None):
    _logging_einrichten()
    ap = argparse.ArgumentParser(
        description="Baut ein Linux-Paket mit Fenster-Installer. Ziel: nur fuer mich, "
                    "nur fuer die Webseite oder beides.")
    ap.add_argument("quellen", nargs="*", help="Projektordner ODER einzelne Dateien")
    ap.add_argument("--ziel", choices=[k for k, _ in ZIELE],
                    help="mich | webseite | beide (ohne Angabe fragt der Packer; ohne Wahl wird nichts gebaut)")
    ap.add_argument("--einstieg", help="Startdatei (relativ zum Projekt)")
    ap.add_argument("--name", help="Anzeigename")
    ap.add_argument("--webname", help="Ordnername auf der Webseite (Vorgabe: Kurzname)")
    ap.add_argument("--ausgabe", default=os.getcwd(), help="Zielordner fuer das .tar.gz und den Textentwurf")
    ap.add_argument("--version", default="1.0")
    ap.add_argument("--logo", help="PNG fuer den Menueeintrag")
    ap.add_argument("--kurz", help="Kurzbeschreibung fuer paket.json")
    ap.add_argument("--beschreibung", help="Langbeschreibung fuer paket.json und Vorstellung")
    ap.add_argument("--paketjson", help="kurz/beschreibung/stimme aus einer vorhandenen paket.json lesen (nur lesen)")
    ap.add_argument("--pfade-neutralisieren", action="store_true", default=None,
                    help="persoenliche Pfade im Paket durch 'benutzer' ersetzen (Vorgabe bei Webseite und beide)")
    ap.add_argument("--pfade-behalten", action="store_true",
                    help="Pfade nicht ersetzen, sondern bei Fund abbrechen")
    ap.add_argument("--webseite", help="Ordner, in dem der Webseiten-Aufbau angelegt wird "
                                       "(Vorgabe: %s)" % WEBSEITEN_ORDNER)
    ap.add_argument("--vorstellung", help="fertige MP3 fuer die Webseite")
    ap.add_argument("--vorstellung-text", help="freigegebener Text (Datei), wird mit Edge TTS gesprochen")
    ap.add_argument("--requirements-zusatz", help="Datei mit zusaetzlichen Paketen, wird nur im Paket an requirements.txt angehaengt")
    ap.add_argument("--ersetzen", action="store_true",
                    help="ein vom Packer angelegtes Linux-Paket im Webseiten-Ordner in seinen Dateien erneuern (nichts wird geloescht)")
    ap.add_argument("--vorstellung-freigeben", action="store_true",
                    help="den erzeugten Entwurfstext als freigegeben behandeln und sprechen")
    a = ap.parse_args(argv)
    if not a.quellen:
        ap.print_usage()
        print("Bitte Projektordner oder Dateien angeben.")
        return 2
    ziel = a.ziel or ziel_waehlen(a.name or os.path.basename(os.path.abspath(a.quellen[0])))
    if not ziel:
        print("Keine Wahl getroffen. Es wurde nichts gebaut.")
        return 2
    neutral = a.pfade_neutralisieren
    if neutral is None:
        neutral = ziel in ("webseite", "beide")
    if a.pfade_behalten:
        neutral = False
    try:
        bauen(a.quellen, a.ausgabe, a.name, a.einstieg, a.version, a.logo,
              a.kurz, neutral, a.webseite, a.vorstellung, ziel_art=ziel, webname=a.webname,
              beschreibung=a.beschreibung, vorstellung_text=a.vorstellung_text,
              vorstellung_freigeben=a.vorstellung_freigeben, paketjson=a.paketjson,
              requirements_zusatz=a.requirements_zusatz, ersetzen=a.ersetzen)
        return 0
    except Abbruch as e:
        LOG.error("Abbruch: %s", e)
        print("ABBRUCH: %s" % e)
        return 3
    except Exception as e:
        LOG.exception("Bauen fehlgeschlagen")
        print("FEHLER: %s" % e)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
