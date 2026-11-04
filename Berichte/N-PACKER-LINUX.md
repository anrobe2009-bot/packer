# Packer: Linux-Umbau (04.11., nur gelesen, nichts geändert)
Der Packer ist ein tkinter-Programm, das ein Python-Projekt als ZIP mit eigenem Python, Fremdpaketen, Installer, Haftungs-Splash und gesprochener Einführung baut. Fast alles daran ist Windows: Installer (PowerShell+WinForms), Python-embeddable, Verknüpfungen, Registry, Sprachausgabe, Pfade. Ein Umbau auf Linux ist machbar, aber im Kern ein Neubau der Paket- und Installationsschicht; Quellcode-Sammler und Prüfungen sind weitgehend wiederverwendbar. Warum die gepackte CWB-Fassung nicht lief, ist nur teilweise geklärt (siehe 4); auch die Programme selbst müssen unter Linux laufen (CWB: 16 Dateien mit win32/winreg/winsound, aber CWB hat schon Linux-Teile wie cwb_starten.sh). Empfehlung: drei Bauabschnitte, zuerst Tarball mit Textinstaller, dann zenity-Dialog und Splash, dann optional .deb/AppImage.
## 1. Was er heute tut
- Start `packer.py:4098`, Fenster `KIPackager` (2614), Haftungs-Splash (228). Eingabe: Projektordner/Einzeldatei, Einstieg, Name, Logo (3250ff).
- Schritte `_do_build` (3853ff): Quellen kopieren, Filter/Geheimnisprüfung (666-1190, 1624), Fremdpakete nach `pakete\` (packer_pakete.py 840ff), `starter.py` (pakete ~1030), Einführung per Gemini + edge-tts-MP3 (packer_beschreibung.py, packer_einfuehrung.py 255-420), Python-embeddable (packer_python.py 30-160), Probeläufe, Lizenz, Doku, ZIP, optional Webseiten-Ablage (packer_hochladen.py 274-320).
- Ausgabe: `NAME\` + INSTALLIEREN.bat/_install.ps1, DEINSTALLIEREN.bat/_deinstall.ps1 (packer.py 3807-3846; PACKER_AUFBAU.txt). Bewusst keine EXE (Defender).
## 2/3. Windows-spezifisch → Linux-Gegenstück (Aufwand)
- `USERPROFILE\Desktop`, `TEMP`: packer.py 78, 3858 → `Path.home()`, `tempfile` (klein). Schon beim Import KeyError: Packer startet unter Linux nicht.
- Installer PowerShell/WinForms, `.bat`: packer.py 2020-2480, 3807-3846, 934-1120 → `install.sh` plus zenity (hier vorhanden) für Ja/Nein, Haken, Ordner; Textfassung als Rückfall (gross).
- Verknüpfung `.lnk` (WScript.Shell): 2081, 2211-2222, 3732-3796 → `.desktop`-Datei, Icon PNG statt .ico (mittel).
- Startmenü `%APPDATA%\...\Start Menu`: 1052, 2216 → `~/.local/share/applications` (klein).
- Registry Uninstall HKCU: 1041, 2230 → entfällt; `uninstall.sh` (klein).
- Installort `%LOCALAPPDATA%\Programs`, `\KI-Stammtisch`: 2031-2037 → `~/.local/share/<name>`, Merker in `~/.config` (klein).
- Python-embeddable, `_pth`, `pythonw.exe`: packer_python.py 30, 109-160, 339; packer.py 3777 → Systempython3, venv oder python-build-standalone (gross, Kernentscheidung).
- `.pyd/.dll`, DLL-Anmeldung, pywin32, tkinter-Nachrüstung: pakete 25, 329-380, 984-1010; python.py 34, 167-232 → `.so`, pywin32 entfällt, PySide6-Ausdünnung (pakete 559-830) umschreiben; Pakete eher per pip beim Installieren (mittel bis gross).
- Programmerkennung `.exe/.msi`, ffmpeg.exe: packer.py 682-683, 1741ff → ELF/Skripte, ffmpeg aus Systempaket (mittel).
- `START_name.bat`: packer_python.py 303-309 → `start.sh` (klein).
- Stimme: `winmm.mciSendString` (Splash, packer.py 485-515), PowerShell MediaPlayer/SAPI (einfuehrung 531-556) → mpv/ffplay/paplay bzw. `spd-say` (mittel, Verfügbarkeit ungeprüft).
- `CREATE_NO_WINDOW`, `powershell`, `explorer`: pakete 1361, hochladen 370/419, packer.py 4083 → `xdg-open` (klein).
- Feste Pfade `C:\Users\Entwickler\Desktop\start\gemeinsam`, `C:\Program Files\Python3x`: pakete 391, beschreibung 33, packer.py 1328, 3150 → Konfiguration (klein); Gemini-Schlüssel per DPAPI braucht Linux-Ersatz (mittel).
- `winsound` (packer.py 6), `\r\n` in Skripten (3732ff) → LF, Ton über Alternative (klein).
## 4. Warum die gepackte Fassung nicht lief
- Belegt (tagebuch.md 06.09.): Verknüpfung startete `pythonw.exe starter.py`, Fehler gingen lautlos verloren; Unterordner-Einstieg (core/fenster.py) fehlte im Suchpfad; pywintypes-DLL fehlte (python.py 204-232). Laut Tagebuch alle behoben und mit Testbau geprüft.
- Offen: Ob die gepackte CWB danach tatsächlich startet, ist nirgends bestätigt. `_probelauf_einmal` setzt kein `sys.frozen` und prüft nicht den echten Startweg (offen.md).
## 5. Bewertung
- Machbar. Aufwand grob 3-5 Arbeitstage KI-Sitzungen (ungeprüfte Schätzung). Risiken: Paketsammlung ohne embeddable (Binärpakete, PySide6), Orca mit zenity ungetestet, Windows-Fassung darf nicht kaputtgehen.
- A: Packer läuft unter Linux, baut `.tar.gz` mit `install.sh`/`uninstall.sh`/`start.sh`/.desktop, Textdialog (Orca-tauglich).
- B: zenity-Installer mit Ja/Nein und Haftung zum Anhaken, Splash mit Stimme, Orca-Test, CWB als Erstprobe.
- C: optional `.deb` (dpkg-deb vorhanden) oder AppImage (Werkzeug hier nicht gefunden), Webseiten-Ablage.
## 6. Fragen an Robert
1. Soll es eine getrennte Linux-Fassung werden statt Umbau der Windows-Fassung? (+ empfohlen)
2. Genügt Zorin/Ubuntu 24.04 mit Systempython3 als Ziel? (+ empfohlen)
3. Darf der Installer pip aus dem Netz nutzen? (+ empfohlen)
4. Ist ein Textinstaller mit Ja/Nein als Zwischenstand in Abschnitt A recht? (+ empfohlen)
5. Soll die Windows-Fassung weiter gepflegt werden? (- Linux hat Vorrang)
