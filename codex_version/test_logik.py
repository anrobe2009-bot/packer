"""Stille Prüfungen der Textregeln, Quellen und Zustandsübergänge."""
import json
import logging
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from codex_version import dateien, texte
from codex_version.aufnahme import schreibe, schreibe_splash, sprich_text, vorstellung_schreiben
from codex_version.logik import Ablauf, Zoom

LOG = logging.getLogger(__name__)


class Dateifall(unittest.TestCase):
    def setUp(self):
        basis = dateien.BASIS / '.testlauf'
        basis.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=basis)
        self.addCleanup(self.temp.cleanup)
        self.ordner = Path(self.temp.name)
        self.speicher = dateien.Speicher(self.ordner / 'zustand')

    def schreiben(self, name, text):
        pfad = self.ordner / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(text, encoding='utf-8')
        return pfad


class Texttests(unittest.TestCase):
    def test_kurztext_bleibt(self):
        self.assertEqual(texte.kuerzen('  Guten Tag.  '), 'Guten Tag.')

    def test_satzgrenze(self):
        self.assertEqual(texte.kuerzen('a' * 55 + '. ' + 'b' * 60, 100), 'a' * 55 + '.')

    def test_wortgrenze(self):
        self.assertEqual(texte.kuerzen('abcd efghi jklm', 12), 'abcd efghi')

    def test_langwort(self):
        self.assertEqual(texte.kuerzen('x' * 800), 'x' * 700)

    def test_ungueltige_grenze(self):
        with self.assertRaises(ValueError):
            texte.kuerzen('Text', 0)

    def test_satzzeichen_prioritaet(self):
        text = 'a' * 55 + '. ' + 'b' * 10 + '! ' + 'c' * 100
        self.assertEqual(texte.kuerzen(text, 100), 'a' * 55 + '.')

    def test_markdown_frage(self):
        self.assertIn('Wozu?', texte.aus_markdown('# Wozu?\nDies ist eine ausreichend lange Antwort auf die Frage.'))

    def test_markdown_titel(self):
        self.assertNotIn('TITEL', texte.aus_markdown('# TITEL\nDies ist eine ausreichend lange Antwort auf die Frage.'))

    def test_markdown_code(self):
        self.assertEqual(texte.aus_markdown('```python\n' + 'code ' * 30 + '\n```'), '')

    def test_markdown_zitatblock(self):
        self.assertEqual(texte.aus_markdown('> Zitat\n' + 'nicht übernehmen ' * 10), '')

    def test_markdown_kurz(self):
        self.assertEqual(texte.aus_markdown('Ein kurzer Satz.'), '')

    def test_markdown_link(self):
        self.assertEqual(texte.aus_markdown('Eine **wichtige** [Beschreibung](https://beispiel.invalid) für alle.'), 'Eine wichtige Beschreibung für alle.')

    def test_bereinigen(self):
        self.assertEqual(texte.bereinigen('# **Text** [Link](ziel)\nweiter'), 'Text Link weiter')

    def test_absatz_auswahl(self):
        self.assertEqual(texte.erster_absatz('# Titel\n\nkurz\n\n' + 'Langer Text ' * 8), ('Langer Text ' * 8).strip())

    def test_absatz_maximal(self):
        self.assertLessEqual(len(texte.erster_absatz('Wort ' * 200)), 421)

    def test_absatz_leer(self):
        self.assertEqual(texte.erster_absatz('# Titel'), '')

    def test_paketaufbau(self):
        dateitext, sprachtext = texte.einfuehrungstexte('Werkzeug', 'Beschreibung.')
        self.assertEqual(dateitext, 'Werkzeug\n--------\n\nBeschreibung.\n\n' + texte.HINWEIS + '\n')
        self.assertTrue(sprachtext.startswith('Werkzeug ist installiert und startet jetzt. Beschreibung.'))
        self.assertNotIn('ist installiert', dateitext)

    def test_ersatztext(self):
        self.assertIn(texte.ERSATZ, texte.einfuehrungstexte('Name', '')[0])

    def test_splash_marke(self):
        text = texte.splash_text('Name', {'autor': 'Autor', 'lizenz': 'GPL', 'web': 'Webseite'})
        for teil in ('Name', 'Autor', 'GPL', 'Webseite', texte.HAFTUNG, 'LICENSE.txt', 'NOTICE.txt', 'zehn Sekunden'):
            self.assertIn(teil, text)

    def test_splash_standard(self):
        self.assertIn('Lizenz MIT.', texte.splash_text('Name', {'lizenz': ' '}))

    def test_vorstellung_vollstaendig(self):
        text = texte.entwurf('Werkzeug', '2.1', 'Eine Beschreibung')
        for teil in ('Werkzeug', '2.1', 'Eine Beschreibung.', texte.MARKE, 'Linux', 'ZIP', 'ausdrücklich bestätigen', 'Benutzerordner', 'ohne Gewährleistung'):
            self.assertIn(teil, text)
        self.assertGreater(texte.woerter(text), 100)

    def test_vorstellung_satzende(self):
        self.assertIn('Wirklich? Werkzeug', texte.entwurf('Werkzeug', '1', 'Wirklich?'))

    def test_woerter(self):
        self.assertEqual(texte.woerter(' eins\n zwei  drei '), 3)

    def test_wartezeit(self):
        self.assertEqual(texte.wartezeit(), 10000)
        self.assertEqual(texte.wartezeit(15000), 16000)
        self.assertEqual(texte.wartezeit(-10), 10000)


class Quellentests(Dateifall):
    def test_eigener_text_vorrang(self):
        text = 'Eigener Text ' * 100
        self.schreiben('einfuehrung.txt', text)
        self.schreiben('paket.json', json.dumps({'einfuehrung': 'Paket'}))
        self.assertEqual(dateien.sammle_text(self.ordner), text.strip())

    def test_pakettext(self):
        self.schreiben('einfuehrung.txt', ' ')
        self.schreiben('paket.json', '{"einfuehrung": "Pakettext"}')
        self.assertEqual(dateien.sammle_text(self.ordner), 'Pakettext')

    def test_kaputtes_paket_rueckfall(self):
        self.schreiben('paket.json', 'kaputt')
        self.schreiben('README.TXT', 'Beschreibung ' * 20)
        self.assertTrue(dateien.sammle_text(self.ordner).startswith('Beschreibung'))

    def test_meta_liste(self):
        self.assertEqual(dateien.meta_lesen(self.schreiben('paket.json', '[]')), {})

    def test_beschreibungsreihenfolge(self):
        for name in ('README.TXT', 'liesmich.md', 'projekt_README.md', 'anleitung_bauen.txt', 'readme_generator.py', 'Handbuch'):
            self.schreiben(name, 'Text')
        self.assertEqual([p.name for p in dateien.beschreibungen(self.ordner)], ['liesmich.md', 'README.TXT', 'Handbuch', 'projekt_README.md'])

    def test_docstring(self):
        self.schreiben('a.py', '"""' + 'Beschreibung ' * 20 + '"""\n')
        self.assertTrue(dateien.sammle_text(self.ordner).startswith('Beschreibung'))

    def test_docstring_syntaxfehler(self):
        self.assertEqual(dateien.docstring(self.schreiben('a.py', 'def kaputt(')), '')

    def test_docstring_alphabetisch(self):
        self.schreiben('b.py', '"""' + 'Zweiter Text ' * 20 + '"""')
        self.schreiben('a.py', '"""' + 'Erster Text ' * 20 + '"""')
        self.assertTrue(dateien.sammle_text(self.ordner).startswith('Erster'))

    def test_zweitordner_beschreibung_vor_eigenem(self):
        self.schreiben('zweiter/README.md', 'Beschreibung ' * 20)
        self.schreiben('zweiter/einfuehrung.txt', 'Eigener Text')
        self.assertTrue(dateien.sammle_text(self.ordner, zweitordner=self.ordner / 'zweiter').startswith('Beschreibung'))

    def test_zweitordner_eigener(self):
        self.schreiben('zweiter/einfuehrung.txt', 'Eigener Text')
        self.assertEqual(dateien.sammle_text(self.ordner, zweitordner=self.ordner / 'zweiter'), 'Eigener Text')

    def test_keine_quelle(self):
        self.assertEqual(dateien.sammle_text(self.ordner), '')

    def test_beschreibung_explizit(self):
        self.assertEqual(dateien.beschreibung_finden(self.ordner, kurz='**Mein Text**'), 'Mein Text')

    def test_beschreibung_paket_prioritaet(self):
        self.schreiben('paket.json', '{"kurz":"Kurz", "beschreibung":"Beschreibung"}')
        self.assertEqual(dateien.beschreibung_finden(self.ordner), 'Beschreibung')

    def test_beschreibung_readme(self):
        self.schreiben('README.md', '# Titel\n\n' + 'Eine Beschreibung ' * 20)
        self.assertTrue(dateien.beschreibung_finden(self.ordner).startswith('Eine Beschreibung'))

    def test_beschreibung_docstring(self):
        pfad = self.schreiben('start.py', '"""' + 'Eine Beschreibung ' * 20 + '"""')
        self.assertLessEqual(len(dateien.beschreibung_finden(self.ordner, pfad)), 301)

    def test_stimme_standard(self):
        self.assertEqual(dateien.stimme_lesen(self.ordner), texte.STANDARD_STIMME)

    def test_stimme_eigen(self):
        self.schreiben('paket.json', '{"stimme":"de-DE-Test"}')
        self.assertEqual(dateien.stimme_lesen(self.ordner), 'de-DE-Test')

    def test_geschuetzte_quellen_ohne_lesen(self):
        with patch.object(Path, 'read_text', side_effect=AssertionError('Darf nicht gelesen werden')):
            for name in ('api_key.txt', '.env', '.aws/config', 'privat.pem', 'zugang/README.md'):
                self.assertEqual(dateien.lesen(self.ordner / name), '')

    def test_ausgabe_nur_zweitfassung(self):
        with self.assertRaises(ValueError):
            dateien.ausgabepfad(dateien.PROJEKT / 'README.md')

    def test_pfad_ausserhalb_abgewiesen(self):
        with self.assertRaises(ValueError):
            dateien.projektpfad(dateien.PROJEKT.parent / 'fremd')

    def test_atomare_ausgabe(self):
        pfad = self.ordner / 'neu' / 'text.txt'
        dateien.atomar_schreiben(pfad, 'Änderung')
        self.assertEqual(pfad.read_text(), 'Änderung')
        self.assertEqual(list(pfad.parent.glob('.schreiben-*')), [])

    def test_atomare_ausgabe_fehler_raeumt_auf(self):
        with patch.object(Path, 'replace', side_effect=OSError('Absichtlich')):
            with self.assertRaises(OSError):
                dateien.atomar_schreiben(self.ordner / 'text.txt', 'Text')
        self.assertEqual(list(self.ordner.glob('.schreiben-*')), [])

    def test_symlink_ausbruch(self):
        pfad = self.ordner / 'verweis'
        pfad.symlink_to(dateien.PROJEKT.parent, target_is_directory=True)
        with self.assertRaises(ValueError):
            dateien.projektpfad(pfad / 'fremd')


class Zustandstests(Dateifall):
    def test_erststart(self):
        self.assertEqual(Ablauf('Test', 'Text', self.speicher).bildschirm, 'start')

    def test_start_weiter(self):
        ablauf = Ablauf('Test', 'Text', self.speicher)
        self.assertEqual(ablauf.weiter(), '')
        self.assertEqual(ablauf.bildschirm, 'einfuehrung')
        self.assertTrue(self.speicher.gesehen('Test', 'start'))

    def test_einfuehrung_weiter(self):
        ablauf = Ablauf('Test', 'Text', self.speicher)
        ablauf.weiter()
        ablauf.weiter()
        self.assertEqual(ablauf.bildschirm, 'fertig')
        self.assertEqual(Ablauf('Test', 'Text', self.speicher).bildschirm, 'fertig')

    def test_erneut_ohne_haken(self):
        ablauf = Ablauf('Test', 'Text', self.speicher)
        ablauf.weiter()
        ablauf.nicht_mehr = False
        ablauf.weiter()
        self.assertEqual(Ablauf('Test', 'Text', self.speicher).bildschirm, 'einfuehrung')

    def test_keine_einfuehrung(self):
        ablauf = Ablauf('Test', '', self.speicher)
        ablauf.weiter()
        self.assertEqual(ablauf.bildschirm, 'fertig')

    def test_fertig_idempotent(self):
        ablauf = Ablauf('Test', '', self.speicher)
        ablauf.weiter()
        self.assertEqual(ablauf.weiter(), '')
        self.assertEqual(ablauf.bildschirm, 'fertig')

    def test_zustand_getrennt(self):
        self.speicher.vermerken('Erstes', 'start')
        self.assertFalse(self.speicher.gesehen('Zweites', 'start'))

    def test_name_kein_pfad(self):
        self.assertEqual(self.speicher.kennzeichen('../name', 'start').parent, self.speicher.ordner)

    def test_ungueltiges_kennzeichen(self):
        with self.assertRaises(ValueError):
            self.speicher.kennzeichen('Test', '../fremd')

    def test_speicherfehler_weiter(self):
        ablauf = Ablauf('Test', 'Text', self.speicher)
        with patch.object(self.speicher, 'vermerken', side_effect=OSError('Absichtlich')):
            self.assertIn('nicht gespeichert', ablauf.weiter())
        self.assertEqual(ablauf.bildschirm, 'einfuehrung')

    def test_zoom_standard(self):
        self.assertEqual(self.speicher.zoom_lesen(), 1.8)

    def test_zoom_persistenz(self):
        self.speicher.zoom_schreiben(2.2)
        self.assertEqual(dateien.Speicher(self.speicher.ordner).zoom_lesen(), 2.2)

    def test_zoom_ungueltiger_inhalt(self):
        for wert in ('nan', 'inf', '0.2', '5', 'Text'):
            dateien.atomar_schreiben(self.speicher.ordner / 'packer_zoom.txt', wert)
            self.assertEqual(self.speicher.zoom_lesen(), 1.8)

    def test_zoom_ungueltige_ausgabe(self):
        for wert in (float('nan'), float('inf'), 0.6, 3.1):
            with self.assertRaises(ValueError):
                self.speicher.zoom_schreiben(wert)

    def test_zoom_schritte(self):
        zoom = Zoom()
        self.assertEqual(zoom.aendern(1), 1.9)
        self.assertEqual(zoom.aendern(-1), 1.8)
        self.assertEqual(zoom.aendern(0), 1.8)

    def test_zoom_grenzen(self):
        zoom = Zoom()
        for _ in range(100):
            zoom.aendern(1)
        self.assertEqual(zoom.faktor, 3.0)
        for _ in range(100):
            zoom.aendern(-1)
        self.assertEqual(zoom.faktor, 0.7)


class Aufnahmetests(Dateifall):
    @staticmethod
    def anbieter(pfad, text, stimme):
        pfad.write_bytes(b'0' * 2000)

    def test_ohne_anbieter(self):
        self.assertEqual(sprich_text(self.ordner / 'test.mp3', 'Text'), '')
        self.assertFalse((self.ordner / 'test.mp3').exists())

    def test_leertext(self):
        self.assertEqual(sprich_text(self.ordner / 'test.mp3', ' ', anbieter=self.anbieter), '')

    def test_aufnahme(self):
        pfad = self.ordner / 'test.mp3'
        self.assertEqual(sprich_text(pfad, 'Text', anbieter=self.anbieter), str(pfad))

    def test_aufnahme_bereinigt(self):
        with patch('codex_version.aufnahme.STANDARD_STIMME', 'Teststimme'):
            def pruefen(pfad, text, stimme):
                self.assertEqual((text, stimme), ('Ein Text', 'Teststimme'))
                self.anbieter(pfad, text, stimme)
            sprich_text(self.ordner / 'test.mp3', 'Ein-\nText', anbieter=pruefen)

    def test_kleine_aufnahme_entfernt(self):
        pfad = self.ordner / 'test.mp3'
        self.assertEqual(sprich_text(pfad, 'Text', anbieter=lambda p, t, s: p.write_bytes(b'0' * 1999)), '')
        self.assertFalse(pfad.exists())

    def test_anbieterfehler(self):
        def kaputt(pfad, text, stimme):
            raise OSError('Absichtlich')
        self.assertEqual(sprich_text(self.ordner / 'test.mp3', 'Text', anbieter=kaputt), '')

    def test_freigabe_gesperrt(self):
        self.assertEqual(vorstellung_schreiben(self.ordner / 'test.mp3', 'Text', anbieter=self.anbieter), '')

    def test_freigabe_erteilt(self):
        self.assertTrue(vorstellung_schreiben(self.ordner / 'test.mp3', 'Text', True, anbieter=self.anbieter))

    def test_paket_schreiben(self):
        self.schreiben('quelle/einfuehrung.txt', 'Meine Beschreibung')
        self.assertTrue(schreibe(self.ordner / 'paket', 'Test', self.ordner / 'quelle', anbieter=self.anbieter))
        self.assertIn('Meine Beschreibung', (self.ordner / 'paket/einfuehrung.txt').read_text())
        self.assertEqual((self.ordner / 'paket/einfuehrung.mp3').stat().st_size, 2000)

    def test_splash_schreiben(self):
        self.assertTrue(schreibe_splash(self.ordner / 'paket', 'Test', self.ordner, anbieter=self.anbieter))
