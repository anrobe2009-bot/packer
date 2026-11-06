# Packer, "blank packen": Inhaltspruefung fuer jedes Paket.
#
# Der Namensfilter in packer.py faengt Dateien wie .env oder token.json ab.
# Dieses Modul schaut zusaetzlich in den INHALT aller Textdateien und sucht
# Zugangsdaten und persoenliche Pfade. Es gibt nie einen Schluesselwert
# aus - nur Datei, Zeile und Art des Fundes.

import hashlib
import json
import logging
import os
import re

LOG = logging.getLogger("packer_linux.blank")

# Bekannte Fehlalarme. Jede Ausnahme gilt nur fuer EINE Zeile einer Datei in
# einem Projekt und nur, solange der Hash der Zeile stimmt. Eintrag:
# {"projekt", "datei", "zeile", "zeilenhash", "art", "grund"}
AUSNAHMEN_DATEI = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "packer_blank_ausnahmen.json")


def ausnahmen_laden():
    try:
        with open(AUSNAHMEN_DATEI, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as e:
        LOG.error("Ausnahmeliste unlesbar: %s", e)
        return []


def ausnahmen_anwenden(treffer, projekt):
    """Trennt bekannte Fehlalarme ab. Gibt (uebrig, angewandt) zurueck;
    angewandt ist eine Liste (Treffer, Begruendung)."""
    liste = [a for a in ausnahmen_laden()
             if str(a.get("projekt", "")).lower() == str(projekt or "").lower()]
    uebrig, angewandt = [], []
    for t in treffer:
        grund = None
        for a in liste:
            if (a.get("datei") == t.rel and a.get("zeile") == t.zeile
                    and a.get("zeilenhash") == t.zeilenhash
                    and a.get("art") == t.art):
                grund = a.get("grund", "")
                break
        if grund is None:
            uebrig.append(t)
        else:
            angewandt.append((t, grund))
    return uebrig, angewandt

# Ordner, die nie in ein Paket gehoeren (kleingeschrieben verglichen).
# Ergaenzt SKIP_DIRS und BETRIEB_DIRS aus packer.py.
ZUSATZ_DIRS = {
    ".cwb_sicherung", ".cwb", "berichte", "wissen", ".claude", ".cache",
    ".config", ".local", ".ssh", ".gnupg", ".tox", ".ruff_cache",
    ".ipynb_checkpoints", "htmlcov", ".eggs", "__pypackages__", ".history",
    "pakete_zusatz",   # Angaben des Packers je Programm (Texte, Zusatzpakete)
}
# Dateien, die nur der Entwicklung dienen (Vergleich klein).
ZUSATZ_NAMEN = {"claude.md", "nohup.out", ".ds_store", ".python-version"}
ARCHIV_ENDEN = (".tgz", ".tar", ".tar.gz", ".gz", ".bz2", ".xz", ".7z", ".rar", ".zip")
ZUSATZ_ENDEN = ("_heute.txt", "_sessions.txt", "_aufbau.txt", "~", ".swp",
                ".sav", ".egg-info")

MAX_BYTES = 3_000_000

# Namen von Benutzerordnern, die kein Mensch sind.
_ALLGEMEIN = {"user", "username", "benutzer", "name", "you", "yourname",
              "dein", "deinname", "example", "beispiel", "runner", "vagrant",
              "node", "app", "appuser", "www-data", "test", "tester", "me",
              "public", "default", "all", "shared", "xxx", "foo", "bar",
              "meinname", "ihrname", "nutzer", "user1", "alice", "bob"}

PFAD_RE = re.compile(
    r"/home/([A-Za-z_][\w.-]*)"
    r"|/Users/([A-Za-z_][\w.-]*)"
    r"|[A-Za-z]:[\\/]{1,2}Users[\\/]{1,2}([^\\/\s\"'<>:*?|{}$%]+)")

SCHLUESSEL_RES = (
    (re.compile(r"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----"), "privater Schluessel", False),
    (re.compile(r"\bsk-(?:proj-|ant-|live-)?[A-Za-z0-9_-]{16,}"), "API-Schluessel (sk-)", True),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"), "GitHub-Token", False),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"), "GitHub-Token", False),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{30,}"), "Google-Schluessel", False),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS-Schluessel", False),
    (re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"), "Slack-Token", False),
    (re.compile(r"\bglpat-[A-Za-z0-9_-]{16,}"), "GitLab-Token", False),
    (re.compile(r"\bya29\.[A-Za-z0-9_-]{20,}"), "Google-Zugriffstoken", False),
    (re.compile(r"\bgsk_[A-Za-z0-9]{20,}"), "API-Schluessel (gsk_)", False),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}"), "JWT-Token", False),
)

_NAMEN = (r"password|passwort|passwd|pwd|secret|api[_-]?key|apikey|"
          r"access[_-]?token|refresh[_-]?token|auth[_-]?token|private[_-]?key|"
          r"kennwort|zugangsdaten|schluessel|token")
# Zuweisung mit Wert in Anfuehrungszeichen (Quelltext und Daten)
ZUWEISUNG_GEQUOTET = re.compile(
    r"""["']?\b[A-Za-z_]*(?:%s)[A-Za-z_]*["']?\s*[:=]\s*(["'])([^"'\n]{6,})\1""" % _NAMEN,
    re.I)
# Zuweisung ohne Anfuehrungszeichen (nur Datendateien: .env, .ini, .txt)
ZUWEISUNG_NACKT = re.compile(
    r"""(?:^|[\s,;{(])["']?[A-Za-z_]*(?:%s)[A-Za-z_]*["']?\s*[:=]\s*([^\s"',}\]#]{6,})""" % _NAMEN,
    re.I | re.M)

PLATZHALTER = ("dein", "ihr", "your", "hier", "here", "xxx", "yyy", "zzz",
               "abc123", "changeme", "change_me", "beispiel", "example",
               "sample", "todo", "none", "null", "leer", "empty",
               "platzhalter", "placeholder", "insert", "einfuegen", "unset",
               "notset", "fixme", "eingeben", "enter", "password", "passwort",
               "secret", "token", "apikey", "api_key", "...", "***", "•••")

DATEN_EXT = {".json", ".txt", ".ini", ".cfg", ".conf", ".yaml", ".yml", ".xml",
             ".csv", ".env", ".properties", ".toml", ".md", ".rst"}


class Treffer:
    """Ein Fund. Der Wert wird nie gespeichert, nur ein Hash der Zeile
    (fuer die Ausnahmeliste: aendert sich die Zeile, gilt die Ausnahme nicht mehr)."""
    def __init__(self, rel, zeile, text, kategorie, art):
        self.rel, self.zeile, self.kategorie, self.art = rel, zeile, kategorie, art
        self.zeilenhash = hashlib.sha256(text.strip().encode("utf-8", "replace")).hexdigest()

    def __str__(self):
        return "%s, Zeile %d: %s" % (self.rel, self.zeile, self.art)


def zusatz_grund(rel):
    """Warum eine Datei wegen ihres Ortes oder Namens draussen bleibt - oder ''."""
    teile = rel.replace("\\", "/").split("/")
    for t in teile[:-1]:
        if t.lower() in ZUSATZ_DIRS or t.lower().endswith(".egg-info"):
            return "Ordner " + t + " gehoert nicht ins Paket"
    n = teile[-1].lower()
    if n in ZUSATZ_NAMEN or n.endswith(ZUSATZ_ENDEN):
        return "Entwicklungsdatei"
    # Archive lassen sich nicht auf Zugangsdaten pruefen. Am 04.11.2026 haette
    # CWB bruecke/daten_vor_umzug.tgz (mit der Datenbank der Bruecke) mitgenommen.
    if n.endswith(ARCHIV_ENDEN):
        return "Archiv, Inhalt nicht pruefbar"
    # Rotierte Protokolle (x.log.3) und Sicherungen (x.py.bak_vor_216,
    # x.json.vor_umbau, x.orig) hat der Namensfilter in packer.py nicht erkannt.
    if re.search(r"\.(log|bak|orig)(\.|_|$)|\.vor_|\.alt($|[-_.])|\.sicherung", n):
        return "Protokoll oder Sicherung"
    return ""


def _ist_text(daten):
    return b"\x00" not in daten[:8000]


def _wert_verdaechtig(wert, streng):
    """Sieht ein Wert nach einem echten Geheimnis aus? streng=True: Quelltext."""
    w = wert.strip()
    k = w.lower()
    if not w or w[0] in "$%<{(&" or "(" in w or ")" in w:
        return False
    if "/" in w and not re.search(r"[A-Za-z0-9]{16,}", w.replace("/", "")):
        return False
    if "\\" in w:  # Windows-Pfad oder Registrypfad, kein Schluessel
        return False
    if re.fullmatch(r"[A-Z0-9_]+", w):  # Name einer Umgebungsvariablen
        return False
    if any(p in k for p in PLATZHALTER):
        return False
    if " " in w:
        return False
    if streng:
        # Im Quelltext sind Namen wie "password_input" harmlos. Ein Wert
        # zaehlt nur mit Ziffer, Sonderzeichen oder gemischter Schreibweise.
        hat_ziffer = any(c.isdigit() for c in w)
        hat_sonder = any(c in "!@#$%^&*+=?" for c in w)
        gemischt = any(c.isupper() for c in w) and any(c.islower() for c in w)
        if not (hat_ziffer or hat_sonder or (gemischt and len(w) >= 12)):
            return False
    return True


def pruefe_text(rel, text):
    """Alle Funde in einem Text. Gibt Liste von Treffer zurueck (ohne Werte)."""
    treffer = []
    ext = os.path.splitext(rel)[1].lower()
    ist_daten = ext in DATEN_EXT or os.path.basename(rel).lower().startswith(".env")
    for nr, zeile in enumerate(text.splitlines(), 1):
        gefunden = False
        for rx, art, braucht_ziffer in SCHLUESSEL_RES:
            m = rx.search(zeile)
            if not m:
                continue
            s = m.group(0)
            if braucht_ziffer and not any(c.isdigit() for c in s):
                continue
            if any(p in s.lower() for p in ("xxx", "your", "example", "dein")):
                continue
            treffer.append(Treffer(rel, nr, zeile, "schluessel", art))
            gefunden = True
            break
        if gefunden:
            continue
        m = ZUWEISUNG_GEQUOTET.search(zeile)
        if m and _wert_verdaechtig(m.group(2), streng=not ist_daten):
            treffer.append(Treffer(rel, nr, zeile, "schluessel", "Passwort oder Schluessel als Wert"))
            continue
        if ist_daten:
            m = ZUWEISUNG_NACKT.search(zeile)
            if m and _wert_verdaechtig(m.group(1), streng=False):
                treffer.append(Treffer(rel, nr, zeile, "schluessel", "Passwort oder Schluessel als Wert"))
                continue
        for m in PFAD_RE.finditer(zeile):
            name = next(g for g in m.groups() if g)
            if name.lower() in _ALLGEMEIN or name[0] in "<$%{~":
                continue
            treffer.append(Treffer(rel, nr, zeile, "pfad",
                                   "persoenlicher Pfad (%s)" % m.group(0)))
            break
    return treffer


def pruefe_bytes(rel, daten):
    """Wie pruefe_text, aber fuer rohe Bytes. Binaerdaten: None."""
    if not _ist_text(daten):
        return None
    return pruefe_text(rel, daten.decode("utf-8", errors="replace"))


def pruefe_dateien(paare):
    """paare: Liste (voller_pfad, relativer_pfad).

    Rueckgabe: (treffer, unpruefbar) - unpruefbar sind Binaer- und
    Uebergrossdateien mit Grund. Nichts wird still uebergangen.
    """
    treffer, unpruefbar = [], []
    for voll, rel in paare:
        try:
            groesse = os.path.getsize(voll)
            if groesse > MAX_BYTES:
                unpruefbar.append((rel, "groesser als %d MB" % (MAX_BYTES // 1_000_000)))
                continue
            with open(voll, "rb") as f:
                daten = f.read()
        except OSError as e:
            LOG.error("Lesen fehlgeschlagen: %s: %s", rel, e)
            unpruefbar.append((rel, "nicht lesbar"))
            continue
        t = pruefe_bytes(rel, daten)
        if t is None:
            unpruefbar.append((rel, "Binaerdatei"))
        else:
            treffer.extend(t)
    LOG.info("Inhaltspruefung: %d Funde, %d nicht pruefbar", len(treffer), len(unpruefbar))
    return treffer, unpruefbar


def pfade_neutralisieren(text):
    """Ersetzt den Benutzernamen in persoenlichen Pfaden durch 'benutzer'.

    Schluessel werden nie ersetzt. Gibt (neuer_text, anzahl) zurueck.
    """
    anzahl = [0]

    def ersatz(m):
        name = next(g for g in m.groups() if g)
        if name.lower() in _ALLGEMEIN or name[0] in "<$%{~":
            return m.group(0)
        anzahl[0] += 1
        return m.group(0).replace(name, "benutzer")
    return PFAD_RE.sub(ersatz, text), anzahl[0]


def bericht(treffer, limit=40):
    """Lesbare Fundliste ohne Werte, hoechstens limit Zeilen."""
    zeilen = [str(t) for t in treffer[:limit]]
    if len(treffer) > limit:
        zeilen.append("... und %d weitere" % (len(treffer) - limit))
    return "\n".join("  - " + z for z in zeilen)
