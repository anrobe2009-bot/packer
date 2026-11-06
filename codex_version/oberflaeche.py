"""Tastaturbedienbare Qt-Oberfläche; Geschäftslogik bleibt im Ablauf."""
import logging

from PySide6.QtCore import QEvent, Qt, QTimer, Signal
from PySide6.QtGui import QFont, QTextOption
from PySide6.QtWidgets import (QApplication, QCheckBox, QLabel, QLayout,
                               QPlainTextEdit, QPushButton, QScrollArea,
                               QVBoxLayout, QWidget)

from .dateien import BASIS
from .logik import Zoom
from .sprache import Stimme
from .texte import MARKE, splash_text, wartezeit

LOG = logging.getLogger(__name__)


def benennen(element, name, beschreibung):
    element.setAccessibleName(name)
    element.setAccessibleDescription(beschreibung)
    return element


class Einfuehrung(QWidget):
    fertig = Signal()

    def __init__(self, ablauf, marke=None, stimme=None, aufnahmeordner=None):
        super().__init__()
        self.ablauf = ablauf
        self.marke = marke if marke is not None else {
            "autor": MARKE, "lizenz": "MIT", "web": "https://ki-stammtisch-cologne.de"}
        self.stimme = stimme if stimme is not None else Stimme(self)
        self.aufnahmeordner = aufnahmeordner
        self.zoom = Zoom(ablauf.speicher.zoom_lesen())
        self._basisfont = QFont(QApplication.font())
        self._basisgroesse = self._basisfont.pointSizeF()
        if self._basisgroesse <= 0:
            self._basisgroesse = 12.0
        self._beendet = False
        self._gezeigt = False
        self._dauer = 0
        self._aufbau()
        self.setStyleSheet((BASIS / "oberflaeche.qss").read_text(encoding="utf-8"))
        self.stimme.fehler.connect(self._sprachfehler)
        self.stimme.dauer.connect(self._dauer_bekannt)
        self.startuhr = QTimer(self)
        self.startuhr.setSingleShot(True)
        self.startuhr.timeout.connect(self._automatisch_weiter)
        self.leseuhr = QTimer(self)
        self.leseuhr.setSingleShot(True)
        self.leseuhr.timeout.connect(self.noch_einmal)
        for element in (self, self.text, self.nochmal, self.stopp, self.weiterknopf, self.haken):
            element.installEventFilter(self)
        self._zoom_anwenden()
        self._seite()
        bildschirm = QApplication.primaryScreen()
        if bildschirm is not None:
            platz = bildschirm.availableGeometry()
            self.resize(round(platz.width() * 0.8), round(platz.height() * 0.85))

    def _aufbau(self):
        self.setWindowTitle("Einführung – " + self.ablauf.name)
        benennen(self, "Einführung " + self.ablauf.name, "Startbildschirm und Einführung des Packers.")
        aussen = QVBoxLayout(self)
        self.scroll = benennen(QScrollArea(), "Fensterinhalt", "Bei wenig Platz vertikal scrollbar.")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        benennen(self.scroll.verticalScrollBar(), "Fenster vertikal scrollen",
                 "Alt und Pfeil auf oder ab scrollt den gesamten Inhalt.")
        benennen(self.scroll.horizontalScrollBar(), "Fenster horizontal scrollen",
                 "Alt und Pfeil links oder rechts zeigt bei hoher Vergrößerung die übrigen Inhalte.")
        aussen.addWidget(self.scroll)
        inhalt = QWidget()
        self.scroll.setWidget(inhalt)
        raster = QVBoxLayout(inhalt)
        raster.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        self.titel = benennen(QLabel(), "Überschrift", "Aktueller Bildschirm.")
        self.titel.setObjectName("titel")
        self.titel.setWordWrap(True)
        self.titel.setTextFormat(Qt.TextFormat.PlainText)
        raster.addWidget(self.titel)
        self.text = benennen(QPlainTextEdit(), "Einführungstext", "Nur lesbar. Pfeiltasten und Bildtasten scrollen; Tab wechselt zum Knopf.")
        self.text.setReadOnly(True)
        self.text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByKeyboard |
                                          Qt.TextInteractionFlag.TextSelectableByMouse)
        self.text.setTabChangesFocus(True)
        self.text.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        benennen(self.text.verticalScrollBar(), "Text vertikal scrollen",
                 "Pfeil- und Bildtasten im Text bewegen den sichtbaren Ausschnitt.")
        benennen(self.text.horizontalScrollBar(), "Text horizontal scrollen",
                 "Der Text wird automatisch an die verfügbare Breite umgebrochen.")
        raster.addWidget(self.text, 1)
        self.nochmal = benennen(QPushButton("Noch einmal"), "Noch einmal", "Liest den vollständigen Text erneut vor.")
        self.stopp = benennen(QPushButton("Stopp"), "Stopp", "Stoppt die Stimme. Auch mit Leertaste erreichbar.")
        self.weiterknopf = benennen(QPushButton("Weiter"), "Weiter", "Eingabe auf diesem Knopf oder Escape führt zum nächsten Schritt.")
        self.haken = benennen(QCheckBox("Nicht mehr zeigen"), "Nicht mehr zeigen", "Angehakt: Einführung künftig überspringen. Leertaste ändert den Haken.")
        self.haken.setChecked(True)
        for element in (self.nochmal, self.stopp, self.weiterknopf, self.haken):
            element.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            raster.addWidget(element)
        self.nochmal.clicked.connect(self.noch_einmal)
        self.stopp.clicked.connect(self.stoppen)
        self.weiterknopf.clicked.connect(self.weiter)
        self.haken.toggled.connect(self._haken)
        self.status = benennen(QLabel(), "Status", "Letzte Aktion oder Fehlermeldung.")
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        raster.addWidget(self.status)
        for vorher, nachher in zip((self.nochmal, self.stopp, self.weiterknopf, self.haken, self.text),
                                   (self.stopp, self.weiterknopf, self.haken, self.text, self.nochmal)):
            QWidget.setTabOrder(vorher, nachher)

    def _seite(self):
        start = self.ablauf.bildschirm == "start"
        self.titel.setText(MARKE + "\n" + self.ablauf.name if start else "Einführung – " + self.ablauf.name)
        self.text.setPlainText(splash_text(self.ablauf.name, self.marke) if start else self.ablauf.text)
        for element in (self.nochmal, self.stopp, self.haken):
            element.setVisible(not start)
        self.status.setText("Escape: Weiter. Eingabe: Knopf auslösen. Strg+Plus/Minus: Zoom. Strg+0: Schrift 1,8. F1: Hilfe.")
        if self._gezeigt:
            self._starten()

    def showEvent(self, ereignis):
        super().showEvent(ereignis)
        if not self._gezeigt:
            self._gezeigt = True
            self._starten()

    def resizeEvent(self, ereignis):
        super().resizeEvent(ereignis)
        QTimer.singleShot(0, self, self._fokus_sichtbar)

    def _fokus_sichtbar(self):
        fokus = self.focusWidget()
        if fokus is not None and fokus is not self and not self._beendet:
            self.scroll.ensureWidgetVisible(fokus)

    def _starten(self):
        if self.ablauf.bildschirm == "fertig":
            self._abschliessen()
            return
        start = self.ablauf.bildschirm == "start"
        (self.weiterknopf if start else self.nochmal).setFocus()
        self.scroll.ensureWidgetVisible(self.weiterknopf if start else self.nochmal)
        self.leseuhr.start(400)
        if start:
            self.startuhr.start(wartezeit())

    def _ansage(self, text):
        self.status.setText(text)
        self.stimme.stoppen()
        self.stimme.ansagen(text)

    def _automatisch_weiter(self):
        # Auch eine lokale Systemstimme muss ihren Satz beenden können.
        if self.stimme.beschaeftigt():
            self.startuhr.start(250)
        else:
            self.weiter()

    def _sprachfehler(self, text):
        LOG.warning("Sprachausgabe: %s", text)
        self.status.setText(text)

    def _dauer_bekannt(self, dauer):
        if self.ablauf.bildschirm == "start" and not self._beendet:
            # Ab jetzt noch die vollständige Dauer: niemals eine Aufnahme abschneiden.
            self._dauer = max(0, dauer)
            self.startuhr.start(wartezeit(self._dauer))

    def _haken(self, wert):
        self.ablauf.nicht_mehr = wert
        self._ansage("Nicht mehr zeigen: " + ("angehakt." if wert else "nicht angehakt."))

    def noch_einmal(self):
        if self._beendet:
            return
        self.leseuhr.stop()
        start = self.ablauf.bildschirm == "start"
        aufnahme = None
        if self.aufnahmeordner:
            aufnahme = self.aufnahmeordner / ("splash.mp3" if start else "einfuehrung.mp3")
        self.status.setText("Text wird vorgelesen.")
        self.stimme.lesen(self.text.toPlainText(), aufnahme)

    def stoppen(self):
        self.leseuhr.stop()
        self.stimme.stoppen()
        self._ansage("Stimme gestoppt.")

    def _zoom_anwenden(self):
        schrift = QFont(self._basisfont)
        schrift.setPointSizeF(self._basisgroesse * self.zoom.faktor)
        self.setFont(schrift)
        # QSS kann die automatische Schriftvererbung unterbrechen.
        for element in self.findChildren(QWidget):
            element.setFont(schrift)
        QTimer.singleShot(0, self, self._fokus_sichtbar)

    def zoom_aendern(self, richtung):
        self.zoom.aendern(richtung)
        self._zoom_anwenden()
        meldung = f"Schriftgröße {round(self.zoom.faktor * 100)} Prozent."
        try:
            self.ablauf.speicher.zoom_schreiben(self.zoom.faktor)
        except (OSError, ValueError):
            LOG.exception("Zoom konnte nicht gespeichert werden.")
            meldung += " Einstellung konnte nicht gespeichert werden."
        self._ansage(meldung)
        fokus = self.focusWidget()
        if fokus is not None:
            self.scroll.ensureWidgetVisible(fokus)

    def weiter(self):
        if self._beendet:
            return
        self.startuhr.stop()
        self.leseuhr.stop()
        self.stimme.stoppen()
        fehler = self.ablauf.weiter()
        if self.ablauf.bildschirm == "fertig":
            self._abschliessen(fehler)
        else:
            self._seite()
            self._ansage(fehler or "Weiter zur Einführung.")

    def _abschliessen(self, fehler=""):
        self._beendet = True
        self.startuhr.stop()
        self.leseuhr.stop()
        self.stimme.stoppen()
        self._ansage(fehler or "Einführung beendet.")
        self.fertig.emit()
        self.close()

    def closeEvent(self, ereignis):
        if not self._beendet:
            self.weiter()
            if not self._beendet:
                ereignis.ignore()
                return
        ereignis.accept()

    def eventFilter(self, objekt, ereignis):
        if not isinstance(objekt, QWidget) or (objekt is not self and not self.isAncestorOf(objekt)):
            return False
        if ereignis.type() == QEvent.Type.FocusIn and objekt is not self and objekt.accessibleName():
            self.scroll.ensureWidgetVisible(objekt)
            self._ansage(objekt.accessibleName() + ". " + objekt.accessibleDescription())
        if ereignis.type() != QEvent.Type.KeyPress:
            return False
        taste = ereignis.key()
        if ereignis.modifiers() & Qt.KeyboardModifier.AltModifier and taste in (
                Qt.Key.Key_Left, Qt.Key.Key_Right, Qt.Key.Key_Up, Qt.Key.Key_Down):
            waagerecht = taste in (Qt.Key.Key_Left, Qt.Key.Key_Right)
            balken = self.scroll.horizontalScrollBar() if waagerecht else self.scroll.verticalScrollBar()
            richtung = -1 if taste in (Qt.Key.Key_Left, Qt.Key.Key_Up) else 1
            balken.setValue(balken.value() + richtung * balken.pageStep())
            self._ansage("Fensterinhalt gescrollt.")
            return True
        steuerung = bool(ereignis.modifiers() & Qt.KeyboardModifier.ControlModifier)
        if steuerung and taste in (Qt.Key.Key_Plus, Qt.Key.Key_Equal, Qt.Key.Key_Minus, Qt.Key.Key_0):
            richtung = 0 if taste == Qt.Key.Key_0 else -1 if taste == Qt.Key.Key_Minus else 1
            self.zoom_aendern(richtung)
            return True
        if taste in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and isinstance(objekt, QPushButton):
            objekt.click()
            return True
        if taste in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Escape):
            self.weiter()
            return True
        if taste == Qt.Key.Key_Space and objekt in (self.nochmal, self.stopp):
            objekt.click()
            return True
        if taste == Qt.Key.Key_Space and objekt is not self.haken:
            if self.ablauf.bildschirm == "start":
                self.weiter()
            else:
                self.stoppen()
            return True
        if taste == Qt.Key.Key_F1:
            self._ansage("Tab und Umschalt Tab wechseln das Feld. Eingabe löst den gewählten Knopf aus, sonst Weiter. Escape: Weiter. Leertaste: Stimme stoppen, auf Noch einmal: erneut lesen, auf Nicht mehr zeigen: Haken ändern. Strg Plus und Minus: Schriftgröße. Strg Null: Schrift 1,8. Alt und Pfeiltasten scrollen den gesamten Fensterinhalt.")
            return True
        return False
