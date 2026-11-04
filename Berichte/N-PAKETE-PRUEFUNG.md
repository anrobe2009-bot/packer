# Prüfung aller veröffentlichten Pakete (04.11.)
**Ergebnis:** Ein Paket ist rot (`ai-terminal-bridge`: fest eingetragener 32-stelliger Token in `ai_terminal.py:4406`), sechs sind gelb (nur Pfade `C:\Users\Entwickler`, Protokolle, Sicherungen, Entwicklungsnotizen), drei sind grün; die drei JSON-Dateien von `ai-terminal-bridge` sind Fehlalarm (siehe unten).
**Nicht geprüft:** Binärdateien (DLL, .pyc, Bilder, MP3, APK; zusammen 76 bis 2666 je Paket) und Dateien über 3 MB wurden nicht gelesen, ebenso nicht der Ordner `/home/robert/maxfriends/programme/` und nicht, ob der laufende Server wirklich diesen Ordner ausliefert.
**Nichts verändert:** Die ZIPs wurden nur im Speicher gelesen (nichts entpackt), nichts gelöscht, hochgeladen oder committet; in `/tmp/pk_werkzeug/pruefung/` liegen nur Prüflisten (Dateiname, Zeile, Art, keine Werte).

## Was Robert bei Rot tun muss (ich habe nichts davon getan)
1. Prüfen, ob der Token `CTB_PASTE_TOKEN` (`AI Terminal Bridge/ai_terminal.py`, Zeile 4406, zweimal beim Einfügen verglichen) auf deinem Rechner oder bei anderen noch gilt. Wenn ja: einen neuen Wert erzeugen, der nicht im Quelltext steht (zufällig je Installation), und das Programm neu starten.
2. Das Paket von der Webseite nehmen, solange der Token im Quelltext steht: den Ordner `/home/robert/maxfriends/pakete/ai-terminal-bridge` aus `pakete/` herausnehmen (verschieben statt löschen); die Karte verschwindet dann, weil der Server nur Ordner mit ZIP zeigt.
3. Danach bereinigt neu packen (Token raus, Protokolle `ai_terminal_error.log.1/.3`, Sicherungen `*.vor_*`).
4. Ein Anbieterschlüssel wurde nicht gefunden, eine Sperrung beim Anbieter ist nach diesem Scan nicht nötig. Das Paket liegt seit 01.09. auf der Webseite; der Download braucht eine Anmeldung, wer es seitdem geladen hat, kennt den Token.

## Tabelle (alle Pakete Fassung 1.0, Windows, ZIP vorhanden, Vorstellung vorhanden)
Spalten: (1) Geheimnisse in eigenem Code, in Klammern Treffer in Fremdbibliotheken unter `pakete/` | (2) Pfadstellen in eigenen Dateien | (3) Protokolle | (4) Sicherungen | (5) Berichte/wissen/.git/.claude/Cache.

| Paket | Größe | (1) | (2) | (3) | (4) | (5) | Ampel | Empfehlung |
|---|---|---|---|---|---|---|---|---|
| ai-terminal-bridge | 61 MB | 18 Treffer: 1 echter Verdacht (+2 Kopien in Sicherungen), 17 Fehlalarm; (0) | 4977 in 4 Dateien | 2 | 6 | 0 | **rot** | Neu packen; Handlung 1–3 oben, bis dahin offline nehmen |
| cwb | 234 MB | 0 (91) | 685 in 15 Dateien | 3 | 1 | 7 | gelb | Neu packen |
| deploy | 59 MB | 0 (0) | 0 (fremd 2) | 0 | 0 | 0 | grün | So lassen |
| launcher | 59 MB | 0 (0) | 1 in 1 Datei | 0 | 0 | 0 | gelb | So lassen, beim nächsten Bau bereinigen |
| memory_hub | 59 MB | 0 (0) | 29 in 10 Dateien | 0 | 0 | 0 | gelb | Neu packen |
| multi-schreiber | 79 MB | 0 (9) | 1 in 1 Datei | 0 | 0 | 0 | gelb | So lassen, beim nächsten Bau bereinigen |
| packer | 25 MB | 0 (0) | 5 in 3 Dateien | 0 | 0 | 2 | gelb | Neu packen |
| prompt_optimizer | 26 MB | 0 (9) | 0 | 0 | 0 | 0 | grün | So lassen |
| schreibe-ohne-ki | 135 MB | 0 (1) | 0 (fremd 23) | 0 | 0 | 0 | grün | So lassen |
| schreiber-mit-ki | 46 MB | 0 (8) | 1 in 1 Datei | 0 | 0 | 0 | gelb | So lassen, beim nächsten Bau bereinigen |
| hausgemacht | 81 MB | nicht geprüft (nur APK) | – | – | – | – | – | Siehe unten |

Treffer in Fremdbibliotheken (alle Pakete zusammen nach Name, Beispielcode und Dokumentation der Bibliotheken; nicht einzeln gelesen): kubernetes, requests_oauthlib, oauthlib, pygments, google-auth, cryptography, win32, pydantic, grpc, comtypes, speech_recognition (dort ein bekannter öffentlicher Standardschlüssel der Bibliothek, nicht deiner; das ist meine Einschätzung, nicht gemessen).

## Fundstellen der gelben Pakete (nur Name, Zeile, Art)
- **Pfad `C:\Users\Entwickler`:** `cwb`: `CWB/CWB_ANWEISUNG_FUER_KI.md` (Zeilen 7, 22, 309), `core/android_screenshot.py:58`, `core/sicherheit.py:93` (Platzhalter `C:\Users\...`, vermutlich harmlos), `haenger/haenger_2026-10-07_*.txt` (7 Dateien, Zeile 2), `wissen/offen.md`, `wissen/tagebuch.md`. `launcher`: `Launcher/launcher_daten.py:67`. `memory_hub`: `projektanweisung.txt`, `start_anweisung_fuer_ki.txt` und 8 Dateien in `archiv/`. `multi-schreiber`: `app/sounds.py:7`. `packer`: `packer.py:1646`, `packer_beschreibung.py:33`, `packer_pakete.py:391-393`. `schreiber-mit-ki`: eine Datei (Name in `pruefliste_schreiber-mit-ki.txt`). `ai-terminal-bridge`: `aufraeumen.py:21`, `einbau_neustart.py:18`.
- **Protokolle:** `cwb`: `CWB/cwb_fehler.log.1`, `.3`, `index/index_fehler.log.3` (zusammen mit Pfaden in hunderten Zeilen). `ai-terminal-bridge`: `ai_terminal_error.log.1`, `.3` (fast alle der 4977 Pfadstellen).
- **Sicherungen:** `cwb`: `core/waechter_anzeige.py.vor_block33`. `ai-terminal-bridge`: `ai_terminal.py.vor_ansage`, `.vor_lampe`, `ai_terminal_agenten.json.vor_agy_20260825_114514`, `…vor_skiptrust_20260825_123037`, `atb_bereit.py.vor_bericht_20260825_114323`, `.vor_which_20260825_113037`.
- **Entwicklungsordner:** `cwb`: `.claude/skills/oberflaeche/SKILL.md`, `wissen/` (landkarte, offen, plan_bruecke, plan_leitstand, sanierungsplan, tagebuch). `packer`: `wissen/offen.md`, `wissen/tagebuch.md` (Projektgedächtnis, nicht für Fremde gedacht).

## Besonderer Blick: ai-terminal-bridge
- **Drei JSON-Dateien (`ai_terminal_anbieter.json`, `_vorlagen.json`, `_agenten.json`):** Fehlalarm. Die gemeldeten Stellen (anbieter: Zeilen 29, 39, 49, 69; vorlagen: 49, 66, 81, 111, 126; agenten: 65) sind alle das Feld `schluesselmuster`, und jeder gefüllte Wert ist ein gültiger regulärer Ausdruck mit Sonderzeichen: ein Suchmuster, mit dem das Programm fremde Schlüssel erkennt, kein Schlüssel. Dasselbe gilt für deren Sicherungskopien.
- **Echter Verdacht:** `ai_terminal.py:4406`, Konstante `CTB_PASTE_TOKEN`, 32 Zeichen, nur Hexziffern, steht nur dort und wird zweimal verglichen (`if token != CTB_PASTE_TOKEN`). Das sieht nach einem gemeinsamen Geheimnis aus, nicht nach einem Platzhalter. Ob es auf deinem Rechner gilt, habe ich nicht geprüft. Dieselbe Konstante steht wahrscheinlich in den Sicherungen `.vor_ansage` (Zeile 4334) und `.vor_lampe` (Zeile 4329); nicht verglichen.
- **Protokolle:** `ai_terminal_error.log.1` und `.3` tragen zusammen fast 5000 Pfadstellen; was sonst darin steht, wurde nicht gelesen.

## Besonderer Blick: Paket Cwb (234 MB, entpackt 622 MB, 11018 Dateien)
- **Größte Teile (entpackt):** `pakete/claude_agent_sdk` 221 MB (52 Dateien), `pakete/PySide6` 89 MB, `pakete/kubernetes` 59 MB (2601 Dateien), `pakete/onnxruntime` 40 MB, `python/` (mitgelieferter Python) 32 MB, `numpy.libs` 21 MB, `google` 16 MB, `numpy` 15 MB, `PIL` 15 MB, `grpc` 12 MB, `cryptography` 11 MB. Eigener Code: `core/` 87 Dateien, `memory_hub/` 11, `index/` 7, `haenger/` 7, `wissen/` 6.
- **Eigene Geheimnisse:** keine gefunden. Keine Datei mit verdächtigem Namen (`einstellungen`, `.env`, `token.json` usw.) im Paket; im Hauptordner liegen nur `paket.json` und `anforderung.json`.
- **Was nicht hineingehört:** `wissen/` (Tagebuch und Pläne), `.claude/`, `haenger/` (sieben Absturzberichte vom 07.10. mit Pfad), die Protokolle `.log.1/.3` und die Datei `CWB_ANWEISUNG_FUER_KI.md` mit Pfad. Ob `kubernetes` und `onnxruntime` wirklich gebraucht werden, wurde nicht geprüft; sie machen zusammen etwa 100 MB aus.

## Webseite und Vorstellung
- Der Server (`backend/app/routers/downloads.py`) zeigt einen Ordner nur, wenn er eine `.zip` enthält (`_suche`), und spielt `audio/vorstellung.mp3`.
- Alle zehn Programmordner haben ZIP und `vorstellung.mp3`: sichtbar und anhörbar (ai-terminal-bridge, cwb, deploy, launcher, memory_hub, multi-schreiber, packer, prompt_optimizer, schreibe-ohne-ki, schreiber-mit-ki).
- `hausgemacht` enthält nur `hausgemacht-0.9.0-release.apk`: keine ZIP, keine Vorstellung, die Webseite findet es nicht. Es ist alt gegenüber 0.31.x (Gedächtnis: neuere Dateien liegen unter `programme/`), die APK wurde nicht gescannt (Binärdatei).
- Ob der laufende Server tatsächlich diesen Ordner als `/app/pakete` einbindet, habe ich nicht geprüft.

## Hinweis zur Prüfung
Der Scan ist streng gestellt. Er hat zwei Fehlalarmquellen, die ich oben benannt habe (Regex-Felder, Beispielcode in Bibliotheken); ein Schlüssel, der in einer Binärdatei oder in Fremdcode steckt, würde als Fremdtreffer untergehen oder gar nicht gesehen. Prüflisten: `/tmp/pk_werkzeug/pruefung/pruefliste_<paket>.txt`, Gesamtergebnis `ergebnis.json` dort.
