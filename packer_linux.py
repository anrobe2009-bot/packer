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

import packer_blank

LOG = logging.getLogger("packer_linux")

MARKE = "KI Stammtisch Cologne"
AUTOR = "Robert Elbel"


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
ICON=@@ICON@@
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ZIEL="${HOME}/.local/share/${NAME}"
ANWENDUNGEN="${HOME}/.local/share/applications"
LOGORDNER="${XDG_STATE_HOME:-$HOME/.local/state}/$NAME"
TITEL="Installation von $ANZEIGE"
VORGABEN=0; HAFTUNG_OK=0; TEXTMODUS=0
for arg in "$@"; do
    case "$arg" in
        --vorgaben) VORGABEN=1 ;;
        --haftung-akzeptiert) HAFTUNG_OK=1 ;;
        --text) TEXTMODUS=1 ;;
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

    if [ "$EINTRAG" = 1 ]; then
        melde "Menüeintrag wird angelegt."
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
        } > "$DESK" || fehler "Der Menüeintrag konnte nicht geschrieben werden."
        chmod +x "$DESK"
        command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$ANWENDUNGEN" >/dev/null 2>&1
        melde "Menüeintrag angelegt."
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
FRAGE="Soll $ANZEIGE entfernt werden? Der Ordner $HIER samt Python-Umgebung und der Menüeintrag werden gelöscht."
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

1. Archiv entpacken:
   tar -xzf @@ARCHIV_KLAR@@
2. In den entstandenen Ordner wechseln:
   cd @@ORDNER_KLAR@@
3. Installer starten:
   ./installieren.sh
   Es erscheint ein Fenster: Willkommen, Haftungsausschluss (muss
   ausdruecklich bestaetigt werden), Frage ob installiert werden soll,
   Fortschritt, Fertig-Meldung. Ohne Bestaetigung des Haftungsausschlusses
   wird nichts installiert.
   Als Text im Terminal: ./installieren.sh --text

Installiert wird nach ~/.local/share/@@NAME_KLAR@@ und, wenn Sie es
bejahen, mit Eintrag im Anwendungsmenue.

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

def _blank_pruefen(paare, neutralisieren, log):
    """Inhaltspruefung. Gibt {rel: neuer_text} fuer neutralisierte Dateien zurueck."""
    treffer, unpruefbar = packer_blank.pruefe_dateien(paare)
    LOG.info("Nicht pruefbar: %s", unpruefbar)
    if unpruefbar:
        log("%d Datei(en) nicht als Text pruefbar (Binaerdaten oder sehr gross), Liste im Protokoll." % len(unpruefbar))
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
            log("Pfade neutralisiert in %s: %d Stelle(n)." % (rel, n))
            LOG.info("neutralisiert: %s (%d)", rel, n)
    return ersetzt


def _endkontrolle(archiv):
    """Liest das fertige Archiv und sucht darin noch einmal."""
    funde = []
    with tarfile.open(archiv, "r:gz") as tar:
        for m in tar.getmembers():
            if not m.isfile() or "/app/" not in "/" + m.name:
                continue
            daten = tar.extractfile(m).read(packer_blank.MAX_BYTES + 1)
            t = packer_blank.pruefe_bytes(m.name.split("/app/", 1)[-1], daten)
            funde.extend(t or [])
    return funde


def bauen(quellen, ausgabe, name=None, einstieg=None, version="1.0",
          logo=None, kurz=None, neutralisieren=False, webseite=None,
          vorstellung=None, log=print):
    """Baut das Tarball. quellen: ein Projektordner oder Liste von Dateien.
    Gibt den Pfad des .tar.gz zurueck."""
    if isinstance(quellen, str):
        quellen = [quellen]
    if len(quellen) == 1 and os.path.isdir(quellen[0]):
        projekt = os.path.abspath(quellen[0])
        anzeige = name or os.path.basename(projekt)
        log("Modus: ganzes Projekt.")
        paare, einstieg = _sammeln_projekt(projekt, einstieg, log)
        lic_quelle = projekt
    else:
        log("Modus: einzelne Dateien.")
        paare, einstieg = _sammeln_einzeln(quellen, einstieg, log)
        anzeige = name or os.path.splitext(paare[0][1])[0]
        lic_quelle = os.path.dirname(paare[0][0])
    kurzname = _slug(anzeige)

    log("Pruefung auf Zugangsdaten und persoenliche Pfade.")
    ersetzt = _blank_pruefen(paare, neutralisieren, log)

    icon = ""
    if logo:
        if not os.path.isfile(logo):
            raise ValueError("Logo nicht gefunden: " + logo)
        icon = "icon.png"

    ordner = "%s-%s" % (kurzname, version)
    archiv = ordner + ".tar.gz"
    werte = {"NAME": kurzname, "ANZEIGE": anzeige, "EINSTIEG": einstieg,
             "ICON": icon, "VERSION": version, "ARCHIV": archiv,
             "ORDNER": ordner}

    os.makedirs(ausgabe, exist_ok=True)
    ziel = os.path.join(os.path.abspath(ausgabe), archiv)
    work = tempfile.mkdtemp(prefix="packer_linux_")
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
        funde = _endkontrolle(tmp)
        if funde:
            os.remove(tmp)
            raise Abbruch("Endkontrolle im fertigen Archiv: noch Funde, Archiv verworfen:\n"
                          + packer_blank.bericht(funde))
        os.replace(tmp, ziel)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    log("Endkontrolle im Archiv: keine Zugangsdaten, keine persoenlichen Pfade.")
    log("Fertig: %s (%.1f MB)" % (ziel, os.path.getsize(ziel) / 1e6))
    LOG.info("Fertig: %s", ziel)
    if webseite:
        webseite_ablegen(webseite, kurzname, anzeige, version, kurz, ziel, vorstellung, log)
    return ziel


def webseite_ablegen(basis, kurzname, anzeige, version, kurz, archiv, vorstellung, log=print):
    """Legt das Paket im Aufbau der Webseite ab (nur lokal, kein Hochladen):
        BASIS/NAME/paket/NAME-VERSION.tar.gz
        BASIS/NAME/audio/vorstellung.mp3   (nur wenn --vorstellung gegeben)
        BASIS/NAME/paket.json
    Die Vorstellung wird nicht erzeugt."""
    ordner = os.path.join(os.path.abspath(basis), kurzname)
    os.makedirs(os.path.join(ordner, "paket"), exist_ok=True)
    shutil.copy2(archiv, os.path.join(ordner, "paket", os.path.basename(archiv)))
    kurztext = kurz or "Werkzeug der %s Community" % MARKE
    meta = {"titel": "%s %s" % (MARKE, anzeige), "marke": MARKE, "autor": AUTOR,
            "version": version, "kurz": kurztext, "installer": "installieren.sh",
            "beschreibung": kurztext}
    with io.open(os.path.join(ordner, "paket.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
        f.write("\n")
    if vorstellung:
        if not os.path.isfile(vorstellung):
            raise ValueError("Vorstellung nicht gefunden: " + vorstellung)
        os.makedirs(os.path.join(ordner, "audio"), exist_ok=True)
        shutil.copy2(vorstellung, os.path.join(ordner, "audio", "vorstellung.mp3"))
    else:
        log("Ohne gesprochene Vorstellung (keine --vorstellung angegeben).")
    log("Webseiten-Ordner angelegt: %s" % ordner)
    LOG.info("Webseitenordner: %s", ordner)


def main(argv=None):
    _logging_einrichten()
    ap = argparse.ArgumentParser(
        description="Baut ein Linux-Tarball mit Fenster-Installer.")
    ap.add_argument("quellen", nargs="*", help="Projektordner ODER einzelne Dateien")
    ap.add_argument("--einstieg", help="Startdatei (relativ zum Projekt)")
    ap.add_argument("--name", help="Anzeigename")
    ap.add_argument("--ausgabe", default=os.getcwd(), help="Zielordner")
    ap.add_argument("--version", default="1.0")
    ap.add_argument("--logo", help="PNG fuer den Menueeintrag")
    ap.add_argument("--kurz", help="Kurzbeschreibung fuer paket.json")
    ap.add_argument("--pfade-neutralisieren", action="store_true",
                    help="persoenliche Pfade im Paket durch 'benutzer' ersetzen")
    ap.add_argument("--webseite", help="Ordner, in dem der Webseiten-Aufbau angelegt wird")
    ap.add_argument("--vorstellung", help="fertige MP3 fuer die Webseite")
    a = ap.parse_args(argv)
    if not a.quellen:
        ap.print_usage()
        print("Unter Linux gibt es noch kein Fenster; bitte Projektordner oder Dateien angeben.")
        return 2
    try:
        bauen(a.quellen, a.ausgabe, a.name, a.einstieg, a.version, a.logo,
              a.kurz, a.pfade_neutralisieren, a.webseite, a.vorstellung)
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
