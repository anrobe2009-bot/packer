"""Lokale Textquellen und atomarer Zustand innerhalb der Zweitfassung."""
import ast
import hashlib
import json
import logging
import math
import os
from pathlib import Path
import tempfile

from .texte import aus_markdown, bereinigen, erster_absatz, kuerzen, STANDARD_STIMME

LOG = logging.getLogger(__name__)
BASIS = Path(__file__).resolve().parent
PROJEKT = BASIS.parent
NAMEN = ("liesmich", "lies_mich", "lies mich", "readme", "read_me", "read me",
         "bedienung", "anleitung", "handbuch", "doku")
ENDUNGEN = ("", ".md", ".txt", ".rst", ".markdown", ".text")


def projektpfad(pfad):
    pfad = Path(pfad).resolve()
    if not pfad.is_relative_to(PROJEKT):
        raise ValueError("Pfad liegt außerhalb des Projekts.")
    return pfad


def ausgabepfad(pfad):
    pfad = projektpfad(pfad)
    if not pfad.is_relative_to(BASIS):
        raise ValueError("Schreiben ist nur innerhalb der Zweitfassung erlaubt.")
    return pfad


def lesen(pfad):
    try:
        pfad = projektpfad(pfad)
        relativ = pfad.relative_to(PROJEKT)
        if any(any(wort in teil.lower() for wort in
                   ("token", "passwort", "password", "secret", "schluessel", "schlüssel",
                    "zugang", "credential", "api_key", "apikey", "private_key"))
               or teil.lower() in (".env", ".aws", ".ssh")
               for teil in relativ.parts) or pfad.suffix.lower() in (".pem", ".key", ".p12", ".pfx"):
            LOG.warning("Geschützte Datei wird nicht gelesen.")
            return ""
        return pfad.read_text(encoding="utf-8", errors="replace")
    except (OSError, ValueError):
        LOG.exception("Textquelle nicht lesbar.")
        return ""


def meta_lesen(pfad):
    try:
        daten = json.loads(lesen(pfad))
        if not isinstance(daten, dict):
            raise ValueError("Metadaten müssen ein Objekt sein.")
        return {k: str(daten.get(k) or "").strip() for k in
                ("einfuehrung", "kurz", "beschreibung", "stimme")}
    except (ValueError, TypeError):
        LOG.warning("Metadaten nicht lesbar.")
        return {}


def beschreibungen(ordner):
    try:
        dateien = sorted(p for p in projektpfad(ordner).iterdir() if p.is_file())
    except (OSError, ValueError):
        LOG.exception("Beschreibungsordner nicht lesbar.")
        return []
    ergebnis = []
    for genau in (True, False):
        for name in NAMEN:
            for pfad in dateien:
                wurzel, ende = os.path.splitext(pfad.name.lower())
                passt = wurzel == name if genau else wurzel.endswith(("_" + name, "-" + name))
                if passt and ende in ENDUNGEN and pfad not in ergebnis:
                    ergebnis.append(pfad)
    return ergebnis


def docstring(pfad):
    try:
        return " ".join((ast.get_docstring(ast.parse(lesen(pfad))) or "").split())
    except (SyntaxError, ValueError):
        LOG.warning("Docstring nicht lesbar.")
        return ""


def sammle_text(ordner, name="", zweitordner=None):
    try:
        ordner = projektpfad(ordner)
        eigen = ordner / "einfuehrung.txt"
        text = lesen(eigen).strip() if eigen.is_file() else ""
        if text:
            return text
        paket = ordner / "paket.json"
        text = meta_lesen(paket).get("einfuehrung", "") if paket.is_file() else ""
        if text:
            return text
        for pfad in beschreibungen(ordner):
            text = aus_markdown(lesen(pfad))
            if len(text) > 80:
                return kuerzen(text)
        for pfad in sorted(ordner.iterdir()):
            if pfad.is_file() and pfad.suffix.lower() == ".py":
                text = docstring(pfad)
                if len(text) > 80:
                    return kuerzen(text)
        if zweitordner and projektpfad(zweitordner) != ordner:
            for pfad in beschreibungen(zweitordner):
                text = aus_markdown(lesen(pfad))
                if len(text) > 80:
                    return kuerzen(text)
            pfad = projektpfad(zweitordner) / "einfuehrung.txt"
            if pfad.is_file():
                return lesen(pfad).strip()
    except (OSError, ValueError):
        LOG.exception("Einführung nicht auffindbar.")
    return ""


def beschreibung_finden(projekt, einstieg=None, kurz=None):
    if kurz:
        return bereinigen(kurz)
    if projekt:
        ordner = projektpfad(projekt)
        paket = ordner / "paket.json"
        meta = meta_lesen(paket) if paket.is_file() else {}
        text = meta.get("beschreibung") or meta.get("kurz")
        if text:
            return bereinigen(text)
        for name in ("README.md", "readme.md", "README.txt", "README"):
            pfad = ordner / name
            if pfad.is_file():
                text = erster_absatz(lesen(pfad))
                if text:
                    return text
    if einstieg:
        text = docstring(einstieg)
        return erster_absatz(text, 300) or bereinigen(text)[:300]
    return ""


def stimme_lesen(ordner):
    pfad = projektpfad(ordner) / "paket.json"
    return (meta_lesen(pfad).get("stimme") if pfad.is_file() else "") or STANDARD_STIMME


def atomar_schreiben(pfad, text):
    pfad = ausgabepfad(pfad)
    zwischen = None
    try:
        pfad.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=pfad.parent,
                                         prefix=".schreiben-", delete=False) as datei:
            zwischen = Path(datei.name)
            datei.write(text)
            datei.flush()
            os.fsync(datei.fileno())
        zwischen.replace(pfad)
    except OSError:
        LOG.exception("Datei konnte nicht gespeichert werden.")
        raise
    finally:
        if zwischen is not None and zwischen.exists():
            zwischen.unlink()


class Speicher:
    def __init__(self, ordner=None):
        self.ordner = ausgabepfad(ordner or BASIS / "laufzeit")

    def kennzeichen(self, name, art):
        if art not in ("start", "einfuehrung"):
            raise ValueError("Unbekanntes Kennzeichen.")
        kennung = hashlib.sha256(name.encode("utf-8")).hexdigest()
        return self.ordner / f"{art}_{kennung}.txt"

    def gesehen(self, name, art):
        return projektpfad(self.kennzeichen(name, art)).is_file()

    def vermerken(self, name, art):
        atomar_schreiben(self.kennzeichen(name, art), "gesehen\n")

    def zoom_lesen(self):
        pfad = self.ordner / "packer_zoom.txt"
        if not pfad.is_file():
            return 1.8
        try:
            wert = float(lesen(pfad).strip())
            if math.isfinite(wert) and 0.7 <= wert <= 3.0:
                return wert
        except ValueError:
            pass
        LOG.warning("Ungültiger Zoomwert; verwende 1,8.")
        return 1.8

    def zoom_schreiben(self, wert):
        if not math.isfinite(wert) or not 0.7 <= wert <= 3.0:
            raise ValueError("Ungültiger Zoomwert.")
        atomar_schreiben(self.ordner / "packer_zoom.txt", f"{wert:.2f}")
