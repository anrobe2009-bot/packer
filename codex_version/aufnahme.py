"""Offline-Bauschnittstellen: Anbieter nur ausdrücklich vom Aufrufer übergeben."""
import logging

from .dateien import atomar_schreiben, ausgabepfad, sammle_text, stimme_lesen
from .texte import einfuehrungstexte, splash_text, STANDARD_STIMME

LOG = logging.getLogger(__name__)


def sprich_text(pfad, text, stimme=None, anbieter=None):
    """Anbieter(pfad, text, stimme) muss synchron schreiben; niemals Netz automatisch."""
    if not text.strip() or anbieter is None:
        LOG.warning("Keine Aufnahme: kein Text oder kein freigegebener Anbieter.")
        return ""
    pfad = ausgabepfad(pfad)
    try:
        pfad.parent.mkdir(parents=True, exist_ok=True)
        anbieter(pfad, " ".join(text.replace("-", " ").split()), stimme or STANDARD_STIMME)
        if pfad.is_file() and pfad.stat().st_size >= 2000:
            return str(pfad)
        LOG.error("Aufnahme ist unbrauchbar.")
    except Exception:
        LOG.exception("Aufnahme konnte nicht erzeugt werden.")
    try:
        if pfad.is_file():
            pfad.unlink()
    except OSError:
        LOG.exception("Unbrauchbare Aufnahme konnte nicht entfernt werden.")
    return ""


def vorstellung_schreiben(pfad, text, freigegeben=False, stimme=None, anbieter=None):
    if not freigegeben:
        LOG.info("Vorstellung wartet auf ausdrückliche Textfreigabe.")
        return ""
    return sprich_text(pfad, text, stimme, anbieter)


def schreibe(ordner, name, quelle, zweitordner=None, anbieter=None):
    ordner = ausgabepfad(ordner)
    dateitext, sprachtext = einfuehrungstexte(name, sammle_text(quelle, name, zweitordner))
    atomar_schreiben(ordner / "einfuehrung.txt", dateitext)
    sprich_text(ordner / "einfuehrung.mp3", sprachtext, stimme_lesen(quelle), anbieter)
    return True


def schreibe_splash(ordner, name, quelle, marke=None, anbieter=None):
    return sprich_text(ausgabepfad(ordner) / "splash.mp3", splash_text(name, marke),
                       stimme_lesen(quelle), anbieter)
