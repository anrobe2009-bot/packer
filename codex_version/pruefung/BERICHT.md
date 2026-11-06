# Abschlussbericht

Die eigenständige PySide6-Einführung ist fertig. Änderungen liegen
vollständig unter codex_version/. Originale und vorher vorhandene Änderungen
außerhalb dieses Ordners wurden nicht angefasst. Keine Installation, kein
Netzwerk, kein Commit, kein Push und kein Git-Stash.

## Ergebnis

Der Zwischenstand wurde kritisch geprüft und weitergeführt. Behoben wurden
insbesondere fehlende Schriftvererbung unter QSS, unbrauchbare Tastenzuordnung
für Wiederholung und Stopp, fehlende Tastaturnavigation im schreibgeschützten
Text sowie verwaiste Timer-Rückrufe auf bereits gelöschte Sprachobjekte.
Ein späterer Sprachfehler blockiert den automatischen Start nicht. Der
Sprachabschluss wird beim eigenständigen Beenden abgewartet. Namen und
Beschreibungen sind auch für die Scrollleisten gesetzt; Alt+Pfeiltasten
macht den gesamten Inhalt bei großer Schrift per Tastatur erreichbar.

Start: vom Projektordner `python3 -m codex_version` mit dem vorhandenen
System-Python `/usr/bin/python3` und dessen PySide6. Die Originaloberfläche,
Originalinstaller und fremde Programme werden dabei nicht gestartet.

## Drei endgültige vollständige Läufe

Ausschließlich `bash codex_version/tools/tests_still.sh`, jeweils offscreen
und stumm, ohne reale Sprach-Engine oder Audioausgabe:

| Lauf | Tests | Ergebnis | Gemessene Testdauer |
|---|---:|---|---:|
| 1 | 133 | alle bestanden | 1,542 Sekunden |
| 2 | 133 | alle bestanden | 1,540 Sekunden |
| 3 | 133 | alle bestanden | 1,517 Sekunden |

Die vollständigen Ausgaben stehen in lauf_1.txt bis lauf_3.txt.
Es gab keine übersprungenen Tests. Frühere Entwicklungsläufe fanden Fehler,
die vor diesen drei Läufen behoben wurden. Dazu kommt ein echter separater
Offscreen-Prozess mit Qt-Ereignisschleife, der beide Bildschirme durchläuft,
den Zustand speichert und regulär endet. Die Sprachkomponenten werden
zusätzlich mit Attrappen auf Warteschlangen, Stopp, Aufnahmefehler,
Systemstimmen-Rückfall und Fehlermeldungen geprüft.

Gemessene Zeilenabdeckung der Programmfunktionen: 561 von 581 Zeilen,
gerundet 96,6 Prozent. Modulinitialisierung ist ausgenommen; dies ist keine
Zweigabdeckung. Modulwerte und fehlende Zeilen stehen in abdeckung.json.
Nicht abgedeckt sind insbesondere einzelne seltene Dateisystemfehler,
einige Schutzpfade und Ersatzfälle; der Prozentwert ersetzt keine reale
Bedienungsprüfung. Die Testwerkzeuge selbst gehören nicht zu dieser Messung.
Die erwarteten Fehlerprotokolle absichtlich ausgelöster Fehler liegen
unter .testlauf/fehler.log. Qt meldet im Offscreen-Plugin seine üblichen
propagateSizeHints-Hinweise; alle Prüfungen bestehen trotzdem.

## Widersprüche und Entscheidungen

Der Packer selbst hat einen älteren Pflicht-Haken; der erzeugte Wrapper
hat einen anderen Bildschirm ohne Haken. Es handelt sich nicht um zwei
wirksame Definitionen derselben Funktion. Verwendet wird der Paketweg,
beide Wege sind in VERHALTEN.md beschrieben.

„Eigener Text unverändert“ gilt für das Sammeln, beim Schreiben wird doch
gekürzt. „Immer Satzgrenze“ hat tatsächlich einen Wort-/Langwort-Rückfall.
Die wirkliche Originalerzeugung versucht zuerst KI, die Beschreibung nennt
zuerst Dateien. Die Original-Splash-Aufnahme und der sichtbare Text
unterscheiden sich. Die Original-Zoomregel gehört zur Hauptoberfläche;
die Einführung erhält sie hier zusätzlich mit der angeforderten Schrift 1,8.
README und Aufbau widersprechen sich beim Python-Vorrang, was diese
Einführung nicht entscheiden muss.

Offline- und Ordnerregeln haben Vorrang: keine KI-Erzeugung, kein Edge-TTS,
keine Schlüssel und keine Zustandsdateien in APPDATA/Home. Aufnahmen können
nur über einen ausdrücklich übergebenen Anbieter erzeugt werden. Die
vorhandene Aufnahme und lokale Qt-Systemstimmen bleiben verwendbar. Eingabe
und Leertaste wurden auf Knöpfen sinnvoll zugeordnet, damit alle Aktionen
tatsächlich ohne Maus erreichbar sind. Einzelheiten und sämtliche Texte,
Prioritäten und Abläufe stehen in VERHALTEN.md.

## Grenzen und ehrliche Bewertung

Logik und offscreen geprüfte Bedienung sind gut abgesichert. Die Fassung
ist übersichtlich und für die anschließende Prüfung durch Claude bereit.
Sie ist wegen der ausdrücklich dokumentierten Anpassungen kein vollkommen
verhaltensgleicher Austausch für jedes ursprüngliche Windows-Skript.

Ungeprüft bleiben tatsächliches Aussehen auf einem echten Bildschirm,
Windows-Verhalten, echte Screenreader und Accessibility-Brücken, reale
Sprach-Engines, hörbare Aussprache und Audiodateien/Codecs. Die Farben
bestehen die rechnerische Kontrastprüfung; daraus folgt keine vollständige
WCAG-Zertifizierung. Die MP3-Prüfung kontrolliert wie das Original nur
mindestens 2000 Byte, nicht das Audioformat. Eine manuelle Prüfung durch
den Nutzer wurde wegen des Verbots echter Fenster und Töne nicht vorgetäuscht.

## Geänderte bestehende Dateien

Alle Pfade relativ zu codex_version/:

- __main__.py
- aufnahme.py
- dateien.py
- oberflaeche.py
- sprache.py
- texte.py
- VERHALTEN.md
- tools/tests_still.sh

## Neue Dateien

- .gitignore
- README.md
- LANDKARTE.md
- test_logik.py
- test_oberflaeche.py
- test_sprache.py
- test_start_und_stil.py
- tools/testlauf.py
- pruefung/BERICHT.md
- pruefung/lauf_1.txt
- pruefung/lauf_2.txt
- pruefung/lauf_3.txt
- pruefung/abdeckung.json

Unverändert übernommen: __init__.py, logik.py und oberflaeche.qss.
Laufzeit- und temporäre Testdateien sind über .gitignore ausgenommen.
