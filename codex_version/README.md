# Eigenständige Packer-Einführung

Start vom Projektordner: `python3 -m codex_version`.
PySide6 ist bereits im System-Python `/usr/bin/python3` verfügbar.
Es wird nichts installiert und kein Netzwerk benötigt.

Die Fassung zeigt den Paket-Startbildschirm und danach die Einführung.
Die ursprüngliche Packer-Hauptoberfläche und der Installer gehören nicht
zu dieser Zweitfassung. Ein abgeschlossenes Programm endet mit Rückgabewert 0.
Der genaue Vergleich mit den Originalen steht in VERHALTEN.md.

Tastatur: Tab und Umschalt+Tab wechseln das Element. Eingabe löst den
gewählten Knopf aus; außerhalb eines Knopfes führt sie weiter. Escape
führt immer weiter. Leertaste auf „Noch einmal“ liest erneut, auf dem
Haken ändert sie die Einstellung, sonst stoppt sie die Stimme. Auf dem
Startbildschirm führt Leertaste weiter. F1 spricht die Hilfe.
Strg+Plus beziehungsweise Strg+= vergrößert, Strg+Minus verkleinert,
Strg+0 stellt Schriftfaktor 1,8 wieder her. Pfeil- und Bildtasten sowie
Strg+Pos1/Ende navigieren im Text. Alt+Pfeiltasten scrollt den gesamten
Fensterinhalt, bei großer Schrift auch waagerecht. Alles bleibt erreichbar.

Zustand und rotierendes Fehlerprotokoll liegen ausschließlich in
`codex_version/laufzeit/`. Für eine erneute vollständige Vorführung können
die beiden zugehörigen Kennzeichendateien dort entfernt werden. Der Zoom
bleibt dabei erhalten. Die Originale werden nie beschrieben.

Vorhandene `splash.mp3` und `einfuehrung.mp3` im Projektordner werden bevorzugt.
Ohne Aufnahme verwendet die Oberfläche die lokale Qt-Systemstimme; ohne
verfügbare Sprach-Engine erscheint eine klare Fehlermeldung. Es gibt keinen
Download und keine nachgeahmte Aufnahme. Echte Sprache ist nur beim normalen
Start aktiv. Tests verwenden stets Stummbetrieb und kontrollierte Attrappen.

## Programmschnittstellen

- `dateien.sammle_text(quelle, name, zweitordner)` sammelt lokale Texte.
- `aufnahme.schreibe(ziel, name, quelle, zweitordner, anbieter)` erzeugt
  Einführungstext und optional eine Aufnahme.
- `aufnahme.schreibe_splash(ziel, name, quelle, marke, anbieter)` erzeugt
  die optionale Splash-Aufnahme.
- `dateien.beschreibung_finden(projekt, einstieg, kurz)` und
  `texte.entwurf(name, version, beschreibung)` liefern die Webvorstellung.
- `aufnahme.vorstellung_schreiben(pfad, text, freigegeben, stimme, anbieter)`
  spricht erst nach ausdrücklicher Freigabe.
- `Ablauf(name, text, Speicher(ordner))` und `Einfuehrung(ablauf, ...)`
  erlauben die Einbettung in ein anderes Qt-Programm; das Signal `fertig`
  meldet den Abschluss. Die einbettende Anwendung steuert ihren eigenen Start.

Ein Aufnahme-Anbieter ist eine synchrone Funktion `(pfad, text, stimme)`.
Er muss die Zieldatei schreiben. Nur Dateien ab 2000 Byte werden angenommen;
dies ist die Größenprüfung des Originals, keine Prüfung des Audioformats.
Ohne Anbieter wird ausschließlich der Text erzeugt. Alle Ausgaben müssen
innerhalb dieser Zweitfassung liegen; Quellen müssen innerhalb des Projekts
liegen. Geschützte Dateinamen und Verzeichnisse werden vor dem Lesen abgewiesen.

## Stille Prüfung

Einziger Testeingang: `bash codex_version/tools/tests_still.sh`.
Er setzt offscreen, Stummbetrieb und lokale Qt-Laufzeitverzeichnisse.
Er verwendet unittest und die Standardbibliothek zur Zeilenmessung;
zusätzliche Testpakete sind nicht nötig. Alle Testdaten liegen unter
`.testlauf/` und werden nach jedem Testfall entfernt.

Die Datei `.testlauf/abdeckung.json` beschreibt ausgeführte Anweisungszeilen
in Programmfunktionen. Modulinitialisierung wird nicht mitgerechnet;
Zweigabdeckung wird nicht gemessen. Die endgültigen drei Laufprotokolle
und die Bewertung stehen unter `pruefung/`.
