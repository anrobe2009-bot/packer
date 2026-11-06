"""Zustandsautomat ohne Abhängigkeit von Qt."""
from dataclasses import dataclass
import logging

LOG = logging.getLogger(__name__)


@dataclass
class Zoom:
    faktor: float = 1.8

    def aendern(self, richtung):
        self.faktor = 1.8 if richtung == 0 else round(
            max(0.7, min(3.0, self.faktor + 0.1 * richtung)), 2)
        return self.faktor


class Ablauf:
    def __init__(self, name, text, speicher):
        self.name = name
        self.text = text
        self.speicher = speicher
        self.nicht_mehr = True
        self.bildschirm = "start" if not speicher.gesehen(name, "start") else self._nach_start()

    def _nach_start(self):
        return "einfuehrung" if self.text and not self.speicher.gesehen(
            self.name, "einfuehrung") else "fertig"

    def weiter(self):
        vorher = self.bildschirm
        fehler = ""
        try:
            if vorher == "start" or (vorher == "einfuehrung" and self.nicht_mehr):
                self.speicher.vermerken(self.name, vorher)
        except (OSError, ValueError):
            LOG.exception("Gesehen-Kennzeichen konnte nicht gespeichert werden.")
            fehler = "Einstellung konnte nicht gespeichert werden. Der Hinweis erscheint beim nächsten Start erneut."
        if vorher == "start":
            self.bildschirm = self._nach_start()
        elif vorher == "einfuehrung":
            self.bildschirm = "fertig"
        return fehler
