# Offene Punkte packer

- 2026-09-06 Regel in `packer.py` (GEHEIM_TEILE-Prüfung, Zeile ~3775) muss Quelltext-Endungen ausnehmen, damit `mcp` gepackt werden kann.
- 2026-09-06 Änderung konnte nicht geschrieben werden – Sitzung stand auf "Nur lesen"; Edit an `packer.py` (Zeilen ~1048-1092, 1672, 3386, 3775-3783) muss noch nachgeholt und mit echtem Packlauf geprüft werden.
- 2026-09-06 Weiterhin nur Entwurf – kein Schreibmodus verfügbar, Änderung nicht eingetragen, Packlauf zur Prüfung steht noch aus.
- 2026-09-06 Fix-Entwurf aus vorheriger Zeile liegt bereit, aber weiterhin nicht eingetragen – Schreibmodus und Packlauf-Prüfung stehen aus.
- 2026-09-06 Fix für die client_credentials.py-Falschmeldung (si
- 2026-09-06 - Echter End-to-End-Packlauf mit einem `mcp`-Testprojekt über `testbau_kopflos.py` lief im Hintergrund, Ergebnis noch nicht bestätigt.
- 2026-09-06 `starter.py` bzw. der Installer könnten den Lauf mit `logging` in eine Datei protokollieren, damit Fehler künftig ohne manuellen Konsolenstart sichtbar sind.
- 2026-09-06 `pk._probelauf_einmal` in `packer_pakete.py` setzt beim internen Test kein sys.frozen, prüft also nicht denselben Weg wie der echte Start und hätte diesen Fehler nicht gefunden.
- 2026-11-04 Fünf Ja/Nein-Fragen an Robert im Bericht (getrennte Linux-Fassung, Zielsystem Zorin mit Systempython3, pip beim Installieren, Textinstaller als Zwischenstand, Pflege der Windows-Fassung).
- 2026-11-04 Ob die gepackte CWB nach den Fixes vom 06.09. unter Windows startet, ist unbestätigt. `_probelauf_einmal` setzt kein `sys.frozen`.
- 2026-11-04 Haftungs-Startbildschirm mit aktiver Bestätigung und Lizenzangabe steht nur als Platzhalter im Installer (Abschnitt 2). Robert muss noch entscheiden, ob die Windows-Fassung weiter gepflegt wird.
- 2026-11-04 Fünf Ja/Nein-Fragen an Robert im Bericht: Wahlfeld "für mich installieren oder veröffentlichen", Erzeugung der gesprochenen Vorstellung, `.tar.gz` bzw. ZIP für die Webseite (sie findet nur `.zip`), Inhaltsprüfung auch im Windows-Packer, Bereinigung der veröffentlichten Pakete. Dort stecken `C:\Users\Entwickler`-Pfade und Protokolle, bei `ai-terminal-bridge` besteht Verdacht auf Zugangsdaten in drei JSON-Dateien.
- 2026-11-04 Robert muss entscheiden: `ai-terminal-bridge` hat fest eingetragenen Token `CTB_PASTE_TOKEN` (`ai_terminal.py:4406`). Prüfen, ob er noch gilt, Paket aus `pakete/` nehmen und bereinigt neu packen. `cwb`, `memory_hub` und `packer` sollten ebenfalls neu gepackt werden.
- 2026-11-04 `hausgemacht` hat nur eine alte APK 0.9.0 ohne ZIP und Vorstellung, die Webseite findet es nicht.
- 2026-11-04 Robert muss die drei Vorstellungstexte freigeben und die überholten Ordner `pakete_neu/cwb`, `memory_hub` und `packer` entfernen. `cwb` enthält `bruecke/daten_vor_umzug.tgz`, die beiden anderen eine falsche `requirements.txt`. Ebenso offen: ob `bruecke/` aus dem CWB-Paket ausgeschlossen werden soll, die `requirements.txt` der CWB (unvollständig) und das Memory-Hub-Paket (Module aus CWB `core/` fehlen).
- 2026-11-04 Robert muss die Texte für CWB und Packer freigeben oder ändern. Erst danach darf das Sprechen mit Edge TTS laufen (`--vorstellung-freigeben` oder `--vorstellung-text`).
- 2026-11-04 Robert muss die beiden Audios anhören und freigeben (zu lang?). Außerdem offen: ob der Code-Index im CWB-Paket optional werden soll (Umgebung belegt 7,3 GB wegen torch), ob der Menüeintrag den Aufpasser starten soll, und die überholten Ordner in `pakete_neu/` (`cwb`, `memory_hub`, `packer`, `memory_hub_2`) wegräumen.
- 2026-11-06 Roberts Entscheidung steht aus, ob diese Ergänzungen und Deutungen so bleiben; der Diff von `codex_version/` samt Tests wurde in diesem Auftrag nicht geprüft.
