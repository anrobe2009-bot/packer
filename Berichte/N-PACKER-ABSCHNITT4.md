# Packer Abschnitt 4: Vorstellungen gesprochen, CWB unter Linux lauffähig (04.11.)
**Nicht geprüft:** Gehört habe ich die Vorstellungen nicht (das ist dein Schritt), die echten zenity-Fenster und Orca nicht, und von CWB nur den Start bis zum Fenster (offscreen); Claude-Anbindung, Diktat, Code-Index und Sprachausgabe liefen nicht (Ton war im Test absichtlich gesperrt). Installiert wurde nur in einem Test-Home unter `/tmp`, nicht in dein echtes Home, und die Webseite zeigt `pakete_neu/` nicht an.
**Nebenwirkung beim ersten Startversuch:** Die Test-CWB fand deine laufende CWB über die gemeinsame Sperrdatei im Laufzeitordner, beendete sich mit der Ansage „CWB läuft schon“ und hat dabei eventuell kurz über Lautsprecher gesprochen (etwa 16:59); an deiner echten Instanz wurde nichts verändert. Danach lief der Test mit eigenem Laufzeitordner und gesperrtem Ton.
Zurücknehmen je Punkt (ein Satz): Originalstände und die alten Paketordner `cwb_2` und `packer_2` liegen in `.cwb_sicherung/abschnitt4_punkt1` bis `punkt4`; `packer.py` und das echte CWB-Projekt wurden nicht angefasst.

## 1. Texte korrigiert
- Cwb: Der Satz „Der Quellcode liegt offen“ ist raus, übrig bleibt „Cwb ist kostenlos.“ Packer: ebenso, und die Wendung „ohne etwas installieren zu müssen oder Virenwarnungen zu erhalten“ ist raus; der Satz lautet jetzt „… so zu verpacken, dass sie jeder nutzen kann.“ Sonst unverändert; Memory Hub: nichts erzeugt.
- Die freigegebenen Fassungen liegen in `pakete_zusatz/cwb.vorstellung.txt` und `packer.vorstellung.txt`; der Textgenerator in `packer_vorstellung.py` sagt „kostenlos“ ohne Quellcode-Satz.
- Auch die Beschreibung auf der Webseitenkarte (`paket.json` von `packer_2`) trägt den geglätteten Satz. Die alte `pakete/packer/paket.json` auf der Seite enthält die Virenwarnungs-Wendung noch (nicht angefasst).
- „kostenlos“ habe ich stehen lassen, weil du nur den Quellcode-Satz gestrichen hast; sag Bescheid, wenn das auch raus soll.
- Zurücknehmen: `packer_vorstellung.py` aus `.cwb_sicherung/abschnitt4_punkt1/` zurückkopieren.

## 2. Gesprochen (Edge TTS, Katja, gleiche Erzeugung wie bei den vorhandenen Paketen)
- `pakete_neu/cwb_2/audio/vorstellung.mp3` und `pakete_neu/packer_2/audio/vorstellung.mp3`, gleicher Aufbau und Name wie in `pakete/`.
- **Dauer:** CWB 1:22 (82,3 s), Packer 1:16 (76,3 s). Das ist länger als „etwa eine Minute“; die alten Vorstellungen dauern etwa 40 Sekunden.
- **Format und Abspielbarkeit:** MP3 (MPEG-Audio Layer III), mono, 24 kHz, 48 kbit/s, 494 KB und 458 KB. `ffprobe` liest beide ohne Fehler, `mpg123 -t` dekodiert sie vollständig bis zum Ende (1:22 und 1:16).
- Erzeugt mit `edge-tts` 7.3.1 aus der eigenen Umgebung `/tmp/pk_werkzeug/ttsvenv` (nicht systemweit). Die beiden freigegebenen Texte gingen dazu an den Edge-TTS-Dienst; sonst wurde nichts übertragen.
- Die ZIPs in `cwb_2` und `packer_2` habe ich dafür neu geschrieben (nur diese beiden eigenen Linux-Pakete, mit dem neuen Schalter `--ersetzen`, der nur Linux-Pakete dieses Packers erneuert und nichts löscht).
- Zurücknehmen: aus `.cwb_sicherung/abschnitt4_punkt2/` stehen die Vorgängerstände von `cwb_2` und `packer_2` (ohne Audio).

## 3. CWB lauffähig unter Linux
- **Importe des Pakets (Analyse aller `.py`):** hart gebraucht PySide6, claude-agent-sdk, requests (standen schon in der Liste). Weich (in try oder Funktion): edge-tts, chromadb (standen drin), faster-whisper, sounddevice, numpy (Diktat, `core/diktat.py`; fehlten). `mcp` und `starlette` stehen nur in `bruecke/server.py` (der Server im Docker-Container mit eigener `requirements.txt`), `win32clipboard`, `win32com`, `win32con` gibt es nur unter Windows (pywin32 steht mit Windows-Bedingung bereits drin).
- **Ergänzt (nur im Paket, aus `pakete_zusatz/cwb.requirements.txt`):** `faster-whisper`, `sounddevice`, `numpy`; die Namen habe ich auf PyPI bestätigt (`pip index versions`: 1.2.1, 0.5.6, 2.5.4). Unsichere Namen gab es nicht, deshalb wurde nichts geraten. Der frühere Hinweis „PySide6 fehle“ war ein Fehlalarm der Namensprüfung und ist behoben.
- **Installer-Test (Test-Home, eigene Umgebung):** Mit der vollständigen Liste lief die Installation fehlerfrei durch (Code 0): PySide6 6.12.0, claude-agent-sdk 0.2.178, edge-tts, requests, chromadb 1.5.9, faster-whisper 1.2.1, sounddevice, numpy, sentence-transformers 5.7.0, torch 2.15.0, Menüeintrag und Schreibtisch-Verknüpfung angelegt. **Die Umgebung belegt 7,3 GB** (vor allem der Code-Index mit torch). Die Deinstallation entfernte Ordner, Menüeintrag und Schreibtisch-Verknüpfung.
- **Start offscreen** (installierte Umgebung, Test-Home, eigener Laufzeitordner): Beim ersten Start erscheint das Fenster „CWB — Erste Einrichtung“ (440×505, Bild gespeichert); nach Setzen eines Projektordners im Test-Install öffnet sich das Startfenster „CWB — Projekt wählen“ (1200×850). Im Protokoll steht als Fehler nur, dass die Tonwiedergabe fehlschlug (gewollt gesperrt). Beim Beenden bleibt der Wächter-Prozess der Test-CWB stehen; ich habe ihn beendet.
- **Auffälligkeit:** Der Menüeintrag startet `core/fenster.py` direkt, nicht den Aufpasser aus `cwb_starten.sh` (der nach Abstürzen neu startet). Außerdem teilt sich die installierte CWB die Einzelinstanz-Sperre mit der Entwicklungs-CWB: beide laufen nicht gleichzeitig.
- Zurücknehmen: `packer_linux.py` aus `.cwb_sicherung/abschnitt4_punkt3/` zurückkopieren und `pakete_zusatz/cwb.requirements.txt` wegnehmen.

## 4. Hinweistext zu den neuen Texten
- Die Anleitung in `cwb_2` und `packer_2` nennt jetzt zuerst das Entpacken der ZIP (`unzip NAME.zip` oder „Hier entpacken“, wie im Vorstellungstext), dann `./installieren.sh` (Ausweichen: `bash installieren.sh`), die Schreibtisch-Verknüpfung, die Einrichtung nur im Benutzerordner und den Satz zu Nutzung auf eigene Gefahr ohne Gewährleistung. Vorher stand dort nur `tar -xzf`, was zur heruntergeladenen ZIP nicht passte.
- Willkommens- und Haftungsfenster des Installers passen schon zu den Texten (Willkommen, Haftungsausschluss mit Bestätigung, dann „Jetzt installieren?“); in Installer und Anleitung steht weder „Quellcode“ noch „Virenwarnungen“ (Suche: 0 Treffer).
- Zurücknehmen: `packer_linux.py` aus `.cwb_sicherung/abschnitt4_punkt4/` zurückkopieren.

## Prüflauf `packer_blank.py` auf die neuen ZIPs (nur Zahlen, keine Werte)
| Paket | Dateien | Geheimnisse | Pfade | Protokolle/Sicherungen | Berichte/wissen/.git/Cache | Ausnahmen | nicht als Text prüfbar |
|---|---|---|---|---|---|---|---|
| cwb_2 | 136 | 0 | 0 | 0 | 0 | 1 (bekannter Testwert) | 6 |
| packer_2 | 17 | 0 | 0 | 0 | 0 | 0 | 3 |
Sauber. `installieren.sh` hat in beiden Rechte 0755.

## Offen für dich
1. Anhören (CWB 1:22, Packer 1:16; zu lang?) und freigeben.
2. 7,3 GB für CWB (torch für den Code-Index): soll der Index im Paket optional werden?
3. Überholte Ordner in `pakete_neu/`: `cwb`, `memory_hub`, `packer`, `memory_hub_2` (ohne Vorstellung, Text nicht freigegeben). Gültig sind nur `cwb_2` und `packer_2`.
4. Soll der Menüeintrag den Aufpasser statt `fenster.py` starten?
