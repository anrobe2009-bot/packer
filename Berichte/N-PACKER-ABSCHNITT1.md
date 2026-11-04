# Packer Linux, Abschnitt 1: Tarball mit Text-Installer (04.11.)
**Nicht geprüft:** Der Installer wurde nicht mit einem Screenreader (Orca) gehört, nur der Text gelesen. Die gepackte CWB wurde nicht gestartet, weil ihre Pakete (PySide6, torch und mehr) nicht installiert wurden. Der Haftungs-Startbildschirm fehlt ganz (Platzhalter, Abschnitt 2).
Zurücknehmen: Datei `packer_linux.py` nicht mehr benutzen (Löschen ist Roberts Sache) und in `packer.py` die Weiche am Ende (Block "Weiche nach Betriebssystem") entfernen. Die Zeile `ZIEL_ORDNER` in `packer.py` wieder auf `os.environ["USERPROFILE"]` setzen. Das Original liegt in `.cwb_sicherung/abschnitt1_linux_2026-11-04/`.

## Was gebaut wurde
- `python3 packer.py PROJEKTORDNER [--einstieg DATEI] [--name NAME] [--ausgabe ORDNER] [--version V] [--logo PNG]` baut unter Linux `NAME-VERSION.tar.gz`. Ohne Argument gibt es noch kein Fenster, nur eine Hilfezeile.
- Inhalt: `app/` (Dateien nach demselben Filter und derselben Geheimnisprüfung wie unter Windows), `installieren.sh`, `start.sh`, `deinstallieren.sh`, `ANLEITUNG.txt`, optional Icon und LICENSE.
- Installer: Textausgabe "Schritt n von 6", Ja/Nein mit j/n und Eingabetaste, Vorgabe wird jedes Mal genannt, keine Farben. `--vorgaben` beantwortet alles mit der Vorgabe.
- Installiert nach `~/.local/share/<name>`, optional `.desktop`-Eintrag (mit `desktop-file-validate` geprüft), pip in eigener venv nur nach Ja. Eine vorhandene Installation wird umbenannt (`.alt-Zeitstempel`), nicht gelöscht.
- `start.sh` schreibt Fehler nach `~/.local/state/<name>/start.log` (Lehre aus dem stillen Fehler unter Windows).
- Fehler-Logging über `logging` in `packer_linux.log`.
- Windows-Teile unverändert. Einzige Änderungen in `packer.py`: `USERPROFILE` mit Rückfall auf das Home-Verzeichnis (sonst Absturz beim Import unter Linux) und die Weiche am Ende.

## Fragen aus dem Bericht, mit Empfehlung behandelt
1. Getrennte Linux-Fassung: ja, als eigenes Modul daneben.
2. Zielsystem Zorin/Ubuntu 24.04 mit Systempython3: ja.
3. pip im Installer: ja, aber nur nach ausdrücklichem Ja des Nutzers.
4. Textinstaller als Zwischenstand: ja.
5. Pflege der Windows-Fassung: nicht angefasst, nur nicht gelöscht. Entscheidung bleibt bei Robert.

## Geprüft (alles in /tmp, nicht in Roberts Home)
- Testprojekt mit Umlaut im Namen, Unterordner-Einstieg, requirements.txt: Bau, Syntaxprüfung der Skripte, Installation mit pip (echte Paketinstallation lief), Start (Arbeitsordner und Log stimmen), Neuinstallation mit Umbenennen, Menüeintrag, Abbruch mit Nein ohne Änderung, Deinstallation.
- CWB als Beispiel (nur lesend): 181 Dateien aufgenommen, 5,1 MB, `core/fenster.py` im Paket, Installation ohne pip und ohne Menüeintrag lief durch. Der CWB-Ordner wurde nicht verändert (sein Git-Status war schon vorher nicht sauber).

## Offen / Hinweise
- Die Mitnahme-Liste von CWB (z. B. `einstellungen.json` ausgelassen) stammt aus dem Windows-Filter und wurde nicht auf Linux-Besonderheiten durchgesehen.
- CWB selbst enthält Windows-Module (win32, winreg); ob es unter Linux nach der Installation startet, ist ungeprüft.
- `_probelauf_einmal`-Lücke (kein `sys.frozen`) betrifft nur den Windows-Weg, unverändert offen.
- Kein Commit, kein Push, nichts gelöscht, Testordner `/tmp/pk_test` und `/tmp/pk_cwb` liegen noch.
