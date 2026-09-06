# Tagebuch packer

- 2026-09-06 Baufehler untersucht, nichts geändert: Die Endkontrolle im fertigen Archiv bricht ab, weil `_geheim_grund()` den Teilstring "_credentials" auch bei Fremdcode wie `mcp/client/auth/extensions/client_credentials.py` als Zugangsdaten wertet, statt Quelltextdateien (.py) davon auszunehmen.
- 2026-09-06 [OFFEN] Regel in `packer.py` (GEHEIM_TEILE-Prüfung, Zeile ~3775) muss Quelltext-Endungen ausnehmen, damit `mcp` gepackt werden kann.
- 2026-09-06 Fehlerursache genauer eingegrenzt: In `_geheim_grund()` prüft GEHEIM_TEILE Namen von Quelltextdateien genauso wie bei Datendateien, obwohl `_skip_grund()` diese Ausnahme für Quelltext bereits kennt – Lösung entworfen (Inhaltsprüfung per neuem `leser`-Parameter, gemeinsame Fundstellen-Suche `_geheimnis_fundstelle`).
- 2026-09-06 [OFFEN] Änderung konnte nicht geschrieben werden – Sitzung stand auf "Nur lesen"; Edit an `packer.py` (Zeilen ~1048-1092, 1672, 3386, 3775-3783) muss noch nachgeholt und mit echtem Packlauf geprüft werden.
- 2026-09-06 Fix-Entwurf für die Endkontrolle steht: `_geheim_grund()` soll bei Quelltext-Endungen (.py u.a.) nicht mehr nach Namen, sondern per neuem `leser`-Parameter nach Inhalt entscheiden, mit gemeinsamer Fundstellen-Suche `_geheimnis_fundstelle()` und angepassten Aufrufstellen (packer.py:1672, 3386, 3775/3779).
- 2026-09-06 [OFFEN] Weiterhin nur Entwurf – kein Schreibmodus verfügbar, Änderung nicht eingetragen, Packlauf zur Prüfung steht noch aus.
- 2026-09-06 Kein neuer Fortschritt: erneut nur der Nur-Lesen-Modus bestätigt, keine weitere Änderung am Entwurf.
- 2026-09-06 [OFFEN] Fix-Entwurf aus vorheriger Zeile liegt bereit, aber weiterhin nicht eingetragen – Schreibmodus und Packlauf-Prüfung stehen aus.
- 2026-09-06 Anfrage zum "Zwischenablage-Wächter" abgelehnt: Der Bestand existiert nicht im Projektordner `packer`, gehört zu einem anderen Projekt.
- 2026-09-06 [OFFEN] Fix für die client_credentials.py-Falschmeldung (si
- 2026-09-06 - Fehler behoben: `_geheim_grund()` entscheidet bei Quelltext-Endungen (.py u. a.) nicht mehr nach Dateiname, sondern liest bei Namenstreffern den Inhalt und lehnt nur bei echtem Zugangsschlüssel ab, mit Zeilennummer und Fundstelle im Abbruchgrund; alle drei Prüfstellen (Bauordner, Endkontrolle im Programmordner, Endkontrolle im ZIP) sowie `_geheimnis_verdacht()` wurden entsprechend angepasst.
- 2026-09-06 - Mit synthetischen Tests und der echten `mcp`-Datei `client_credentials.py` geprüft: harmloser Fremdcode läuft durch, ein Test mit echtem Schlüssel wird korrekt mit Fundstelle abgelehnt.
- 2026-09-06 - [OFFEN] Echter End-to-End-Packlauf mit einem `mcp`-Testprojekt über `testbau_kopflos.py` lief im Hintergrund, Ergebnis noch nicht bestätigt.
- 2026-09-06 Ursache für "installiertes Programm startet nicht" gefunden: Desktop-Verknüpfung zeigt auf `pythonw.exe` mit Argument `starter.py`, das ruft `runpy.run_path()` ohne try/except auf – Traceback landet auf stderr, das `pythonw.exe` (kein Konsolenfenster) verwirft; keine Log-Datei fängt ihn auf. Robert genannt: Fehler sichtbar machen mit `python\python.exe starter.py` (statt `pythonw.exe`) aus einer Konsole im Installationsordner. Keine Codeänderung vorgenommen, nur Diagnose.
- 2026-09-06 [OFFEN] `starter.py` bzw. der Installer könnten den Lauf mit `logging` in eine Datei protokollieren, damit Fehler künftig ohne manuellen Konsolenstart sichtbar sind.
