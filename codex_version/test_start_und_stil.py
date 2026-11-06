"""Startverdrahtung und messbare Gestaltungsvorgaben ohne reale Ausgabe."""
import logging
import subprocess
import sys
import unittest
from unittest.mock import Mock, patch

from codex_version import __main__ as start
from codex_version.dateien import BASIS
from codex_version.test_logik import Dateifall

LOG = logging.getLogger(__name__)


class Starttests(Dateifall):
    def test_vollstaendiger_start_im_offscreen_prozess(self):
        kode = '''
from pathlib import Path
import sys
from PySide6.QtCore import QTimer
from codex_version import __main__ as start
from codex_version.dateien import Speicher

ordner = Path(sys.argv[1])
start.BASIS = ordner
start.Speicher = lambda: Speicher(ordner)
start.lesen = lambda pfad: "Die Einführung für den stillen Starttest."
original = start.Einfuehrung
def fenster(*args, **kwargs):
    ansicht = original(*args, **kwargs)
    QTimer.singleShot(0, ansicht, ansicht.weiter)
    QTimer.singleShot(50, ansicht, ansicht.weiter)
    return ansicht
start.Einfuehrung = fenster
raise SystemExit(start.main())
'''
        ergebnis = subprocess.run([sys.executable, '-c', kode, str(self.ordner)],
                                  capture_output=True, text=True, timeout=10)
        self.assertEqual(ergebnis.returncode, 0, ergebnis.stderr)
        speicher = type(self.speicher)(self.ordner)
        self.assertTrue(speicher.gesehen('packer', 'start'))
        self.assertTrue(speicher.gesehen('packer', 'einfuehrung'))

    def test_start_verdrahtung(self):
        app = Mock()
        app.exec.return_value = 0
        fenster = Mock()
        with patch.object(start, 'BASIS', self.ordner), \
             patch.object(start, 'Speicher', return_value=self.speicher), \
             patch.object(start, 'lesen', return_value='Einführung'), \
             patch.object(start, 'QApplication', return_value=app), \
             patch.object(start, 'Einfuehrung', return_value=fenster), \
             patch.object(start, 'QTimer') as timer, \
             patch.object(start.logging, 'basicConfig') as konfiguration, \
             patch.object(start.sys, 'excepthook'):
            self.assertEqual(start.main(), 0)
            fenster.show.assert_called_once()
            fenster.fertig.connect.call_args.args[0]()
            timer.return_value.start.assert_called_with(15000)
            fenster.stimme.abgeschlossen.connect.assert_called_once_with(app.quit)
            start.sys.excepthook(ValueError, ValueError('Testfehler'), None)
            for handler in konfiguration.call_args.kwargs['handlers']:
                handler.close()

    def test_gesehen_startet_keine_gui(self):
        self.speicher.vermerken('packer', 'start')
        self.speicher.vermerken('packer', 'einfuehrung')
        with patch.object(start, 'BASIS', self.ordner), \
             patch.object(start, 'Speicher', return_value=self.speicher), \
             patch.object(start, 'lesen', return_value='Einführung'), \
             patch.object(start, 'QApplication'), \
             patch.object(start, 'Einfuehrung') as fenster, \
             patch.object(start.logging, 'basicConfig') as konfiguration, \
             patch.object(start.sys, 'excepthook'):
            self.assertEqual(start.main(), 0)
            fenster.assert_not_called()
            for handler in konfiguration.call_args.kwargs['handlers']:
                handler.close()


class Stiltests(unittest.TestCase):
    @staticmethod
    def leuchtdichte(farbe):
        werte = [int(farbe[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [wert / 12.92 if wert <= 0.04045 else ((wert + 0.055) / 1.055) ** 2.4 for wert in werte]
        return sum(wert * gewicht for wert, gewicht in zip(linear, (0.2126, 0.7152, 0.0722)))

    def test_kontrast_alle_textpaare(self):
        for vorn, hinten in (('#f3f6fb', '#142132'), ('#f3f6fb', '#1c3047'),
                             ('#77f2da', '#142132'), ('#ffffff', '#254969'),
                             ('#ffffff', '#356083'), ('#ffdf75', '#254969'),
                             ('#afc4da', '#1c3047')):
            a, b = sorted((self.leuchtdichte(vorn), self.leuchtdichte(hinten)))
            self.assertGreaterEqual((b + 0.05) / (a + 0.05), 4.5, (vorn, hinten))

    def test_stile_extern(self):
        for datei in BASIS.glob('*.py'):
            if datei.name.startswith('test_'):
                continue
            text = datei.read_text(encoding='utf-8')
            self.assertNotRegex(text, r'setStyleSheet\([\"\']')
            self.assertNotIn('setFixedSize(', text)
            self.assertNotIn('setFixedHeight(', text)
            self.assertNotIn('setFixedWidth(', text)
        self.assertNotRegex((BASIS / 'oberflaeche.qss').read_text(), r'\d+(?:px|pt)\b')

    def test_fokus_sichtbar_definiert(self):
        stil = (BASIS / 'oberflaeche.qss').read_text()
        for element in ('QPushButton:focus', 'QCheckBox:focus', 'QPlainTextEdit:focus'):
            self.assertIn(element, stil)
        self.assertIn('border:', stil)
