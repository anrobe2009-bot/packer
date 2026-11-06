"""Lokale Qt-Sprachausgabe, unter Tests vollständig stumm schaltbar."""
import logging
import os
from pathlib import Path

from PySide6.QtCore import QObject, Signal, QUrl, QTimer

from .dateien import projektpfad

LOG = logging.getLogger(__name__)


class Stimme(QObject):
    fehler = Signal(str)
    dauer = Signal(int)
    abgeschlossen = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._synthese = None
        self._spieler = None
        self._ausgabe = None
        self._wartend = []
        self._stumm = os.environ.get("CWB_STILL") == "1"

    def _bereit(self):
        if self._stumm:
            return False
        if self._synthese is not None:
            return True
        try:
            from PySide6.QtTextToSpeech import QTextToSpeech
            if not QTextToSpeech.availableEngines():
                raise RuntimeError("Keine lokale Systemstimme verfügbar.")
            self._synthese = QTextToSpeech(self)
            self._synthese.stateChanged.connect(self._status)
            self._synthese.errorOccurred.connect(self._sprachfehler)
            from PySide6.QtCore import QLocale
            self._synthese.setLocale(QLocale("de_DE"))
            return True
        except Exception:
            LOG.exception("Systemstimme nicht verfügbar.")
            self.fehler.emit("Keine lokale Systemstimme verfügbar. Der vollständige Text bleibt lesbar.")
            QTimer.singleShot(0, self, self.abgeschlossen.emit)
            return False

    def _sprachfehler(self, *_):
        LOG.error("Lokale Sprachausgabe meldet einen Fehler.")
        self._wartend.clear()
        self.fehler.emit("Die lokale Sprachausgabe ist ausgefallen. Der Text bleibt lesbar.")
        self.abgeschlossen.emit()

    def _status(self, status):
        if status == self._synthese.State.Ready:
            if self._wartend:
                self._synthese.say(self._wartend.pop(0))
            else:
                self.abgeschlossen.emit()

    def ansagen(self, text):
        if self._stumm:
            QTimer.singleShot(0, self, self.abgeschlossen.emit)
            return
        if not text.strip() or not self._bereit():
            return
        if self._synthese.state() == self._synthese.State.Ready:
            self._synthese.say(text)
        else:
            self._wartend.append(text)

    def lesen(self, text, aufnahme=None):
        self.stoppen()
        if self._stumm:
            return
        if aufnahme and projektpfad(aufnahme).is_file():
            try:
                from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
                if self._spieler is None:
                    self._spieler = QMediaPlayer(self)
                    self._ausgabe = QAudioOutput(self)
                    self._spieler.setAudioOutput(self._ausgabe)
                    self._spieler.durationChanged.connect(self._aufnahmedauer)
                    self._spieler.errorOccurred.connect(self._aufnahmefehler)
                self._ersatztext = text
                self._spieler.setSource(QUrl.fromLocalFile(str(Path(aufnahme).resolve())))
                self._spieler.play()
                return
            except Exception:
                LOG.exception("Aufnahme konnte nicht abgespielt werden.")
        self.ansagen(text)

    def _aufnahmedauer(self, dauer):
        # Qt kann nach stop() noch eine alte Dauer zustellen.
        if self._spieler is not None and self._spieler.isPlaying():
            self.dauer.emit(dauer)

    def _aufnahmefehler(self, *_):
        LOG.error("Aufnahme defekt; verwende lokale Systemstimme.")
        self._spieler.stop()
        self.ansagen(self._ersatztext)

    def stoppen(self):
        self._wartend.clear()
        if self._spieler is not None:
            self._spieler.stop()
        if self._synthese is not None:
            self._synthese.stop()

    def beschaeftigt(self):
        return bool(self._wartend or
                    (self._spieler is not None and self._spieler.isPlaying()) or
                    (self._synthese is not None and
                     self._synthese.state() not in (self._synthese.State.Ready,
                                                  self._synthese.State.Error)))
