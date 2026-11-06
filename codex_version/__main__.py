"""Start: python3 -m codex_version (vom Projektordner)."""
import logging
from logging.handlers import RotatingFileHandler
import sys

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer

from .dateien import BASIS, Speicher, lesen
from .logik import Ablauf
from .oberflaeche import Einfuehrung
from .texte import einfuehrungstexte

LOG = logging.getLogger(__name__)


def main():
    ordner = BASIS / "laufzeit"
    ordner.mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, handlers=[RotatingFileHandler(
        ordner / "fehler.log", maxBytes=500000, backupCount=3, encoding="utf-8")])
    def ausnahme(art, wert, spur):
        LOG.error("Unbehandelter Fehler", exc_info=(art, wert, spur))
    sys.excepthook = ausnahme
    anwendung = QApplication(sys.argv)
    anwendung.setQuitOnLastWindowClosed(False)
    anwendung.setApplicationName("Packer Einführung")
    text = lesen(BASIS.parent / "einfuehrung.txt")
    if text.strip():
        text = einfuehrungstexte("packer", text)[0]
    ablauf = Ablauf("packer", text, Speicher())
    if ablauf.bildschirm == "fertig":
        return 0
    fenster = Einfuehrung(ablauf, aufnahmeordner=BASIS.parent)
    # Auch eine defekte Sprach-Engine darf das Programm nicht festhalten.
    abschlussuhr = QTimer(fenster)
    abschlussuhr.setSingleShot(True)
    abschlussuhr.timeout.connect(anwendung.quit)
    def fertig():
        fenster.stimme.abgeschlossen.connect(anwendung.quit)
        abschlussuhr.start(15000)
    fenster.fertig.connect(fertig)
    fenster.show()
    return anwendung.exec()


if __name__ == "__main__":
    raise SystemExit(main())
