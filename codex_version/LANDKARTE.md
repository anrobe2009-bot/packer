# Landkarte der Zweitfassung

Die Projektlandkarte außerhalb dieses Ordners bleibt auftragsgemäß unverändert.

- __init__.py: Paketkennung.
- __main__.py: Eigenständiger Start, Fehlerprotokoll und geordneter Sprachabschluss.
- logik.py: Zustandsautomat und Zoom ohne Qt.
- dateien.py: Lokale Quellen, Pfadschutz und atomare Zustandsspeicherung.
- texte.py: Markdown, Kürzung, Einführung, Haftung und Webvorstellung.
- aufnahme.py: Optionale Aufnahmen mit ausdrücklich übergebenem Anbieter.
- sprache.py: Lokale Qt-Sprache, Wiedergabe und Stummbetrieb.
- oberflaeche.py: Flexible, zugängliche Qt-Oberfläche und Tastaturaktionen.
- oberflaeche.qss: Sämtliche Farben, Abstände und Fokusmarkierungen.
- test_logik.py: Texte, Dateisuche, Zustand, Zoom und Aufnahmen.
- test_oberflaeche.py: Offscreen-Bedienung, Fokus, Ansagen und Layout.
- test_sprache.py: Sprachsteuerung mit Attrappen ohne echte Audioausgabe.
- test_start_und_stil.py: Startverdrahtung, Kontrast und externe Gestaltung.
- tools/tests_still.sh: Einziger Eingang für Tests, ohne Fenster und Ton.
- tools/testlauf.py: Testausführung mit Logging und Zeilenabdeckung.
- VERHALTEN.md: Vollständige Spezifikation und begründete Abweichungen.
- README.md: Start, Bedienung und Programmschnittstellen.
- pruefung/BERICHT.md: Abschließende Ergebnisse und Grenzen der Prüfung.
- pruefung/lauf_1.txt, lauf_2.txt, lauf_3.txt: Drei vollständige stille Prüfläufe.
- pruefung/abdeckung.json: Zeilenabdeckung des endgültigen dritten Laufs.
- .gitignore: Laufzeit- und temporäre Testdateien ausblenden.
