"""Sprachsteuerung mit Attrappen: weder Audio-Gerät noch echte Engine."""
import logging
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from codex_version.sprache import Stimme
from codex_version.test_logik import Dateifall

LOG = logging.getLogger(__name__)


class Sprachtests(Dateifall):
    def stimme(self):
        stimme = Stimme()
        stimme._stumm = False
        return stimme

    def engine(self):
        engine = Mock()
        engine.State.Ready = 'bereit'
        engine.State.Error = 'fehler'
        engine.state.return_value = 'bereit'
        return engine

    def test_bereit_erfolgreich(self):
        stimme = self.stimme()
        engine = self.engine()
        fabrik = Mock(return_value=engine)
        fabrik.availableEngines.return_value = ['attrappe']
        with patch.dict(sys.modules, {'PySide6.QtTextToSpeech': SimpleNamespace(QTextToSpeech=fabrik)}):
            self.assertTrue(stimme._bereit())
        engine.setLocale.assert_called_once()
        self.assertTrue(stimme._bereit())

    def test_keine_engine(self):
        stimme = self.stimme()
        fabrik = Mock()
        fabrik.availableEngines.return_value = []
        fehler = []
        stimme.fehler.connect(fehler.append)
        with patch.dict(sys.modules, {'PySide6.QtTextToSpeech': SimpleNamespace(QTextToSpeech=fabrik)}):
            self.assertFalse(stimme._bereit())
        self.assertIn('Keine lokale Systemstimme', fehler[0])

    def test_stumm_bereit(self):
        self.assertFalse(Stimme()._bereit())

    def test_beschaeftigt(self):
        stimme = self.stimme()
        self.assertFalse(stimme.beschaeftigt())
        stimme._wartend = ['Ansage']
        self.assertTrue(stimme.beschaeftigt())
        stimme._wartend.clear()
        stimme._synthese = self.engine()
        self.assertFalse(stimme.beschaeftigt())
        stimme._synthese.state.return_value = 'spricht'
        self.assertTrue(stimme.beschaeftigt())
        stimme._synthese.state.return_value = 'fehler'
        self.assertFalse(stimme.beschaeftigt())
        stimme._synthese = None
        stimme._spieler = Mock()
        stimme._spieler.isPlaying.return_value = True
        self.assertTrue(stimme.beschaeftigt())

    def test_ansage_sofort(self):
        stimme = self.stimme()
        stimme._synthese = self.engine()
        stimme.ansagen('Ansage')
        stimme._synthese.say.assert_called_once_with('Ansage')

    def test_ansage_warteschlange(self):
        stimme = self.stimme()
        stimme._synthese = self.engine()
        stimme._synthese.state.return_value = 'beschaeftigt'
        stimme.ansagen('Erste')
        stimme.ansagen('Zweite')
        stimme._status('bereit')
        stimme._synthese.say.assert_called_once_with('Erste')
        self.assertEqual(stimme._wartend, ['Zweite'])

    def test_leere_ansage(self):
        stimme = self.stimme()
        with patch.object(stimme, '_bereit') as bereit:
            stimme.ansagen(' ')
        bereit.assert_not_called()

    def test_fertig_signal(self):
        stimme = self.stimme()
        stimme._synthese = self.engine()
        fertig = []
        stimme.abgeschlossen.connect(lambda: fertig.append(True))
        stimme._status('bereit')
        self.assertEqual(fertig, [True])

    def test_sprachfehler(self):
        stimme = self.stimme()
        stimme._wartend = ['Ansage']
        fehler = []
        stimme.fehler.connect(fehler.append)
        stimme._sprachfehler()
        self.assertEqual(stimme._wartend, [])
        self.assertIn('ausgefallen', fehler[0])

    def test_stoppen_alle_quellen(self):
        stimme = self.stimme()
        stimme._synthese = self.engine()
        stimme._spieler = Mock()
        stimme._wartend = ['Ansage']
        stimme.stoppen()
        stimme._spieler.stop.assert_called_once()
        stimme._synthese.stop.assert_called_once()
        self.assertEqual(stimme._wartend, [])

    def test_lesen_ohne_aufnahme(self):
        stimme = self.stimme()
        stimme._synthese = self.engine()
        stimme.lesen('Text', self.ordner / 'fehlt.mp3')
        stimme._synthese.say.assert_called_once_with('Text')

    def test_aufnahmefehler_rueckfall(self):
        stimme = self.stimme()
        stimme._synthese = self.engine()
        stimme._spieler = Mock()
        stimme._ersatztext = 'Ersatz'
        stimme._aufnahmefehler()
        stimme._spieler.stop.assert_called_once()
        stimme._synthese.say.assert_called_once_with('Ersatz')

    def test_aufnahmedauer_nur_beim_spielen(self):
        stimme = self.stimme()
        stimme._spieler = Mock()
        dauern = []
        stimme.dauer.connect(dauern.append)
        stimme._spieler.isPlaying.return_value = True
        stimme._aufnahmedauer(15000)
        stimme._spieler.isPlaying.return_value = False
        stimme._aufnahmedauer(20000)
        self.assertEqual(dauern, [15000])

    def test_aufnahme_mit_attrappe(self):
        stimme = self.stimme()
        pfad = self.schreiben('test.mp3', 'Nur Testdaten, keine Musik')
        spieler = Mock()
        fabrik = Mock(return_value=spieler)
        multimedia = SimpleNamespace(QMediaPlayer=fabrik, QAudioOutput=Mock())
        with patch.dict(sys.modules, {'PySide6.QtMultimedia': multimedia}):
            stimme.lesen('Text', pfad)
            stimme.lesen('Neu', pfad)
        spieler.play.assert_called()
        self.assertEqual(fabrik.call_count, 1)
        self.assertEqual(stimme._ersatztext, 'Neu')

    def test_multimediafehler_rueckfall(self):
        stimme = self.stimme()
        stimme._synthese = self.engine()
        pfad = self.schreiben('test.mp3', 'Nur Testdaten')
        multimedia = SimpleNamespace(QMediaPlayer=Mock(side_effect=RuntimeError('Absichtlich')), QAudioOutput=Mock())
        with patch.dict(sys.modules, {'PySide6.QtMultimedia': multimedia}):
            stimme.lesen('Text', pfad)
        stimme._synthese.say.assert_called_once_with('Text')
