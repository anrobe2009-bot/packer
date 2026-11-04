# Packer Linux, Abschnitt 2: Fenster-Installer, Haftung, blank packen (04.11.)
**Nicht geprüft:** Die echten zenity-Fenster wurden nicht geöffnet und nicht mit Orca gehört; getestet wurde der Ablauf mit einer zenity-Attrappe (Aufrufe und Antworten protokolliert) und der Text-Rückfall. Die Windows-Fassung des Packers hat die neue Inhaltsprüfung nicht (nur der Linux-Weg), und die Vorstellung (Audio) wurde nicht erzeugt. pip lief nur mit leerer `requirements.txt`; ob die gepackte CWB unter Linux startet, bleibt ungeprüft.
Zurücknehmen: `packer_blank.py` nicht mehr benutzen (Löschen ist Roberts Sache) und in `packer_linux.py` die Zeilen mit `packer_blank` entfernen. `packer_linux.py` auf den Stand von Abschnitt 1 setzen aus `.cwb_sicherung/abschnitt2_linux_2026-11-04/` (dort auch `packer.py`, unverändert). `packer.py` wurde in diesem Abschnitt nicht geändert.

## Erst geprüft: Filterte Abschnitt 1 schon?
Teilweise. Testprojekt `/tmp/pk_falle2/proj` mit 17 erfundenen Fallen, Abschnitt 1 gebaut:
- **Abgefangen (nach Dateiname):** `.env`, `config.json`, `token.json`, `.git`, `__pycache__`, `cache/`, `logs/`, `*.log`, `.cwb/protokoll`.
- **Durchgerutscht:** `.cwb_sicherung/`, `Berichte/`, `wissen/` (Tagebuch), fest eingetragener Schlüssel in `main.py`, `/home/robert/...` und `C:\Users\Entwickler\...` im Quelltext, in `.md` und `.cfg`, ein kurzes Passwort in `hinweise.txt` (Abschnitt 1 prüft Werte erst ab 20 Zeichen).
- Weitere Lücken beim Test an echten Projekten: rotierte Protokolle (`x.log.3`), Sicherungen wie `x.py.bak_vor_216` und `einstellungen.json.sicherung_…`.

## Was gebaut wurde
- **Blank packen** (`packer_blank.py`, neu, mit `logging`): sucht in allen Textdateien nach Schlüsselformen (sk-, ghp_, AIza, AKIA, privater Schlüssel, JWT u. a.), Passwort/Token/Secret-Zuweisungen und persönlichen Pfaden (`/home/NAME`, `/Users/NAME`, `C:\Users\NAME`). Ausgelassen werden zusätzlich `.cwb_sicherung`, `.cwb`, `Berichte`, `wissen`, `.claude`, Caches, `CLAUDE.md`, `*_HEUTE/_SESSIONS/_AUFBAU.txt`, Protokolle und Sicherungen.
- **Verhalten bei Verdacht:** Abbruch, Ausgabe von Datei, Zeile und Art; nie der Wert. Schlüssel werden nie ersetzt. Pfade bricht er ebenfalls ab, außer mit `--pfade-neutralisieren` (Benutzername wird nur in der Paketkopie zu `benutzer`, jede Stelle wird gemeldet, das Original bleibt unverändert).
- **Endkontrolle:** Das fertige `.tar.gz` wird noch einmal gelesen; bei einem Fund wird es verworfen.
- **Zwei Modi:** `packer.py ORDNER` (ganzes Projekt) oder `packer.py DATEI [DATEI ...]` (einzelne Dateien). Im Einzelmodus bricht der Bau ab, wenn eine genannte Datei nach dem Filter nicht ins Paket dürfte (z. B. `config.json`), statt sie still wegzulassen.
- **Fenster-Installer (zenity):** Willkommen, Haftungsausschluss (Textfenster mit Ankreuzfeld, „Weiter“ erst nach Häkchen), „Jetzt installieren?“ Ja/Nein, Fragen zu Ersetzen/pip/Menüeintrag, Fortschrittsfenster, Fertig-Meldung. Ohne Bestätigung oder bei „Abbrechen“ wird nichts angelegt (geprüft: kein Ordner entsteht). Ohne zenity oder Bildschirm oder mit `--text` läuft derselbe Ablauf als Text; Bestätigung dort durch Eintippen von „ich stimme zu“. `--vorgaben` verlangt zusätzlich `--haftung-akzeptiert` (nur für Tests).
- Deinstaller ebenfalls mit Fenster oder Text.
- **Webseiten-Aufbau lokal:** `--webseite ORDNER [--kurz TEXT] [--vorstellung MP3]` legt `NAME/paket/NAME-VERSION.tar.gz` und `NAME/paket.json` (Titel, Marke, Autor, Fassung, Kurztext) an, mit `audio/vorstellung.mp3` nur, wenn eine fertige MP3 übergeben wird. Nichts wird hochgeladen.

## Haftungsausschluss, alt/neu
- **Alt (Windows, `packer.py` ~Zeile 257/549/263):** „Dieses Tool wird ohne Gewaehrleistung bereitgestellt. Nutzung auf eigene Gefahr. Weitergabe erwuenscht - bitte vollstaendig, mit LICENSE.txt und NOTICE.txt.“ / Kästchen „Ich habe den Hinweis gelesen und nutze das Tool auf eigene Gefahr.“ (unter Windows inzwischen ohne Kästchen).
- **Neu:** „[Programm] wird von der KI Stammtisch Cologne Community kostenlos und ohne Gewährleistung bereitgestellt. Die Nutzung erfolgt auf eigene Gefahr. Für Schäden, Datenverlust oder andere Folgen der Installation oder der Nutzung wird keine Haftung übernommen. Der Installer schreibt nur in Ihren Benutzerordner und verändert keine Systemdateien. Lizenz: KI Stammtisch Cologne. Die Lizenzbedingungen stehen in der beiliegenden Datei LICENSE, falls sie dem Paket beiliegt. Weitergabe ist erwünscht, bitte vollständig und mit allen Lizenzdateien.“ Kästchen: „Ich habe den Haftungsausschluss gelesen und bin einverstanden.“
- Änderungen: Schäden und Datenverlust ausdrücklich genannt, „kostenlos“ ergänzt, Zusage zum Benutzerordner (stimmt für diesen Installer), „LICENSE.txt und NOTICE.txt“ zu „allen Lizenzdateien“ (unter Linux liegt nur `LICENSE` bei). Kein juristischer Anspruch.

## Vorhandene Pakete für die Webseite (nur gelesen)
- **Ort:** `/home/robert/maxfriends/pakete/` (Backend liest ihn als `PAKET_DIR`, Standard `/app/pakete`, `backend/app/routers/downloads.py:22`). Ordner: `ai-terminal-bridge, cwb, deploy, launcher, memory_hub, multi-schreiber, packer, prompt_optimizer, schreibe-ohne-ki, schreiber-mit-ki` (dazu `hausgemacht` nur mit APK).
- **Aufbau je Programm:** `NAME/paket/NAME.zip`, `NAME/audio/vorstellung.mp3`, `NAME/paket.json` (Felder titel, marke, autor, version, kurz, installer, beschreibung). Der Server nimmt die erste `.zip` im Ordner (`_suche`, Zeile ~190) und nur `audio/vorstellung.mp3` als Vorstellung (`_vorstellung`, Zeile 197); `einfuehrung.mp3` im ZIP ist ein anderer Text und wird nicht verlinkt.
- **Zusammenhang:** Die Karte zeigt Titel, Fassung, Kurztext und Größe (aus der ZIP berechnet); „Anhören“ spielt `…/oeffentlich/NAME/mp3` ohne Anmeldung, der Download (`/api/downloads/paket/NAME.zip`, `werkzeuge.js:239`) braucht Anmeldung.
- **Stimme/Dienst:** Edge TTS, Stimme `de-DE-KatjaNeural` (`packer_einfuehrung.py:237`, je Projekt änderbar über Feld `stimme` in `paket.json`). Erzeugt wird sie beim Bereitstellen: `packer_hochladen.py:247` (`_vorstellung_sprechen`) baut den Text mit `_werbetext` und ruft `packer_einfuehrung.sprich_text`, das `edge_tts.Communicate(text, stimme).save(…)` ausführt (Internet nötig). Die Webseite nutzt dieselbe Stimme für ihr Vorlesen (`backend/app/routers/tts.py`).
- **Wichtig für Linux:** Der Server sucht nur `.zip`, kein `.tar.gz`. Ein Linux-Paket würde auf der Seite nicht erscheinen (siehe Frage 3). Der Starter, den die Seite ausliefert, ist eine Windows-`.bat`.

## Vorhandene Pakete auf Geheimnisse und Pfade (nur Fundstellen, keine Werte)
Gelesen wurden alle neun ZIPs im Speicher, nichts entpackt oder geändert. Der Scan ist streng; in Fremdbibliotheken (`pakete/…`) gibt es Fehlalarme (Beispiele und Doku in google-auth, cryptography, win32, numpy).
- **Eigener Code, persönlicher Pfad `C:\Users\Entwickler`:** `cwb`: `CWB/CWB_ANWEISUNG_FUER_KI.md` (Zeilen 7, 22, 309), `core/android_screenshot.py:58`, `haenger/haenger_2026-10-07_*.txt` (7 Dateien, Zeile 2). `launcher`: `launcher_daten.py:67`. `multi-schreiber`: `app/sounds.py:7`. `memory_hub`: `projektanweisung.txt`, `start_anweisung_fuer_ki.txt` und acht Dateien in `archiv/`. `packer`: `packer.py:1646`, `packer_beschreibung.py:33`, `packer_pakete.py:391-393`. `ai-terminal-bridge`: `aufraeumen.py:21`, `einbau_neustart.py:18`.
- **Protokolle im Paket (alle mit Pfaden, Tausende Treffer):** `ai-terminal-bridge`: `ai_terminal_error.log.1` und `.3`; `cwb`: `cwb_fehler.log.1`, `.3`, `index/index_fehler.log.3`. Die Endung `.log.N` fängt der Filter nicht.
- **Sicherungsdateien im Paket:** `ai-terminal-bridge`: `ai_terminal.py.vor_ansage`, `.vor_lampe`, `ai_terminal_agenten.json.vor_*`.
- **Entwicklungsordner im Paket:** `packer/wissen/offen.md` und `tagebuch.md`, `cwb/.claude/skills/oberflaeche/SKILL.md`.
- **Verdacht auf Zugangsdaten in eigenen Dateien (Wert nicht angesehen, bitte prüfen):** `ai-terminal-bridge`: `ai_terminal_anbieter.json` (4 Stellen ab Zeile 29), `ai_terminal_vorlagen.json` (5 Stellen ab Zeile 49), `ai_terminal_agenten.json` (Zeile 65) samt Sicherungen. Bei `cwb`, `multi-schreiber` u. a. nur Treffer in Fremdbibliotheken. Die Treffer in `_install.ps1`/`_deinstall.ps1` und `packer.py` sind Registry-Pfade (Fehlalarm, in der neuen Prüfung behoben).
- **Fremdsystempfade** wie `/home/qt`, `/home/alex`, `C:\Users\runneradmin` stehen in Bibliotheken und sind keine eigenen.

## Test mit Fallen (`/tmp/pk_falle2`, Hilfsskript `/tmp/pk_werkzeug/falle_bauen.py`)
- Standardbau: Abbruch, alle fünf Funde (Schlüssel `main.py:3`, Passwort `hinweise.txt:1`, Pfade `daten.cfg:1`, `main.py:4`, `main.py:5`) genannt, keine Archivdatei entstand.
- Ohne Schlüssel, mit `--pfade-neutralisieren`: Paket gebaut, Suche nach allen Fallenwerten im entpackten Paket ohne Treffer; `.cwb_sicherung`, `Berichte`, `wissen`, `.git`, `.env`, `config.json`, `token.json`, Caches und Logs fehlen.
- Einzelmodus mit `config.json` in der Liste: Abbruch mit Dateiname.
- Installer: Text ohne Bestätigung → nichts angelegt; `--vorgaben` ohne `--haftung-akzeptiert` → Abbruch; Text mit Bestätigung → installiert, Start und Log stimmen; Fenster-Attrappe: Abbrechen im Haftungsfenster → kein Ordner, „Nein“ bei Installieren → nichts, volle Installation mit Fortschritt, Deinstallation; mit pip (leere Liste) legt `.venv` an, Ausgabe im `install.log`.
- Echte Projekte (nur lesend, Ausgabe in `/tmp`): Packer, CWB und Spamkiller brechen jetzt ab, weil sie echte Pfade `C:\Users\Entwickler` bzw. `/home/robert` im Quelltext tragen; CWB meldet außerdem `core/test_orchestrator_befehle.py:94` (Verdacht auf Schlüssel, Wert nicht angesehen, vermutlich Testwert).

## Fragen an Robert (Ja/Nein)
1. Soll das Wahlfeld „Für mich installieren oder direkt auf die Webseite veröffentlichen“ im Packer gebaut werden? Empfehlung: Ja, aber erst nach Frage 3.
2. Soll die gesprochene Vorstellung (Katja, etwa eine Minute) für Linux-Pakete erzeugt werden, mit Text aus `_werbetext` und deiner Freigabe vor dem Ablegen? Empfehlung: Ja.
3. Soll die Webseite zusätzlich `.tar.gz` finden und einen Linux-Knopf zeigen (oder der Packer neben dem Tarball eine ZIP mit gleichem Inhalt ablegen)? Empfehlung: Ja, die ZIP beizulegen ist der kleinere Eingriff.
4. Soll dieselbe Inhaltsprüfung auch in den Windows-Packer? Empfehlung: Ja, die Funde in den vorhandenen Paketen (Pfade, Protokolle, Sicherungen) zeigen den Bedarf.
5. Sollen die schon veröffentlichten Pakete (vor allem `ai-terminal-bridge` und `cwb`) bereinigt und neu gepackt werden? Empfehlung: Ja, zuerst die drei JSON-Dateien von `ai-terminal-bridge` prüfen.

Kein Commit, kein Push, nichts hochgeladen oder gelöscht. Testordner liegen in `/tmp/pk_falle2` und `/tmp/pk_werkzeug`.
