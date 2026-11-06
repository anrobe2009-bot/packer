"""Offscreen-Prüfungen mit stummer, beobachtbarer Sprachausgabe."""
import logging
import os
import unittest
from unittest.mock import patch

from PySide6.QtCore import QObject, Qt, Signal, QRect
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QAbstractButton, QScrollBar

from codex_version.logik import Ablauf
from codex_version.oberflaeche import Einfuehrung
from codex_version.sprache import Stimme
from codex_version.test_logik import Dateifall

LOG = logging.getLogger(__name__)


class StummeStimme(QObject):
    fehler = Signal(str)
    dauer = Signal(int)
    abgeschlossen = Signal()

    def __init__(self):
        super().__init__()
        self.ansagenliste = []
        self.leseliste = []
        self.stopps = 0

    def ansagen(self, text):
        self.ansagenliste.append(text)

    def lesen(self, text, aufnahme=None):
        self.leseliste.append((text, aufnahme))

    def stoppen(self):
        self.stopps += 1

    def beschaeftigt(self):
        return False


class Oberflaechentests(Dateifall):
    @classmethod
    def setUpClass(cls):
        if os.environ.get('QT_QPA_PLATFORM') != 'offscreen' or os.environ.get('CWB_STILL') != '1':
            raise RuntimeError('Ausschließlich tools/tests_still.sh verwenden.')
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setQuitOnLastWindowClosed(False)

    def fenster(self, start=False, text='Die vollständige Einführung.\n' * 40):
        if not start:
            self.speicher.vermerken('Test', 'start')
        ablauf = Ablauf('Test', text, self.speicher)
        self.stimme = StummeStimme()
        fenster = Einfuehrung(ablauf, stimme=self.stimme)
        self.addCleanup(self.aufraeumen, fenster)
        fenster.show()
        self.app.processEvents()
        return fenster

    def aufraeumen(self, fenster):
        fenster._beendet = True
        fenster.startuhr.stop()
        fenster.leseuhr.stop()
        fenster.close()
        fenster.deleteLater()
        self.app.processEvents()

    def taste(self, fenster, taste, zusatz=Qt.KeyboardModifier.NoModifier):
        QTest.keyClick(fenster.focusWidget() or fenster, taste, zusatz)
        self.app.processEvents()

    def test_startfokus(self):
        f = self.fenster(start=True)
        self.assertIs(f.focusWidget(), f.weiterknopf)
        self.assertFalse(f.haken.isVisible())

    def test_einfuehrungsfokus(self):
        f = self.fenster()
        self.assertIs(f.focusWidget(), f.nochmal)
        self.assertTrue(f.haken.isChecked())

    def test_tabfolge(self):
        f = self.fenster()
        for ziel in (f.stopp, f.weiterknopf, f.haken, f.text, f.nochmal):
            self.taste(f, Qt.Key.Key_Tab)
            self.assertIs(f.focusWidget(), ziel)

    def test_tab_rueckwaerts(self):
        f = self.fenster()
        self.taste(f, Qt.Key.Key_Backtab, Qt.KeyboardModifier.ShiftModifier)
        self.assertIs(f.focusWidget(), f.text)

    def test_start_tabfolge(self):
        f = self.fenster(start=True)
        self.taste(f, Qt.Key.Key_Tab)
        self.assertIs(f.focusWidget(), f.text)
        self.taste(f, Qt.Key.Key_Tab)
        self.assertIs(f.focusWidget(), f.weiterknopf)

    def test_zugaengliche_elemente(self):
        f = self.fenster()
        for element in (f, f.text, f.nochmal, f.stopp, f.weiterknopf, f.haken, f.scroll, f.status):
            self.assertTrue(element.accessibleName())
            self.assertTrue(element.accessibleDescription())
        for element in f.findChildren(QAbstractButton) + f.findChildren(QScrollBar):
            self.assertTrue(element.accessibleName())
            self.assertTrue(element.accessibleDescription())

    def test_fokus_ansage(self):
        f = self.fenster()
        self.stimme.ansagenliste.clear()
        self.taste(f, Qt.Key.Key_Tab)
        self.assertTrue(any(text.startswith('Stopp.') for text in self.stimme.ansagenliste))

    def test_automatisches_vorlesen(self):
        f = self.fenster()
        QTest.qWait(450)
        self.assertEqual(len(self.stimme.leseliste), 1)
        self.assertEqual(self.stimme.leseliste[0][0], f.ablauf.text)

    def test_startuhr(self):
        f = self.fenster(start=True)
        self.assertTrue(f.startuhr.isActive())
        self.assertEqual(f.startuhr.interval(), 10000)
        f.startuhr.timeout.emit()
        self.assertEqual(f.ablauf.bildschirm, 'einfuehrung')
        self.assertFalse(f.startuhr.isActive())

    def test_aufnahmedauer(self):
        f = self.fenster(start=True)
        self.stimme.dauer.emit(14000)
        self.assertEqual(f.startuhr.interval(), 15000)

    def test_start_wartet_auf_systemstimme(self):
        f = self.fenster(start=True)
        with patch.object(self.stimme, 'beschaeftigt', return_value=True):
            f.startuhr.timeout.emit()
        self.assertEqual(f.ablauf.bildschirm, 'start')
        self.assertTrue(f.startuhr.isActive())
        f.startuhr.timeout.emit()
        self.assertEqual(f.ablauf.bildschirm, 'einfuehrung')

    def test_dauer_nach_weiter_ignoriert(self):
        f = self.fenster(start=True)
        f.weiter()
        self.stimme.dauer.emit(14000)
        self.assertFalse(f.startuhr.isActive())

    def test_enter_start_weiter(self):
        f = self.fenster(start=True)
        self.taste(f, Qt.Key.Key_Return)
        self.assertEqual(f.ablauf.bildschirm, 'einfuehrung')

    def test_ziffernblock_weiter(self):
        f = self.fenster(start=True)
        self.taste(f, Qt.Key.Key_Enter, Qt.KeyboardModifier.KeypadModifier)
        self.assertEqual(f.ablauf.bildschirm, 'einfuehrung')

    def test_leertaste_start_weiter(self):
        f = self.fenster(start=True)
        self.taste(f, Qt.Key.Key_Space)
        self.assertEqual(f.ablauf.bildschirm, 'einfuehrung')

    def test_enter_noch_einmal(self):
        f = self.fenster()
        self.taste(f, Qt.Key.Key_Return)
        self.assertEqual(len(self.stimme.leseliste), 1)
        self.assertEqual(f.ablauf.bildschirm, 'einfuehrung')

    def test_space_noch_einmal(self):
        f = self.fenster()
        self.taste(f, Qt.Key.Key_Space)
        self.assertEqual(len(self.stimme.leseliste), 1)

    def test_enter_stopp(self):
        f = self.fenster()
        f.stopp.setFocus()
        self.taste(f, Qt.Key.Key_Return)
        self.assertIn('Stimme gestoppt.', self.stimme.ansagenliste)
        self.assertFalse(f.leseuhr.isActive())

    def test_leertaste_text_stoppt(self):
        f = self.fenster()
        f.text.setFocus()
        self.taste(f, Qt.Key.Key_Space)
        self.assertIn('Stimme gestoppt.', self.stimme.ansagenliste)

    def test_haken_tastatur(self):
        f = self.fenster()
        f.haken.setFocus()
        self.taste(f, Qt.Key.Key_Space)
        self.assertFalse(f.ablauf.nicht_mehr)
        self.assertIn('Nicht mehr zeigen: nicht angehakt.', self.stimme.ansagenliste)

    def test_escape_beendet(self):
        f = self.fenster()
        self.taste(f, Qt.Key.Key_Escape)
        self.assertTrue(f._beendet)
        self.assertFalse(f.isVisible())
        self.assertTrue(self.speicher.gesehen('Test', 'einfuehrung'))

    def test_enter_weiter(self):
        f = self.fenster()
        f.weiterknopf.setFocus()
        self.taste(f, Qt.Key.Key_Return)
        self.assertTrue(f._beendet)

    def test_schliessen_start(self):
        f = self.fenster(start=True)
        f.close()
        self.app.processEvents()
        self.assertTrue(f.isVisible())
        self.assertEqual(f.ablauf.bildschirm, 'einfuehrung')

    def test_schliessen_einfuehrung(self):
        f = self.fenster()
        f.close()
        self.assertTrue(f._beendet)
        self.assertFalse(f.leseuhr.isActive())
        self.assertFalse(f.startuhr.isActive())

    def test_beendet_signal_einmal(self):
        f = self.fenster()
        ergebnisse = []
        f.fertig.connect(lambda: ergebnisse.append('fertig'))
        f.weiter()
        f.weiter()
        self.assertEqual(ergebnisse, ['fertig'])
        self.assertEqual(self.stimme.ansagenliste[-1], 'Einführung beendet.')

    def test_zoom_tasten(self):
        f = self.fenster()
        fokus = f.focusWidget()
        for taste, erwartet in ((Qt.Key.Key_Plus, 1.9), (Qt.Key.Key_Equal, 2.0), (Qt.Key.Key_Minus, 1.9), (Qt.Key.Key_0, 1.8)):
            self.taste(f, taste, Qt.KeyboardModifier.ControlModifier)
            self.assertEqual(f.zoom.faktor, erwartet)
            self.assertIs(f.focusWidget(), fokus)
            self.assertAlmostEqual(f.text.font().pointSizeF(), f._basisgroesse * erwartet, places=1)
        self.assertEqual(self.speicher.zoom_lesen(), 1.8)

    def test_zoom_nicht_kumulativ(self):
        f = self.fenster()
        vorher = f.font().pointSizeF()
        for _ in range(10):
            f.zoom_aendern(1)
            f.zoom_aendern(-1)
        self.assertAlmostEqual(f.font().pointSizeF(), vorher, places=1)

    def test_zoom_neues_fenster(self):
        self.speicher.zoom_schreiben(2.4)
        f = self.fenster()
        self.assertEqual(f.zoom.faktor, 2.4)

    def test_zoom_speicherfehler(self):
        f = self.fenster()
        with patch.object(self.speicher, 'zoom_schreiben', side_effect=OSError('Absichtlich')):
            f.zoom_aendern(1)
        self.assertIn('nicht gespeichert', f.status.text())
        self.assertIn('nicht gespeichert', self.stimme.ansagenliste[-1])

    def test_zustandsfehler_ansage(self):
        f = self.fenster()
        with patch.object(self.speicher, 'vermerken', side_effect=OSError('Absichtlich')):
            f.weiter()
        self.assertIn('nicht gespeichert', self.stimme.ansagenliste[-1])

    def test_hilfe(self):
        f = self.fenster()
        self.taste(f, Qt.Key.Key_F1)
        self.assertIn('Tab', f.status.text())
        self.assertIn('Haken', self.stimme.ansagenliste[-1])

    def test_text_nicht_aenderbar(self):
        f = self.fenster(text='<b>Klartext</b> & unverändert')
        f.text.setFocus()
        self.taste(f, Qt.Key.Key_X)
        self.assertEqual(f.text.toPlainText(), '<b>Klartext</b> & unverändert')

    def test_text_scrollbar(self):
        f = self.fenster()
        f.text.setFocus()
        self.taste(f, Qt.Key.Key_End, Qt.KeyboardModifier.ControlModifier)
        self.assertGreater(f.text.verticalScrollBar().value(), 0,
                           (f.text.height(), f.text.font().pointSizeF(), f.text.verticalScrollBar().maximum(), f.text.textCursor().position()))
        self.assertIn('vollständige', f.text.toPlainText())

    def test_kleines_fenster_grosser_zoom(self):
        f = self.fenster()
        f.zoom.faktor = 3.0
        f._zoom_anwenden()
        f.resize(round(f.width() / 2), round(f.height() / 2))
        self.app.processEvents()
        self.assertGreater(f.scroll.verticalScrollBar().maximum(), 0)
        for element in (f.nochmal, f.stopp, f.weiterknopf, f.haken):
            element.setFocus()
            self.app.processEvents()
            sichtbar = QRect(element.mapTo(f.scroll.viewport(), element.rect().topLeft()), element.size())
            self.assertTrue(f.scroll.viewport().rect().intersects(sichtbar), element.accessibleName())
        self.assertEqual(f.text.toPlainText(), f.ablauf.text)

    def test_gesamtes_fenster_per_tastatur_scrollbar(self):
        f = self.fenster()
        f.zoom.faktor = 3.0
        f._zoom_anwenden()
        f.resize(round(f.width() / 3), round(f.height() / 2))
        self.app.processEvents()
        senkrecht = f.scroll.verticalScrollBar()
        waagerecht = f.scroll.horizontalScrollBar()
        senkrecht.setValue(0)
        waagerecht.setValue(0)
        self.taste(f, Qt.Key.Key_Down, Qt.KeyboardModifier.AltModifier)
        self.assertGreater(senkrecht.value(), 0)
        unten = senkrecht.value()
        self.taste(f, Qt.Key.Key_Up, Qt.KeyboardModifier.AltModifier)
        self.assertLess(senkrecht.value(), unten)
        self.taste(f, Qt.Key.Key_Right, Qt.KeyboardModifier.AltModifier)
        self.assertGreater(waagerecht.value(), 0)
        rechts = waagerecht.value()
        self.taste(f, Qt.Key.Key_Left, Qt.KeyboardModifier.AltModifier)
        self.assertLess(waagerecht.value(), rechts)
        self.assertIn('gescrollt', self.stimme.ansagenliste[-1])

    def test_sprachfehler_sichtbar(self):
        f = self.fenster()
        self.stimme.fehler.emit('Keine Stimme verfügbar.')
        self.assertEqual(f.status.text(), 'Keine Stimme verfügbar.')

    def test_keine_einfuehrung_ende(self):
        f = self.fenster(start=True, text='')
        f.weiter()
        self.assertTrue(f._beendet)

    def test_fremde_tasten_ignoriert(self):
        f = self.fenster()
        self.taste(f, Qt.Key.Key_F8)
        self.assertEqual(f.ablauf.bildschirm, 'einfuehrung')

    def test_stimme_stumm_ohne_module(self):
        stimme = Stimme()
        with patch.object(stimme, '_bereit', side_effect=AssertionError('Keine Engine im Stilltest')):
            stimme.lesen('Test', self.ordner / 'test.mp3')
            stimme.ansagen('Test')
            stimme.stoppen()
        self.assertIsNone(stimme._spieler)
        self.assertIsNone(stimme._synthese)
