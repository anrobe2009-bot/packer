# Pflichtenheft: Honigtopfen

Fassung 1.0. Dieses Heft beschreibt, was Honigtopfen leisten muss. Es beschreibt nicht, wie. Aussehen, Aufbau der Oberfläche, Texte der Bedienelemente (mit Ausnahme des Sinns des Haftungstextes), Programmstruktur, Programmiersprache und Technik wählt der Umsetzer frei. Wo das Heft einen Namen, eine Zahl oder eine Regel nennt, ist das verbindlich. Wo es schweigt, entscheidet der Umsetzer und dokumentiert die Entscheidung.

Wörter wie „muss“ und „darf nicht“ sind Pflichten. „Soll“ ist eine Pflicht, von der nur mit Begründung abgewichen werden darf. „Kann“ ist freiwillig.

---

## 1. Zweck und Zielgruppe

### 1.1 Zweck

Honigtopfen macht aus selbst geschriebenen Python-Programmen Pakete, die man installieren, herunterladen und verschenken kann. Der Beschenkte soll das Paket entpacken, einen Installer starten, ein paar Fragen beantworten und danach das Programm benutzen können. Er braucht dafür keine Programmierkenntnisse.

Das Paket muss „blank“ sein: Es enthält keine Geheimnisse (Passwörter, Schlüssel, Tokens, Zugangsdaten) und keine persönlichen Pfade des Erstellers. Honigtopfen prüft das, meldet Funde und bricht im Zweifel ab. Lieber kein Paket als eines mit fremden Daten darin.

### 1.2 Zielgruppen

- **Ersteller**: Person, die Programme schreibt (oft mit Hilfe einer KI), selbst nichts oder wenig sieht und Honigtopfen bedient. Sie bedient Honigtopfen mit Tastatur und Sprachausgabe.
- **Empfänger**: Person, die ein Paket geschenkt bekommt oder von einer Webseite lädt. Sie kennt das Programm nicht, kennt keine Kommandozeile und kann Fehlermeldungen nicht deuten. Sie ist möglicherweise ebenfalls blind oder sehbehindert.
- **Betreiber der Webseite**: Person, die dafür sorgt, dass abgelegte Pakete auf einer Webseite erscheinen. Honigtopfen liefert dafür einen festgelegten Aufbau, betreibt aber die Webseite nicht.

### 1.3 Zielsystem

Verbindlich ist Linux mit grafischer Oberfläche (getestet auf Zorin OS und Ubuntu 24.04) und Python 3.9 oder neuer. Honigtopfen muss ohne Administratorrechte laufen und darf nur in den Benutzerordner schreiben. Eine Windows-Fassung wird nicht gefordert.

### 1.4 Abgrenzung

Honigtopfen
- kompiliert nichts und erzeugt keine ausführbaren Binärdateien. Das Paket enthält den Quelltext im Klartext.
- veröffentlicht nie etwas ohne ausdrückliche Auslösung durch den Ersteller.
- enthält keine Suchfunktion für Quelltext. Ein „Code-Index“ (große Suchdatenbank über Quelltext, auch mit Vektoren oder Einbettungen) gehört ausdrücklich nicht ins Paket (siehe 2.2).
- verändert die Quelldateien des Erstellers nie. Alle Ersetzungen geschehen nur in der Kopie im Paket.

### 1.5 Begriffe

- **Quelle**: das, was gepackt werden soll. Entweder ein Projektordner oder eine Liste einzelner Python-Dateien.
- **Paket**: das Ergebnis. Archiv mit Programmdateien, Installer, Starter, Deinstaller, Anleitung.
- **Bau**: der gesamte Vorgang von der Quelle bis zum fertigen Paket.
- **Blank**: ohne Geheimnisse und ohne persönliche Pfade.
- **Fund**: Stelle, an der die Prüfung etwas Verdächtiges meldet.
- **Ziel**: wofür gebaut wird (für mich, für die Webseite, beides).
- **Vorstellung**: gesprochene Anleitung/Vorstellung zu einem Paket als Audiodatei.
- **Steckbrief**: maschinenlesbare Beschreibung des Pakets für die Webseite.
- **Freigabe**: ausdrückliche Bestätigung des Erstellers, dass ein Text gesprochen und ein Paket veröffentlicht werden darf.

---

## 2. Funktionen

Jede Funktion hat eine Kennung (F1 bis F24), auf die Abschnitt 9 verweist. Fehlerfälle nennen immer, was der Benutzer erfährt und wie der Bau endet.

### Allgemeine Regeln für alle Fehlermeldungen

- Jede Meldung ist ein vollständiger deutscher Satz oder mehrere Sätze, nennt die Ursache und, wo möglich, den nächsten Schritt.
- Meldungen enthalten nie den Wert eines Geheimnisses, nur Datei, Zeile und Art des Fundes.
- Jede Meldung erscheint als Text und, wenn der Ersteller es eingeschaltet hat, zusätzlich als Ton und per Sprachausgabe (siehe F20).
- Kein Fehler darf als Erfolg gemeldet werden. Teilerfolge werden als solche benannt („Paket gebaut, aber ohne gesprochene Vorstellung“).
- Ein unerwarteter Fehler wird im Protokoll mit Ablaufspur festgehalten (F21); dem Benutzer wird eine verständliche Kurzfassung gezeigt.

### F1 Quellen annehmen und Modus bestimmen

**Eingaben**: Ein Pfad zu einem Ordner (Projektmodus) oder ein bis beliebig viele Pfade zu Dateien (Einzelmodus).

**Regeln**
1. Genau ein Argument, das ein Ordner ist: Projektmodus. Alles andere: Einzelmodus.
2. Ein Mischen aus Ordnern und Dateien ist ungültig. Ergebnis: Fehler „Bitte entweder einen Projektordner oder einzelne Dateien angeben.“
3. Relative Pfade werden zu absoluten aufgelöst. Symbolische Verknüpfungen in der Quelle werden nicht verfolgt, wenn sie aus dem Projektordner herausführen (siehe 8.3).
4. Im Einzelmodus müssen alle Dateien existieren und lesbar sein.
5. Der Modus wird dem Benutzer vor dem Bau genannt („Modus: ganzes Projekt“ beziehungsweise „Modus: einzelne Dateien, n Stück“).

**Fehlerfälle**
- Pfad existiert nicht: „Nicht gefunden: <Pfad>.“ Bau endet mit Fehler, nichts wird angelegt.
- Ordner ist leer oder enthält nach den Ausschlussregeln (F2) keine Datei: „Im Ordner bleibt nach dem Aussortieren nichts übrig.“
- Zwei Dateien im Einzelmodus mit gleichem Dateinamen aus verschiedenen Ordnern: Fehler, weil sie im Paket auf einer Ebene landen würden. Der Benutzer erfährt beide Pfade.
- Keine Datei ist eine Python-Datei und kein Einstieg wurde angegeben: Fehler (siehe F4).

### F2 Dateiauswahl im Projektmodus (Ausschlussregeln)

Honigtopfen durchläuft den Projektordner rekursiv und nimmt jede Datei auf, die keine Ausschlussregel trifft. Jede ausgelassene Datei oder jeder ausgelassene Ordner wird mit Grund ins Protokoll geschrieben. Dem Benutzer wird nur die Anzahl genannt („412 Dateien aufgenommen, 87 ausgelassen, Gründe im Protokoll“) und auf Wunsch die Liste gezeigt.

Vergleiche von Namen sind immer unabhängig von Groß- und Kleinschreibung.

**2.1 Ordner, die nie hineinkommen** (der ganze Ordner samt Inhalt, auf jeder Ebene)
- Zwischenspeicher und Werkzeugordner: `__pycache__`, `.pytest_cache`, `.mypy_cache`, `.ruff_cache`, `.tox`, `.ipynb_checkpoints`, `htmlcov`, `__pypackages__`, `.eggs`, jeder Ordner mit Endung `.egg-info`
- Editor- und Versionsordner: `.idea`, `.vscode`, `.history`, `.git`
- Umgebungen und Bauordner: `venv`, `.venv`, `env`, `node_modules`, `build`, `dist`, `release`, `build_tmp`
- Sicherungen: `backup`, `backups`, `sicherung` sowie jeder Ordner, der selbst nach Sicherung benannt ist, wenn er in der Ausnahmeliste für Ordner steht (siehe F9)
- Hilfs- und Entwicklungsordner: `werkzeug`, `wissen`, `berichte`, `.claude` (Voreinstellung, in der Konfiguration änderbar)
- Persönliche Konfiguration des Benutzers: `.cache`, `.config`, `.local`, `.ssh`, `.gnupg`
- **Betriebsordner** (Ordner, in die das Programm zur Laufzeit schreibt): `data`, `daten`, `logs`, `log`, `protokoll`, `protokolle`, `cache`, `caches`, `temp`, `tmp`, `failed_recordings`, `aufnahmen`, `recordings`, `verlauf`, `history`, `instance`, `instanz`, `userdata`, `benutzerdaten`. Begründung: Ihr Inhalt gehört dem Benutzer, nicht dem Paket; beim Empfänger entstehen sie von selbst neu.
- **Versionsverwaltung am Inhalt erkannt**: Jeder Ordner, der eine Datei `HEAD` und einen Unterordner `objects` enthält, ist eine Versionsverwaltung, egal wie er heißt (Beispiel: eine umbenannte Kopie des Git-Ordners). Er kommt nie hinein.
- **Code-Index** (siehe 2.2).

**2.2 Code-Index**

Alles, was zu einem Index für die Suche in Quelltext gehört, kommt nicht ins Paket: Datenbanken, Vektorspeicher, Einbettungsdateien, Index-Ordner. Erkennung:
1. durch eine ausdrückliche, änderbare Liste von Ordner- und Dateinamen (Voreinstellung mindestens: Ordner mit `index`, `embeddings`, `vectorstore`, `chroma`, `faiss`, `whoosh` im Namen; Dateien mit Endung `.faiss`, `.idx`, `.index`, `.sqlite`, `.sqlite3`, `.db`),
2. durch eine Größenwarnung: Jede einzelne Datei über 50 MB wird gemeldet und nur nach Rückfrage aufgenommen (in nicht interaktiven Läufen: ausgelassen und gemeldet).
Der Benutzer erfährt im Protokoll, dass ein Code-Index erkannt und ausgelassen wurde.
Die Paketgröße selbst ist unbeschränkt; dies ist keine Größenbeschränkung, sondern Schutz vor versehentlich mitgezogenen Datenbanken.

**2.3 Dateiendungen, die nie hineinkommen**
`.pyc`, `.pyo`, `.bak`, `.orig`, `.log`, `.db`, `.db-wal`, `.db-shm`, `.spec`, `.zip`, `.tmp`, `.sqlite`, `.sqlite3`, `.session`, `.crdownload`, `.part`, `.swp`, `.sav`, `~` am Ende des Namens.
Archive im Quellordner (`.tgz`, `.tar`, `.tar.gz`, `.gz`, `.bz2`, `.xz`, `.7z`, `.rar`) bleiben draußen mit dem Grund „Archiv, Inhalt nicht prüfbar“, weil sie sich nicht auf Geheimnisse prüfen lassen.

**2.4 Endungen, die nur im Betrieb entstehen**
`.dat`, `.lock`, `.pid`, `.wav`, `.mp3`, `.ogg`, `.m4a`, `.webm`, `.cache`, `.state`, `.hist`, `.index`. Grund: „entsteht im Betrieb“. Der Ersteller kann einzelne solche Dateien über die Ausnahmeliste (F9, Art „mitnehmen“) ausdrücklich zulassen, etwa Klangdateien, die zum Programm gehören.

**2.5 Dateinamen**
- Systemdateien: `thumbs.db`, `desktop.ini`, `.gitignore`, `.ds_store`, `nohup.out`, `.python-version`
- Rotierte Protokolle und Sicherungen, die der Endungsfilter nicht erkennt: Namen, die `.log`, `.bak` oder `.orig` gefolgt von Punkt, Unterstrich oder Ende enthalten; Namen mit `.vor_`, `.alt` (am Ende oder gefolgt von `-`, `_`, `.`) oder `.sicherung`. Beispiele: `x.log.3`, `x.py.bak_vor_216`, `x.json.vor_umbau`.
- Patch- und Hilfsskripte der Entwicklung: Namen, die mit `patch_` oder `fix_` beginnen.
- Anweisungsdateien für KI-Werkzeuge: `claude.md`, `agents.md`, `gemini.md`, `codex.md`, `.cursorrules`, `.clinerules`, `.windsurfrules`, `copilot-instructions.md`, `.aider.conf.yml`. Grund: Sie beschreiben den Arbeitsplatz des Erstellers und enthalten regelmäßig persönliche Pfade.
- Begleitdateien der Projektverwaltung: Namen, die auf `_aufbau.txt`, `_sessions.txt`, `_heute.txt`, `_entwicklung.txt`, `_technik.md`, `_spec.md` enden, sowie die Namen `projektverzeichnis`, `projektverzeichnis.txt`, `aufbau.txt`, `sessions.txt`, `heute.txt`, `entwicklung.txt`, `technik.md`, `spec.md`, `todo.md`, `todo.txt`, `changelog.md`, `notizen.txt`, `notizen.md`. Grund: Entwicklungsunterlagen, nicht für Beschenkte.
- Merker: Dateien mit Endung `.flag`.

**2.6 Zugangsdaten nach dem Namen**
Folgende Dateien kommen nie hinein, unabhängig vom Inhalt:
- feste Namen: `config.json`, `settings.json`, `credentials.json`, `credential.json`, `token.json`, `tokens.json`, `secret.json`, `secrets.json`, `auth.json`, `account.json`, `accounts.json`, `konten.json`, `config.ini`, `settings.ini`, `secrets.ini`, `config.cfg`, `.env`, `.env.local`, `.env.production`, `.netrc`, `id_rsa`, `id_dsa`, `id_ecdsa`, `id_ed25519`, `apikey.txt`, `api_key.txt`, `schluessel.txt`, `passwort.txt`, `password.txt`, `passwoerter.txt`, `zugangsdaten.txt`, `client_secret.json`, `service_account.json`
- Endungen von Schlüsseldateien: `.key`, `.pem`, `.pfx`, `.p12`, `.keystore`, `.jks`, `.ppk`, `.asc`, `.gpg`, `.kdbx`
- Dateien, deren Name mit `.env` beginnt
- Namen mit den Wortteilen `schluessel`, `schlussel`, `passwor`, `kennwort`, `credential`, `zugangsdaten`, `secret`, `geheim` (in jeder Schreibweise, an jeder Stelle)
- Namen mit `token`, `apikey`, `api_key` oder `auth`, wenn die Endung `.json`, `.txt`, `.dat`, `.ini`, `.cfg` oder `.yaml` ist
- Namen mit `_config.json`, `-config.json`, `_settings.json`, `_secret`, `_token`, `_credentials`, `_zugangsdaten`, `client_secret`, `service_account`

**Ausnahme für Quelltext**: Bei Dateien mit Quelltext-Endung (`.py`, `.pyw`, `.js`, `.ts`, `.css`, `.html`, `.htm`, `.md`, `.c`, `.h`, `.cpp`, `.cs`, `.java`) entscheidet der Name allein nie. Ein Modul, das `schluessel.py` heißt, ist der Code, der Schlüssel verwaltet, und muss mitkommen. Bei diesen Dateien entscheidet nur die Inhaltsprüfung (F7). Bereits übersetzte Dateien (`.pyc`, `.pyo`) werden ebenfalls nicht nach dem Namen beurteilt; die Quelle daneben wurde schon geprüft (und Endung `.pyc` ist ohnehin ausgeschlossen).

**2.7 Eigene Einstellungen nach der Form**
Dateien mit Endung `.json`, `.ini`, `.cfg`, `.conf`, `.toml`, `.yaml`, `.yml`, deren Name (ohne Endung) eines der Wörter `marke`, `einstellung`, `settings`, `setting`, `config`, `konfig`, `prefs`, `preference`, `optionen`, `options`, `profil`, `profile` enthält, gelten als Einstellungen des Erstellers und bleiben draußen („eigene Einstellungen“). Das Programm legt sie beim Empfänger selbst neu an.

**2.8 Ausführbare Dateien**
Ausführbare Binärdateien, Installationsprogramme und Verknüpfungsdateien fremder Systeme (Endungen `.exe`, `.msi`, `.lnk`, `.com`, `.scr`) und im Quellordner gefundene ELF-Binärdateien (erkannt an den Anfangsbytes) werden in dieser Reihenfolge beurteilt:
1. Steht der Name auf der Liste der erlaubten Hilfsprogramme (Voreinstellung: `ffmpeg`, `ffprobe`; änderbar), kommt die Datei mit und wird namentlich im Protokoll gemeldet.
2. Trägt die Datei die Spur eines Bauwerkzeugs für Programme (Zeichenketten wie `PyInstaller`, `_MEIPASS`, `__nuitka`, `NUITKA_ONEFILE`, `py2exe`, `cx_Freeze`), ist sie selbst gebaut und bleibt draußen. Diese Regel schlägt die folgenden.
3. Trägt sie den Namen von Honigtopfen selbst, bleibt sie draußen.
4. Wird ihr Name in keiner Textdatei des Projekts genannt, ruft das Programm sie nie auf: draußen.
5. Sonst kommt sie mit und wird namentlich im Protokoll gemeldet.

**2.9 Einzelmodus**
Im Einzelmodus gilt dieselbe Prüfung für jeden Dateinamen. Anders als im Projektmodus wird aber nichts still ausgelassen: Trifft eine Regel auf eine ausdrücklich genannte Datei, bricht der Bau mit der Meldung ab, welche Datei aus welchem Grund nicht ins Paket darf, und fordert auf, sie aus der Liste zu nehmen.

**Fehlerfälle**
- Eine Datei ist nicht lesbar (Rechte): Sie wird als „nicht lesbar“ gemeldet; im Projektmodus ausgelassen, im Einzelmodus Abbruch.
- Dateinamen mit Zeichen, die in Archiven Probleme machen (Zeilenumbruch im Namen, führendes `-`): Abbruch mit Nennung des Namens.
- Sehr tiefe Verzeichnisbäume (über 64 Ebenen) und Namen über 255 Bytes: gemeldet und ausgelassen.

### F3 Einzeldateien als Paket

Im Einzelmodus werden die genannten Dateien flach (eine Ebene) in den Programmordner des Pakets gelegt. Eine vorhandene Lizenzdatei im Ordner der ersten Datei wird mitgenommen (siehe F13). Der Anzeigename ist der Dateiname der ersten Python-Datei ohne Endung, wenn kein Name angegeben ist.

### F4 Einstieg bestimmen

Der Einstieg ist die Python-Datei, die beim Start des Programms ausgeführt wird. Reihenfolge:
1. ausdrücklich angegebener Einstieg (relativ zum Projekt, mit Schrägstrich, auch in Unterordnern),
2. Angabe im Steckbrief des Projekts, falls das Projekt einen mitbringt (Feld „einstieg“),
3. Vermutung: bevorzugt eine Datei der obersten Ebene mit einem Block, der sie als Hauptprogramm ausweist (`if __name__ == "__main__"`), mit Namen wie `main`, `app`, `run`, `start` oder dem Projektnamen; gibt es mehrere Kandidaten, gewinnt die Datei mit Block und passendem Namen, danach die einzige Datei mit Block. Bleibt es mehrdeutig, fragt die Oberfläche; die Kommandozeile bricht ab und nennt die Kandidaten.
4. Liegt auf der obersten Ebene keine Python-Datei, wird in Unterordnern gesucht (Pfad mit Schrägstrich).

**Regeln**
- Der Einstieg muss eine existierende, in das Paket aufgenommene Datei sein. Wurde er ausgeschlossen (zum Beispiel weil sein Name nach Regel 2.5 draußen bleibt), ist das ein Fehler mit klarer Meldung.
- Der Einstieg wird nur mit Schrägstrichen gespeichert, nie mit Rückwärtsschrägstrichen.
- Der Einstieg muss sich fehlerfrei in Bytecode übersetzen lassen (Syntaxprüfung, siehe F12).
- Das Paket muss den Einstieg auch aus einem anderen Arbeitsordner heraus starten können: Der Starter setzt den Arbeitsordner auf den Programmordner und den Modulsuchpfad auf den Programmordner und den Ordner des Einstiegs.

### F5 Namen und Versionen

Honigtopfen kennt vier Namensformen:
- **Anzeigename**: frei wählbar, Umlaute, Leerzeichen und Großbuchstaben erlaubt. Voreinstellung: Name des Projektordners. Wird in Fenstern und Menüeintrag angezeigt.
- **Kurzname**: für Ordner im Benutzerverzeichnis und den Menüeintrag. Nur `a–z`, `0–9` und Bindestrich. Aus dem Anzeigenamen: Kleinbuchstaben, `ä→ae`, `ö→oe`, `ü→ue`, `ß→ss`, alle anderen Zeichenfolgen zu einem Bindestrich, Bindestriche am Rand weg. Ist das Ergebnis leer: `programm`.
- **Netzname**: Ordnername auf der Webseite, zugleich Adressbestandteil. Wie Kurzname, aber zusätzlich Unterstrich erlaubt, mehrere Bindestriche zu einem, höchstens 50 Zeichen (bei Überlänge am letzten Bindestrich kürzen, sofern dieser hinter Zeichen 25 liegt, sonst hart bei 50 abschneiden), Fallback `werkzeug`. Steht am Anfang die konfigurierte Markenkürzel gefolgt von Unterstrich oder Bindestrich und folgt danach noch Text, wird das Kürzel entfernt. Der Netzname ist per Option überschreibbar, wird dann aber denselben Regeln unterworfen.
- **Version**: Text aus Ziffern, Punkten und optional einem Zusatz (zum Beispiel `1.0`, `2.3.1`, `1.0-rc1`). Voreinstellung `1.0`. Eingaben mit Leerzeichen, Schrägstrichen oder Steuerzeichen sind ungültig.

Der Name des Archivs ist `<Kurzname>-<Version>` mit der Endung des jeweiligen Formats.

**Fehlerfälle**: Ungültige Version → Fehler, bevor irgendetwas gebaut wird. Anzeigename länger als 80 Zeichen oder mit Steuerzeichen → Fehler. Der Benutzer erfährt immer den Kurz- und Netznamen, bevor der Bau beginnt, damit er sie hören kann.

### F6 Abhängigkeiten ermitteln

Das Paket muss ohne Eingreifen des Empfängers lauffähig sein. Dazu legt Honigtopfen eine Abhängigkeitsliste (Liste von Namen aus dem Paketverzeichnis für Python-Bibliotheken, eine je Zeile) im Programmordner des Pakets an oder verwendet die des Projekts.

**Regeln**
1. Bringt das Projekt selbst eine Abhängigkeitsliste mit, gilt sie unverändert. Honigtopfen vergleicht sie mit den ermittelten Importen und nennt dem Benutzer als Hinweis, was vermutlich fehlt. Es ändert die Liste nicht.
2. Sonst werden alle Python-Dateien des Pakets (auch in Unterordnern) syntaktisch gelesen (nicht ausgeführt) und die Importe gesammelt. Dazu zählen auch Module, die nur über einen Unterprozess mit der Option „Modul ausführen“ aufgerufen werden.
3. Nicht aufgenommen werden: Module der Standardbibliothek, eigene Module des Projekts (jeder Datei- und Ordnername im Paket), relative Importe, Namen mit führendem Unterstrich, die Werkzeuge der Paketverwaltung selbst.
4. **Namenszuordnung**: Der Importname ist oft nicht der Paketname. Honigtopfen führt eine Zuordnungstabelle (mindestens: `PIL→pillow`, `cv2→opencv-python`, `bs4→beautifulsoup4`, `yaml→pyyaml`, `dotenv→python-dotenv`, `serial→pyserial`, `dateutil→python-dateutil`, `sklearn→scikit-learn`, `fitz→pymupdf`, `docx→python-docx`, `pptx→python-pptx`, `OpenGL→PyOpenGL`, `speech_recognition→SpeechRecognition`, `sentence_transformers→sentence-transformers`, `google→google-genai`, `genai→google-genai`, `Crypto→pycryptodome`, `usb→pyusb`, `gi→PyGObject`, `edge_tts→edge-tts`). Die Tabelle ist erweiterbar durch die Konfiguration.
5. Ein Importname, der weder in der Tabelle steht noch auf dem Baurechner als installiertes Paket bekannt ist, wird nicht in die Liste übernommen, weil dort ein fremdes Paket gleichen Namens liegen könnte. Er wird dem Benutzer gemeldet („Nicht aufgenommen: modelle“) und in einem Kommentar der erzeugten Liste vermerkt.
6. **Zusatzliste**: Der Ersteller kann eine Datei mit zusätzlichen Paketnamen angeben. Sie wird nur im Paket an die Abhängigkeitsliste angehängt, nie im Projekt, und mit Herkunft kommentiert.
7. Wird `tkinter` gebraucht, setzt Honigtopfen im Manifest eine Markierung; der Installer prüft dann, ob das Modul auf dem Zielrechner vorhanden ist, und gibt sonst eine Warnung mit dem Befehl zum Nachinstallieren aus (kein Abbruch).
8. Die Abhängigkeiten werden vor dem Bau nicht installiert. Honigtopfen installiert nichts auf dem Baurechner.
9. Ist die Abhängigkeitsliste leer, sagt das Protokoll „Keine Zusatzpakete nötig“, und der Installer stellt die entsprechende Frage nicht.

**Fehlerfälle**: Python-Datei mit Syntaxfehler: Die Import-Analyse überspringt sie und meldet es; zusätzlich schlägt später die Prüfung F12 an. Importanalyse wirft unerwartet: wird ins Protokoll geschrieben, der Bau läuft mit der Liste des Projekts oder ohne Liste weiter und meldet das.

### F7 Geheimnis- und Pfadprüfung

Ausführlich in Abschnitt 5. Kurzfassung: Vor dem Bau werden alle aufgenommenen Textdateien auf Geheimnisse und persönliche Pfade durchsucht, nach dem Bau noch einmal das fertige Archiv („Endkontrolle“). Funde von Geheimnissen brechen immer ab. Funde persönlicher Pfade brechen ab oder werden neutralisiert (F8).

### F8 Pfade neutralisieren

**Zweck**: Persönliche Pfade im Paket sollen den Benutzernamen des Erstellers nicht verraten.

**Regeln**
1. Aktiv ist das Neutralisieren, wenn der Ersteller es ausdrücklich wählt oder wenn das Ziel „Webseite“ oder „beides“ ist (Voreinstellung dann eingeschaltet). Bei „nur für mich“ ist es aus, es sei denn, der Ersteller schaltet es ein. Der Ersteller kann es bei jedem Ziel ausdrücklich ausschalten („Pfade behalten“); dann bricht der Bau bei Fund ab.
2. Ersetzt wird nur der Benutzername im Pfad durch das Wort `benutzer`, der Rest des Pfads bleibt lesbar. Beispiel: `/home/anna/projekte` wird zu `/home/benutzer/projekte`.
3. Bereits allgemeine Namen werden nie ersetzt (Liste in 5.4).
4. Geheimnisse werden nie ersetzt, nur gemeldet, weil sich ein Schlüsselwert aus einer Programmzeile nicht gefahrlos herausschneiden lässt.
5. Es wird nur in den Kopien im Paket ersetzt. Die Originaldateien bleiben bit-genau unverändert. Dateirechte der Kopie bleiben die der Originale.
6. Datei für Datei wird gemeldet: „Pfade neutralisiert in <Datei>: n Stelle(n).“ Zeichenkodierung und Zeilenenden der Datei bleiben erhalten; eine Datei, die sich nicht fehlerfrei als UTF-8 lesen lässt, wird nicht verändert, sondern als Fund behandelt.
7. Nach dem Ersetzen wird die Datei erneut geprüft; bleibt ein Fund, bricht der Bau ab.
8. Python-Dateien müssen nach dem Ersetzen weiterhin syntaktisch gültig sein (F12).

### F9 Ausnahmeliste für bekannte Fehlalarme

Der Ersteller kann einzelne Funde als bekannten Fehlalarm erklären.

**Eintrag** (alle Felder Pflicht): Projektname, Datei (relativ zum Projekt), Zeilennummer, Hash der Zeile, Art des Fundes, Begründung (Freitext, nicht leer), Datum und Urheber des Eintrags.

**Regeln**
1. Ein Eintrag gilt für genau eine Zeile einer Datei in einem Projekt (Projektname ohne Beachtung der Groß-/Kleinschreibung) und nur, solange der Hash der Zeile übereinstimmt. Der Hash ist SHA-256 über die an den Rändern von Leerraum befreite Zeile in UTF-8. Ändert sich die Zeile, endet die Ausnahme von selbst.
2. Jede angewandte Ausnahme wird beim Bau namentlich gemeldet, mit Datei, Zeile, Art und Begründung, und im Protokoll festgehalten. Es gibt keine stille Ausnahme.
3. Honigtopfen darf einen Eintrag nur auf ausdrücklichen Befehl anlegen („Fund als Fehlalarm eintragen“) und nie automatisch. Ein Befehl dazu zeigt die Zeile ohne Wert und fragt nach Begründung und Bestätigung.
4. Die Liste ist eine Textdatei (JSON). Beim Lesen: Fehlt sie, gilt „keine Ausnahmen“. Ist sie unlesbar oder beschädigt, gilt ebenfalls „keine Ausnahmen“, es wird ein Fehler ins Protokoll geschrieben und der Benutzer erhält eine Warnung („Ausnahmeliste unlesbar, es gelten keine Ausnahmen“). Schreiben der Liste geschieht atomar (8.5).
5. Die Liste selbst darf nie ins Paket gelangen.
6. Es gibt keine Pauschal-Ausnahmen (keine Platzhalter für Dateien, keine Ausnahme für ganze Dateien oder Ordner) für Geheimnisfunde. Für Ausschlussregeln (F2) gibt es Ausnahmen der Art „mitnehmen“ und „auslassen“ je Projekt und Datei oder Ordner mit Begründung.

### F10 Zielwahl

Es gibt genau drei Ziele:
1. **Nur für mich**: Das Paket wird gebaut und auf diesem Rechner installiert, mit Menüeintrag und zusätzlicher Verknüpfung auf dem Schreibtisch. Es entsteht keine Webseiten-Ablage.
2. **Nur für die Webseite**: Das Paket wird gebaut und im Webseiten-Aufbau abgelegt (F15). Es wird nicht installiert.
3. **Beides**.

**Regeln**
1. Es gibt keine Voreinstellung, die ohne Zutun des Erstellers gilt. Die Wahl muss ausdrücklich getroffen werden: per Auswahlfenster mit drei Optionen, im Terminal per Zahleneingabe oder per Aufrufoption. Ohne Wahl (Abbrechen, Fenster geschlossen, Eingabe ungültig, keine Terminal-Eingabe möglich) wird nichts gebaut. Meldung: „Keine Wahl getroffen. Es wurde nichts gebaut.“ Rückgabewert: 2 (siehe F20).
2. Im Auswahlfenster steht keine Option vorausgewählt, die den Bau auslöst, ohne dass der Benutzer aktiv bestätigt. Eine vorgewählte Option ist erlaubt, wenn der Bestätigen-Knopf ausdrücklich beschriftet ist.
3. Das gewählte Ziel steuert: Pfadneutralisierung (F8), Webseiten-Ablage (F15), Vorstellung (F17), Installation für mich (F14).
4. Das Ziel wird vor dem Bau wiederholt: „Gebaut wird für: Webseite und für mich.“

### F11 Paket bauen

**Ablauf**
1. Neuer, nur für den Bau bestimmter Arbeitsordner im Temp-Bereich des Benutzers (nicht auf dem Schreibtisch, nicht im Projektordner). Er wird nach dem Bau immer vollständig gelöscht, auch bei einem Abbruch oder Fehler.
2. Programmdateien in einen Unterordner des Pakets kopieren (Verzeichnisstruktur und Dateirechte bleiben, Änderungszeiten bleiben).
3. Abhängigkeitsliste erzeugen oder übernehmen (F6).
4. Installer, Starter, Deinstaller, Anleitung (Textdatei) und Manifest erzeugen (F13).
5. Logo-Datei (PNG) kopieren, falls angegeben. Nicht vorhandenes Logo → Fehler vor dem Bau. Ein Logo ohne PNG-Kopf wird abgelehnt.
6. Lizenzdatei kopieren, falls im Quellordner vorhanden (im Einzelmodus: im Ordner der ersten Datei). Fehlt sie, wird vor dem Bau gewarnt („Keine Lizenzdatei gefunden, das Paket wird ohne Lizenz verteilt“); ist das Ziel Webseite oder beides, muss der Ersteller diese Warnung ausdrücklich bestätigen oder per Option überstimmen.
7. Syntaxprüfung aller Python-Dateien im Paket (F12).
8. Manifest mit Prüfsummen schreiben (4.2).
9. Archiv im Format **tar.gz** schreiben. Der oberste Ordner im Archiv heißt `<Kurzname>-<Version>`. Alle Einträge haben Besitzer und Gruppe `root` mit Kennung 0 (damit das Paket nichts über den Ersteller verrät) und feste, ordentliche Rechte: Ordner 755, ausführbare Dateien 755, sonstige Dateien 644. Änderungszeit: die der Quelldatei.
10. Endkontrolle im Archiv (F12). Besteht sie nicht, wird das Archiv gelöscht.
11. Nur für das Ziel Webseite: zusätzlich ein **ZIP** gleichen Inhalts, bei dem Ausführungsrechte erhalten bleiben (damit der Installer nach dem Entpacken ausführbar ist). Auch auf das ZIP läuft die Endkontrolle.
12. Prüfsummen-Datei für jedes Archiv schreiben (4.3).

**Regeln**
- Das Archiv wird zuerst unter einem vorläufigen Namen geschrieben und erst nach bestandener Endkontrolle atomar an den endgültigen Ort bewegt.
- Existiert das Zielarchiv im Ausgabeordner schon, wird nie stillschweigend überschrieben. Oberfläche: Rückfrage („Das Archiv gibt es schon. Ersetzen? Ja/Nein“). Kommandozeile: Abbruch, außer es ist eine Option „ersetzen“ angegeben.
- Das Ausgabeverzeichnis wird angelegt, wenn es fehlt; scheitert das, Fehler mit Pfad.
- Der Bau muss auch bei einer Quelle von mehreren tausend Dateien und mehreren Gigabyte durchlaufen. Fortschritt wird gemeldet (mindestens bei jedem der oben genannten Schritte).
- Alle Fortschrittsmeldungen laufen durch dieselbe Meldefunktion und erscheinen in Oberfläche, Terminal und Protokoll.

**Fehlerfälle**
- Zu wenig Platz im Temp-Bereich oder am Ziel: Meldung mit Nennung des benötigten und freien Platzes; der Arbeitsordner wird gelöscht.
- Abbruch durch den Benutzer (Strg+C, Schließen, „Abbrechen“-Knopf): Der Bau endet kontrolliert, Arbeitsordner und halbe Archive werden gelöscht, nichts liegt halb fertig herum.

### F12 Endkontrolle und Prüfungen

1. **Syntaxprüfung**: Jede Python-Datei im fertigen Paket muss sich in Bytecode übersetzen lassen. Scheitert eine, wird das Paket nicht ausgeliefert, und die Meldung nennt die Dateien (höchstens 15, dann „und n weitere“). Gibt es ein Byte-Order-Mark mitten in der Datei, nennt die Meldung die Stelle. Ein Byte-Order-Mark am Dateianfang ist erlaubt.
2. **Inhaltsprüfung im fertigen Archiv**: Das Archiv wird wieder gelesen (nicht der Arbeitsordner!) und jede Datei im Programmordner erneut auf Geheimnisse und persönliche Pfade geprüft. Ausnahmen aus F9 gelten auch hier. Jeder Fund → Archiv wird gelöscht, Abbruch mit Liste der Funde.
3. **Strukturprüfung**: Das Archiv wird in einem frischen Temp-Ordner entpackt und geprüft: Manifest vorhanden und gültig, alle Prüfsummen stimmen, kein Eintrag mit absolutem Pfad oder `..`, keine Verknüpfung nach außen, Installer/Starter/Deinstaller vorhanden und ausführbar, Einstieg vorhanden.
4. **Probelauf**: Der Installer wird im Testmodus (ohne Fenster, mit Vorgaben, mit umgelenktem Benutzerordner in einem Temp-Ordner) gegen das entpackte Paket ausgeführt; danach wird der Starter mit einer harmlosen Prüfoption oder per Import-Probe aufgerufen, der Deinstaller ausgeführt und festgestellt, dass nichts zurückbleibt. Der Probelauf darf den echten Benutzerordner nicht berühren und braucht kein Netz (Zusatzpakete werden beim Probelauf nicht geladen; der Probelauf prüft dann nur das Vorhandensein der Abhängigkeitsliste). Der Probelauf kann der Ersteller abschalten (Option), die Abschaltung wird gemeldet.
5. Erst nach bestandenen Prüfungen 1 bis 4 wird das Paket freigegeben (abgelegt, installiert, veröffentlicht). Fällt es durch, wird das Archiv gelöscht, und der Benutzer erfährt den Grund.

### F13 Installer, Starter, Deinstaller, Anleitung im Paket erzeugen

Siehe Abschnitt 6 für Verhalten. Zur Erzeugung gelten:
- Werte wie Namen, Pfade und Versionen werden so eingesetzt, dass sie kein Skript aufbrechen können (Anführungszeichen, Dollarzeichen, Zeilenumbrüche, Backticks, Semikolons im Anzeigenamen dürfen nichts ausführen oder verschieben). Testbar durch einen Anzeigenamen wie `Mein "Test" $(echo x); \`y\``.
- Installer, Starter und Deinstaller sind lesbare Textskripte, nicht ausführbare Binärdateien.
- Der Installer enthält keine Verweise auf Pfade des Erstellers.
- Die Anleitung (Textdatei, Deutsch) erklärt in einfachen Sätzen: Voraussetzungen, Entpacken (ZIP und tar.gz), Installer starten, was im Fenster passiert, wohin installiert wird, Starten, Deinstallieren, wo Fehlermeldungen stehen, den Satz „Die Nutzung erfolgt auf eigene Gefahr, ohne Gewährleistung“.

### F14 Installation „für mich“ und Verknüpfung beim Bau

Bei den Zielen „nur für mich“ und „beides“ installiert Honigtopfen das gebaute Paket als letzten Schritt auf dem eigenen Rechner.

**Regeln**
1. Der Weg ist derselbe wie beim Empfänger (derselbe Installer), nur ohne Fragen: alle Fragen mit der Vorgabe „Ja“ (Zusatzpakete, Menüeintrag, Schreibtisch-Verknüpfung). Das Haftungsfenster entfällt, weil der Ersteller sein eigenes Programm installiert. Das wird ausdrücklich gesagt: „Eigene Installation: Der Haftungsausschluss entfällt.“ Der Probelauf (F12.4) verzichtet nicht auf das Fenster-Haftungsverhalten, das im Test eigens abgedeckt wird (A-Kriterien in Abschnitt 9).
2. Es entsteht **eine echte, startbare Verknüpfung** auf dem Schreibtisch des aktuellen Benutzers und ein Eintrag im Anwendungsmenü. „Echt und startbar“ heißt: Die Verknüpfungsdatei hat ein gültiges Format für Desktop-Einträge (Typ Anwendung, Name, Startbefehl mit Anführungszeichen für Pfade mit Leerzeichen und verdoppelten Prozentzeichen, Arbeitsordner, Symbol falls vorhanden, kein Terminal), ist als ausführbar markiert und, soweit der Dateimanager es kennt, als vertrauenswürdig gekennzeichnet. Ein Test startet den dort eingetragenen Befehl und stellt fest, dass der Einstieg läuft.
3. Der Schreibtischordner wird so bestimmt: zuerst die Abfrage des Systems nach dem Schreibtischordner des Benutzers, dann (falls das den Benutzerordner selbst liefert oder fehlschlägt) ein Ordner namens `Schreibtisch` oder `Desktop` im Benutzerordner, falls einer vorhanden ist. Gibt es keinen, wird keine Verknüpfung angelegt, und der Benutzer erfährt das („Kein Schreibtisch-Ordner gefunden, Verknüpfung nicht angelegt.“). Das ist ein Hinweis, kein Fehler.
4. Der Pfad des Schreibtischs ist für Tests über eine Umgebungsvariable oder Option überschreibbar (siehe F19).
5. Alle angelegten Verknüpfungen werden im Installationsregister (4.4) vermerkt.
6. Die Meldung am Ende nennt Installationsordner, Verknüpfungen und Startbefehl.
7. Schlägt die Installation fehl, ist der Gesamtbau trotzdem „gebaut, Installation fehlgeschlagen“: Archiv bleibt erhalten, die Meldung nennt Ursache, Rückgabewert 1.

### F15 Ablage für die Webseite

**Aufbau je Paket** (unter dem konfigurierten Ablageordner, Unterordner = Netzname):
- ein Unterordner für das Paket mit genau einer ZIP-Datei `<Netzname>.zip`,
- ein Unterordner für Audio mit höchstens einer Vorstellungs-Audiodatei (nur, wenn freigegeben, F17),
- genau eine Steckbrief-Datei (JSON, 4.5).

Die Namen der Unterordner und der Steckbrief-Datei sind frei wählbar, müssen aber in der Konfiguration stehen, dokumentiert sein und von den Prüfungen benutzt werden. Die Webseite (oder im Test ein Lesewerkzeug) findet die erste ZIP und die erste Audiodatei rekursiv im Paketordner; deshalb darf je Ordner nur ein Werkzeug liegen.

**Regeln**
1. Existiert der Ordner `<Ablage>/<Netzname>` schon, wird nichts überschrieben, nichts gelöscht: Abbruch mit Meldung „Der Ordner gibt es schon. Vorhandene Pakete werden nie überschrieben.“ Ausnahme: Option „ersetzen“, und nur dann, wenn der vorhandene Ordner einen Steckbrief hat, der ihn als Paket von Honigtopfen ausweist (Feld „erzeugt_von“, 4.5) und dieselbe Plattform trägt. Dann werden genau die drei bekannten Teile (ZIP, Steckbrief, Audio) erneuert, jeweils atomar, und zusätzliche fremde Dateien im Ordner bleiben unberührt. Es wird nie ein Ordner gelöscht. Ein fremder Ordner → Abbruch.
2. Der Ablageordner muss existieren. Fehlt er, oder ist er nicht konfiguriert, ist das ein Fehler, und der Benutzer erfährt, wo das einzustellen ist („In den Einstellungen fehlt der Ordner der Webseite.“). Ist gar keine Webseite konfiguriert, bietet die Oberfläche die Ziele „Webseite“ und „beides“ nicht an.
3. Geschrieben wird erst, wenn Bau, Endkontrolle und Prüfung bestanden sind. Jede Datei zuerst unter vorläufigem Namen, dann atomar umbenannt.
4. In den Ablageordner gelangt nie der Entwurfstext der Vorstellung (siehe F17), nie das tar.gz, nie das Protokoll.
5. Die Webseite ist das gefährlichste Ziel: Hier gilt die strengste Prüfung. Persönliche Pfade werden neutralisiert (F8), Geheimnisse brechen ab, die Endkontrolle läuft auch auf der abgelegten ZIP (Stichprobe: ZIP wird nach dem Ablegen noch einmal geöffnet und erneut geprüft; Fund → die abgelegte ZIP wird zurückgenommen, also wieder entfernt, soweit sie von diesem Lauf stammt).
6. Das Abschlussprotokoll nennt: Ordner, Größe in Megabyte (auf ganze Zahlen gerundet), ob mit oder ohne Vorstellung, und den Satz „Nichts hochgeladen.“, solange nicht F18 ausgelöst wurde.

### F16 Beschreibung per KI

Eine KI erzeugt aus dem Projekt eine kurze Beschreibung, die als Kurztext und Langtext in den Steckbrief geht und als Grundlage für den Vorstellungstext dient.

**Eingabe an die KI** (nur dieses, nichts sonst): Der Name des Programms; die Dateiliste (höchstens 120 Namen, nur ohne die Ordner aus 2.1); die Namen der importierten fremden Module (höchstens 30); je Datei die öffentlichen Funktions- und Klassennamen (höchstens 25) und die ersten 30 Zeilen; höchstens 40 Python-Dateien (Startdatei zuerst), höchstens 3500 Zeichen je Datei und 24000 Zeichen insgesamt; eine vorhandene Beschreibung (ein vom Ersteller geschriebener Einführungstext, ein Lies-mich, eine Anleitung; höchstens 4000 Zeichen). Es werden nie ganze Dateien gesendet.

**Sicherheitsregel**: Vor dem Senden wird die Eingabe mit derselben Geheimnis- und Pfadprüfung (Abschnitt 5) geprüft. Enthält sie einen Fund, wird die Anfrage nicht gesendet; der Bau läuft ohne KI-Beschreibung weiter und meldet das. Persönliche Pfade werden vor dem Senden neutralisiert. Zeichenfolgen, die wie ein Geheimnis aussehen, werden nie gesendet.

**Anbieter**: Die KI ist austauschbar. Es gibt eine feste Schnittstelle „Text-Anfrage hinein, Text-Antwort heraus“ und mindestens zwei Umsetzungen:
- eine **Attrappe**, die ohne Netz und ohne Schlüssel eine feste, vorhersagbare Antwort liefert (im Test Pflicht); sie kann so eingestellt werden, dass sie Fehler (keine Antwort, abgeschnittene Antwort, zu kurze Antwort, Zeitüberschreitung) vortäuscht;
- ein **Netzanbieter** nach Konfiguration (Adresse, Modell, Schlüssel-Quelle, Zeitgrenze 90 Sekunden).
Der Schlüssel kommt aus einer Umgebungsvariable oder einer vom Benutzer geschützten Datei außerhalb des Projekts (Rechte nur für den Benutzer). Er steht nie im Projektordner, nie in der Honigtopfen-Konfiguration, nie im Protokoll und nie in einem Paket.

**Auftrag an die KI** (Sinn, Wortlaut frei): Das Programm für Menschen beschreiben, die es geschenkt bekommen und noch nie davon gehört haben; der Text wird vorgelesen; Deutsch mit echten Umlauten; drei bis fünf Sätze, höchstens 700 Zeichen; zuerst was es tut und wofür man es braucht, dann für wen, dann höchstens ein Satz zur Bedienung; keine Aufzählungen, Überschriften, Sternchen, Rauten, keine Fachbegriffe aus dem Quelltext (kein Modul-, Funktions-, Dateiname); nicht sagen, dass etwas installiert wurde oder startet; keine Tastenkürzel; nichts erfinden; nur den Text ausgeben. Gibt es schon einen Einführungstext, soll die KI ihn prüfen und unverändert zurückgeben, wenn er richtig und verständlich ist, sonst neu schreiben.

**Auswertung der Antwort**
1. Eine Antwort gilt nur bei regulärem Ende. Abgebrochene Antworten (Längengrenze erreicht, Sicherheitsfilter) sind unbrauchbar.
2. Säubern: Sternchen, Rauten und Hochkommas der Auszeichnung entfernen, Listenstriche am Zeilenanfang entfernen, Zeilenumbrüche zu Leerzeichen. Ist der Text länger als 900 Zeichen, am letzten Satzende vor Zeichen 900 kürzen, sofern dieses hinter Zeichen 200 liegt.
3. Ist der gesäuberte Text kürzer als 80 Zeichen, ist er unbrauchbar.
4. Bei jedem Fehler (kein Anbieter, kein Schlüssel, kein Netz, Zeitüberschreitung, HTTP-Fehler, unbrauchbare Antwort) läuft der Bau mit dem **Rückfall** weiter: Beschreibung aus Dateien. Reihenfolge des Rückfalls: Angabe des Erstellers (Option), Feld im Steckbrief des Projekts, Einführungstext des Projekts, erster Absatz (mindestens 40 Zeichen, höchstens 420 Zeichen, an Wortgrenze gekürzt) einer Lies-mich-Datei, Anfang der Modulbeschreibung (Docstring) der Startdatei (höchstens 300 Zeichen). Ein Bau bricht wegen der KI nie ab.
5. Der Benutzer erfährt, woher die Beschreibung stammt („von der KI geschrieben, 412 Zeichen“, „aus der Lies-mich-Datei übernommen“).
6. Die erzeugte Beschreibung wird dem Ersteller zur Prüfung gezeigt; erst bei Freigabe wird sie in den Steckbrief geschrieben (Oberfläche: Dialog mit Text und Knöpfen „Übernehmen“, „Ändern“, „Verwerfen“; Kommandozeile: Option für sofortige Übernahme, sonst wird nur der Entwurf neben das Archiv geschrieben). Optional darf die Beschreibung als Datei im Projektordner abgelegt werden, aber nur auf ausdrücklichen Wunsch und nur mit Sicherung der vorhandenen Datei (Endung `.bak`).

**Fehlerfälle**: Antwort in falscher Sprache → als unbrauchbar behandeln, wenn sie mehr als die Hälfte aus Wörtern besteht, die nicht Deutsch sind (einfache Prüfung genügt, etwa auf häufige Wörter wie „der“, „die“, „und“). Antwort mit Anführungszeichen drumherum: Zeichen entfernen.

### F17 Gesprochene Vorstellung

**Zweck**: Zu jedem Paket auf der Webseite gehört eine gesprochene Vorstellung/Anleitung (Audiodatei, Format MP3), die ein blinder Besucher vor dem Herunterladen hören kann.

**Stimme**: Voreinstellung Edge TTS, Stimme `de-DE-KatjaNeural` (Katja). Je Programm änderbar über ein Feld im Steckbrief des Projekts („stimme“) oder per Option. Die Stimmenerzeugung ist eine austauschbare Schnittstelle (Text hinein, Audiodatei heraus); im Test gibt es eine Attrappe, die eine gültige kleine Audiodatei erzeugt, und eine, die Fehler vortäuscht.

**Ablauf**
1. **Entwurf**: Honigtopfen schreibt einen Vorstellungstext und legt ihn als Textdatei neben das Archiv im Ausgabeordner (nie in den Webseiten-Ordner, nie ins Paket). Dem Ersteller wird der Text gezeigt (Oberfläche: Dialog; Terminal: Ausgabe) und die Wortzahl genannt.
2. **Freigabe**: Gesprochen wird erst, wenn der Ersteller den Text freigegeben hat: Oberfläche „Freigeben“; Kommandozeile Option „Entwurf freigeben“ oder Angabe einer Textdatei mit dem endgültigen Text (die Angabe gilt als Freigabe). Ohne Freigabe: Meldung „Gesprochen wird erst nach Freigabe des Textes.“, das Paket entsteht trotzdem ohne Audiodatei.
3. **Sprechen**: Der freigegebene Text wird zu einer MP3 gesprochen und im Audio-Unterordner des Webseiten-Paketes abgelegt (festgelegter Dateiname, einmal in der Konfiguration, zum Beispiel `vorstellung`). Fertige Vorstellung als MP3 kann alternativ angegeben werden: Sie wird geprüft (Datei existiert, ist größer als 2000 Bytes, hat MP3-Kopf) und kopiert.
4. **Prüfung der Datei**: Eine erzeugte Datei unter 2000 Bytes gilt als unbrauchbar und wird gelöscht, Meldung „Stimme erzeugt, aber die Datei ist unbrauchbar.“
5. **Fehlschlag** (Stimmenpaket fehlt, kein Netz, Zeitüberschreitung): Es wird nur gemeldet („Keine gesprochene Vorstellung erzeugt“ plus Ursache), es wird nie etwas erfunden und keine Ersatzdatei (Platzhalter, Stille, Systemstimme) abgelegt. Das Paket liegt dann ohne Audio bereit. Die Gesamtmeldung sagt „ohne gesprochene Vorstellung“.
6. **Vorbereitung des Textes** vor dem Sprechen: Markdown-Zeichen, Sternchen, Rauten, Backticks, Anführungs- und Klammerbefehle entfernen; Bindestriche zu Leerzeichen; Zeilenumbrüche zu Leerzeichen; mehrfache Leerzeichen zu einem; Dateinamen werden so geschrieben, dass sie sich hören lassen („install Punkt S H“), nie als Buchstabenkette mit Sonderzeichen. Echte Umlaute bleiben.

**Inhalt des Entwurfs** (Richtwert eine Minute, 100 bis 180 Wörter, Obergrenze 220 Wörter; der Entwurf nennt die Wortzahl):
1. Begrüßung mit Namen des Programms und Herkunft (Marke aus der Konfiguration).
2. Beschreibung des Programms (Ergebnis von F16 oder dessen Rückfall; bei leerer Beschreibung entfällt der Absatz).
3. Hinweis: kostenlos; Fassung; Plattform (Linux).
4. Einrichtung: ZIP entpacken; den Installer starten; ein Fenster führt durch die Installation; zuerst erscheint der Haftungsausschluss, den man ausdrücklich bestätigt; danach Frage, ob installiert werden soll; auf Wunsch Menüeintrag und Schreibtisch-Verknüpfung.
5. Hinweis: Es wird nur im Benutzerordner eingerichtet, keine Systemdateien werden verändert; Nutzung auf eigene Gefahr, ohne Gewährleistung; Schlusssatz.
Nicht enthalten sein dürfen: Aussagen, das Programm sei schon installiert oder starte jetzt; Tastenkürzel; Hinweise auf Quelltext; Aussagen über Virenwarnungen; Aussagen über ein Zertifikat; Namen von Dateien, Modulen und Funktionen der Quelle; Pfade; der Name des Erstellers, sofern er nicht als Autor in der Konfiguration steht.

**Weitere Regeln**
- Die gesprochene Vorstellung darf nie im Paketarchiv selbst liegen.
- Ändert sich der freigegebene Text oder die Stimme, wird die Audiodatei neu erzeugt (atomar ersetzen, die alte erst nach Erfolg).
- Wortzahl und geschätzte Dauer (Faustregel 150 Wörter je Minute) werden dem Ersteller genannt; über 220 Wörter wird gewarnt („Vorstellung ist lang“), blockiert aber nicht.
- Auch der Installer des Pakets spricht nicht selbst; er verlässt sich auf die Sprachausgabe des Screenreaders und auf klare Texte.

### F18 Veröffentlichen (Hochladen)

Über die Ablage hinaus (F15) kann Honigtopfen ein abgelegtes Paket zu einem konfigurierbaren Ziel übertragen.

**Ziel**: Austauschbar über eine Schnittstelle „Übertragen(Quellordner, Netzname)“ mit mindestens folgenden Umsetzungen:
- **Lokaler Ordner**: kopiert den Aufbau aus F15 in einen anderen Ordner (im Test pflicht).
- **Attrappe**: überträgt nichts, protokolliert jeden Aufruf (Ziel, Dateiliste, Größen) und kann Fehler vortäuschen (Zeitüberschreitung, Verbindung abgebrochen, abgelehnt, halber Upload).
- **Netzziel** (kann): Übertragung über ein Netzprotokoll nach Konfiguration, Zugangsdaten nur aus Umgebung oder geschützter Datei außerhalb des Projekts.

**Regeln**
1. Hochgeladen wird nur auf ausdrücklichen Befehl („Jetzt veröffentlichen“) mit Bestätigungsabfrage, die das Ziel und die Dateiliste nennt. Es gibt keinen Automatismus nach dem Bau, keinen Zeitplan. Freigabe zählt nur für diesen einen Lauf.
2. Vor jeder Übertragung läuft die Prüfung aus Abschnitt 5 noch einmal über genau die Dateien, die übertragen werden (also das Archiv-Innere der ZIP und den Steckbrief). Ein Fund verhindert die Übertragung vollständig.
3. Übertragen wird nur Inhalt aus dem Webseiten-Aufbau (F15). Nichts anderes darf das Ziel erreichen (kein Entwurfstext, kein Protokoll, kein tar.gz, keine Konfiguration).
4. Die Übertragung ist so gebaut, dass am Ziel nie ein halbes Paket sichtbar ist: erst unter vorläufigem Namen oder in einen Zwischenordner, danach umbenennen; bei Fehler wird der Zwischenstand am Ziel entfernt, soweit er von diesem Lauf stammt. Schlägt das Aufräumen fehl, nennt die Meldung den Rest einzeln.
5. Ein bereits vorhandenes Paket am Ziel wird nie ohne Rückfrage ersetzt; die Rückfrage nennt Größe und Datum des Vorhandenen.
6. Nach der Übertragung wird nachgeprüft: Dateien am Ziel vorhanden, Größe und Prüfsumme gleich. Erst dann Erfolgsmeldung. Stimmt etwas nicht, wird das als Fehler gemeldet, nie als Erfolg.
7. Das Ergebnis lautet immer: erfolgreich, teilweise (was fehlt) oder fehlgeschlagen (warum).
8. Ist kein Ziel konfiguriert, ist die Funktion nicht verfügbar, und die Oberfläche zeigt sie nicht an.

### F19 Starter für Honigtopfen selbst

Honigtopfen kann auf Wunsch eine Verknüpfung (Starter) für sich selbst auf dem Schreibtisch des Benutzers anlegen.

**Regeln**
1. Auslösung: eigener Menüpunkt/Knopf und Aufrufoption („Starter anlegen“). Es wird nie ungefragt angelegt.
2. Zielordner: der Schreibtisch des Benutzers (Bestimmung wie in F14.3); für Tests per Option oder Umgebungsvariable auf einen beliebigen Ordner umlenkbar. Ist der Zielordner nicht vorhanden oder nicht beschreibbar, Fehler mit Pfad.
3. Inhalt: gültige Desktop-Datei (siehe F14.2), Name „Honigtopfen“, Startbefehl auf das tatsächlich laufende Programm (absoluter Pfad, Interpreter eingeschlossen, damit der Starter auch aus einem anderen Arbeitsordner funktioniert), Symbol falls vorhanden, ausführbar markiert, vertrauenswürdig gekennzeichnet soweit möglich.
4. Existiert die Datei schon: Rückfrage vor dem Überschreiben (Oberfläche) oder Abbruch ohne Option „ersetzen“ (Kommandozeile). Schreiben atomar.
5. Der Starter wird im Register von Honigtopfen vermerkt, damit eine spätere Entfernung („Starter entfernen“) genau diese Datei findet und nichts anderes löscht. Die Entfernung löscht nur, wenn die Datei noch auf dieses Programm zeigt.
6. Beim **Bau** wird zusätzlich eine echte, startbare Verknüpfung für das gebaute Programm erzeugt (F14). Beides ist zu testen: der Starter von Honigtopfen selbst und die Verknüpfung des gebauten Programms.

### F20 Bedienung von Honigtopfen

Honigtopfen hat zwei gleichwertige Zugänge zu denselben Funktionen: ein Fenster und eine Kommandozeile.

**Kommandozeile** (Optionen sinngemäß; Namen frei, aber dokumentiert und über eine Hilfe-Option abrufbar):
- Quellen (Ordner oder Dateien), Einstieg, Anzeigename, Netzname, Ausgabeordner, Version, Logo, Kurztext, Beschreibung, Steckbrief des Projekts als Quelle (nur lesen), Ziel, Pfade neutralisieren / behalten, Webseiten-Ablageordner, fertige Vorstellung, Vorstellungstext-Datei, Entwurf freigeben, Zusatzliste, ersetzen, Starter anlegen, Starter entfernen, Veröffentlichen, Probelauf aus, nicht interaktiv.
- Ohne Quellen: Hilfe zeigen, Rückgabewert 2.
- **Rückgabewerte**: 0 Erfolg; 1 Fehler (auch unerwarteter); 2 falsche Bedienung oder keine Wahl getroffen; 3 Abbruch wegen Funden (Geheimnis oder persönlicher Pfad) oder wegen gescheiterter Prüfung.
- Nicht interaktiver Modus: keine Rückfrage; Entscheidungen, die sonst eine Rückfrage auslösen, müssen per Option gegeben sein, sonst Abbruch mit Hinweis.

**Fenster**
- Zeigt dieselben Eingaben (Quelle, Name, Version, Einstieg, Logo, Ziel, Optionen) und Ausgaben (Protokoll fortlaufend, Ergebnis).
- Bietet Auslösen des Baus (Taste Eingabe oder F5), Abbrechen, Protokoll, Einstellungen (F2), Hilfe, Beenden.
- Zeigt nach dem Bau eine klare Zusammenfassung: Erfolg oder Misserfolg, Dateizahl, Größe, wo das Paket liegt.
- Während des Baus bleibt die Oberfläche bedienbar (Abbrechen, Protokoll lesen), der Bau läuft nicht im Bedienfaden.
- **Erster Start**: Beim allerersten Start erscheint ein Bestätigungsfenster mit dem Haftungsausschluss für Honigtopfen (Sinn: Werkzeug wird ohne Gewährleistung bereitgestellt, Nutzung auf eigene Gefahr). Weiter geht es erst nach aktivem Setzen eines Hakens. Schließen oder Abbrechen beendet das Programm, ohne etwas zu speichern. Die Bestätigung wird gemerkt (ein Merker in den Einstellungen) und nicht noch einmal gefragt. Ändert sich der Text wesentlich (Versionsnummer des Textes im Merker), wird erneut gefragt.
- **Zoom**: Strg+Plus (auch Strg+Gleich und Strg+Zehnerblock-Plus) vergrößert um eine Stufe, Strg+Minus (auch Zehnerblock-Minus) verkleinert, Strg+0 (auch Zehnerblock-0) stellt 100 Prozent wieder her. Stufe 0,1, Bereich 0,7 bis 3,0, Voreinstellung 1,0. Die gewählte Stufe wird gespeichert und beim nächsten Start wiederhergestellt; ein gespeicherter Wert außerhalb des Bereichs oder ein unlesbarer Wert gilt als 1,0. An den Grenzen ertönt der Fehlerton und es ändert sich nichts. Beim Zoomen bleiben Layout und Bedienung vollständig erhalten (kein Abschneiden, notfalls Rollbalken), alle Texte, Knöpfe, Symbole und Abstände skalieren mit. Zoom wirkt auch auf Dialoge, die später erscheinen.
- **Töne**: Erfolg: heller (hoher) Ton; Fehler: dunkler (tiefer) Ton; Hinweis: neutraler Ton (zum Beispiel beim Wählen eines Logos, beim Zoomen, bei Verdacht auf Geheimnisse). Töne sind abschaltbar. Jeder Ton begleitet immer eine Textmeldung; er ersetzt sie nie.
- **Sprachausgabe**: Ergebnisse und Fehler werden zusätzlich über die Sprachausgabe des Systems angesagt (falls eine vorhanden ist), ohne den Screenreader zu stören (kein doppeltes Vorlesen): Meldungen erscheinen in Elementen, die Screenreader als Statusmeldung ansagen; eine eigene Ansage durch Honigtopfen geschieht nur, wenn kein Screenreader läuft, oder ist abschaltbar. Die Ansage enthält nie ein Geheimnis.

### F21 Protokoll und Fehler-Logging

1. Jeder Programmteil von Honigtopfen schreibt Fehler und wichtige Ereignisse über ein einheitliches Protokollverfahren in eine Protokolldatei im Zustandsordner des Benutzers (`~/.local/state/<Programmname>/`). Pfad per Umgebungsvariable umlenkbar (für Tests).
2. Jede Zeile hat Zeitstempel, Stufe (Info, Warnung, Fehler) und Text.
3. Unerwartete Fehler werden mit Ablaufspur protokolliert, nie nur still geschluckt. Ein breiter „Fehler abfangen“-Block ohne Protokolleintrag ist unzulässig.
4. Das Protokoll enthält nie Geheimnisse, nie Wortlaut der Fundzeilen, nur Datei, Zeile und Art. Es enthält keine Schlüssel aus der KI-Anfrage oder Netzanfragen.
5. Das Protokoll wächst nicht unbegrenzt: Ab 1 MB wird rotiert (höchstens 5 Dateien).
6. Das Protokoll wird auf Wunsch angezeigt (Fenster) und der Pfad genannt.
7. Eine Datei, die dem Protokoll nicht schreibbar ist, führt nicht zum Absturz; es wird auf die Standardfehlerausgabe ausgewichen.

### F22 Konfiguration

Siehe 4.6 für das Format. Funktional:
1. Einstellungen sind im Fenster (F2) und über die Kommandozeile änderbar.
2. Vorrang: Kommandozeile vor Umgebungsvariable vor Konfigurationsdatei vor Voreinstellung.
3. Eine unlesbare oder beschädigte Konfigurationsdatei führt nicht zum Absturz: Voreinstellungen gelten, eine Warnung wird gezeigt, die Datei wird nicht still überschrieben (beschädigte Datei wird als Sicherung umbenannt, bevor eine neue geschrieben wird).
4. Die Konfiguration enthält keine Geheimnisse.
5. Schreiben nur atomar.
6. Fehlende Marke: Honigtopfen arbeitet mit Voreinstellungen (Marke leer, Autor leer, Lizenz „MIT“); Texte werden dann ohne Marke formuliert, ohne Lücken oder Platzhalter (kein Markenname darf fest im Programm stehen).

### F23 Logo und Symbol

Ein Logo (PNG) ist optional. Ist es angegeben, wird es als Symbol für Menüeintrag und Verknüpfung ins Paket kopiert. Fehlt es oder ist die Datei beschädigt, wird gemeldet („Logo nicht gefunden“, „Logo ist kein PNG“), der Bau bricht bei ausdrücklich angegebenem, fehlendem Logo ab; ein nur aus der Konfiguration stammendes, fehlendes Logo ergibt eine Warnung und der Bau läuft ohne Symbol weiter.

### F24 Selbsttest von Honigtopfen

Honigtopfen bringt einen Selbsttest mit, der ohne Netz und ohne Eingriff alle Prüfungen aus Abschnitt 9 ausführt (Aufruf per Option), mit klarem Gesamtergebnis (bestanden/durchgefallen) und Rückgabewert 0 oder 1. Der Selbsttest nutzt nur Temp-Ordner und fasst den echten Benutzerordner, die echte Webseiten-Ablage und das Netz nicht an.

---

## 3. Genaue Abläufe der Schritte und Bildschirme

Für alle Bildschirme gilt: Reihenfolge der Bedienelemente = Reihenfolge der Tab-Taste = Lesereihenfolge. Jedes Element hat einen Namen und eine Beschreibung für Screenreader. Der Fokus liegt beim Öffnen eines Fensters auf dem ersten bedienbaren Element (nicht auf einem langen Text, damit der Screenreader nicht doppelt liest), außer beim Haftungstext, siehe 3.3. Texte sind Platzhalter im Sinn; Wortlaut ist frei.

### 3.1 Ablauf eines Baus aus Sicht des Erstellers (Fenster)

1. Start von Honigtopfen. Beim ersten Start: Haftungsbestätigung (F20). Danach das Hauptfenster.
2. Der Ersteller wählt, was gepackt wird: Ordner oder Dateien (zwei getrennte, klar benannte Auslöser). Auswahl über einen Dateiwähler und, ebenso gleichwertig, durch Eingabe oder Einfügen eines Pfads in ein Textfeld. Nach der Wahl nennt das Fenster: Modus, Anzahl Dateien nach Ausschluss, Vorschlag Name, Einstieg.
3. Der Ersteller prüft/ändert: Anzeigename, Version, Einstieg (Auswahlliste der Kandidaten), Logo (optional).
4. Zielwahl (F10) per Auswahl mit drei Optionen. Ohne aktive Wahl bleibt „Bauen“ nicht auslösbar und sagt dem Benutzer warum.
5. Optional: Beschreibung per KI anfordern (F16); Ergebnis wird gezeigt und freigegeben.
6. Auslösen mit „Bauen“. Das Fenster zeigt Fortschritt (Text, nicht nur Balken) und das fortlaufende Protokoll.
7. Bei Fund: eigenes Meldefenster mit Liste (Datei, Zeile, Art), Hinweis auf Abhilfe, ein Knopf zur Neutralisierung (nur wenn nur Pfade betroffen sind), ein Knopf zum Öffnen der Datei am Ort (optional), ein Knopf „Schließen“. Der Bau ist abgebrochen und nichts wurde mitgenommen.
8. Bei Vorstellung: Dialog mit Entwurf, Freigabe/Ändern/Überspringen (F17).
9. Ende: Zusammenfassung mit Erfolg oder Fehler, Pfad des Pakets, Hinweis „Nichts hochgeladen“.
10. Optional: „Jetzt veröffentlichen“ (F18) mit Bestätigung.

**Abbruch**: Der Benutzer kann in jeder Phase mit „Abbrechen“ oder Escape beenden. Nach kurzer Rückfrage („Bau wirklich abbrechen?“, Vorgabe Nein) wird kontrolliert beendet; Arbeitsordner und halbe Dateien werden gelöscht, nichts wird in Ablage, Installation oder Ziel verändert. Wurde bereits etwas atomar abgelegt (zum Beispiel das Archiv), bleibt es, der Abbruchbericht sagt genau, was schon fertig ist.

### 3.2 Installer beim Empfänger: Schritte (Fenster)

Reihenfolge verbindlich:

1. **Willkommen**: Information mit Programmname, Fassung, Satz: „Als Nächstes erscheint der Haftungsausschluss. Danach werden Sie gefragt, ob installiert werden soll. Vorher wird nichts verändert.“ Eine Bestätigung („Weiter“). Escape/Schließen beendet ohne Änderung.
2. **Haftungsausschluss** (3.3).
3. **Vorprüfungen** (ohne Fenster, nur Fehlerdialog bei Misserfolg): Python vorhanden und mindestens Version 3.9; Programmordner im Paket vorhanden; Manifest vorhanden und Prüfsummen stimmen (Fehlermeldung „Das Paket ist beschädigt oder unvollständig entpackt.“ mit Nennung der Dateien, höchstens 10).
4. **Frage: Installieren?** Text nennt Programmname und Zielordner. Ja/Nein, Vorgabe Ja. Nein → „Installation abgebrochen. Es wurde nichts verändert.“
5. **Frage: Ersetzen?** Nur wenn der Zielordner existiert. Text nennt, dass der alte Ordner nur umbenannt, nicht gelöscht wird. Ja/Nein, Vorgabe Ja. Nein → wie Abbruch.
6. **Frage: Zusatzpakete?** Nur wenn das Paket eine nichtleere Abhängigkeitsliste hat. Text sagt klar: Die Pakete werden aus dem Internet geladen und in einer eigenen Python-Umgebung abgelegt. Ja/Nein, Vorgabe Ja. Bei Nein wird das Programm ohne Zusatzpakete installiert und der Abschlussbericht warnt, dass es möglicherweise nicht startet.
7. **Frage: Menüeintrag?** Ja/Nein, Vorgabe Ja.
8. **Frage: Schreibtisch-Verknüpfung?** Nur wenn ein Schreibtisch-Ordner existiert. Ja/Nein, Vorgabe Ja.
9. **Fortschritt**: Ein Fenster, das nicht abbrechbar ist (weil Abbruch halbe Installationen erzeugen würde), mit Textzeile für den aktuellen Schritt und Fortschritt in vier Stufen (zehn, vierzig, achtzig, hundert Prozent), bei Zusatzpaketen pulsierend. Schritte: Dateien kopieren; Python-Umgebung anlegen; Zusatzpakete laden; Menüeintrag; Verknüpfung.
10. **Fertig**: Informationsfenster: „Die Installation von <Name> ist fertig.“ mit Starten (Menü oder Befehl), Deinstallieren (Befehl), Ort der Fehlermeldungen beim Start, Hinweis auf eine gerettete alte Installation (Ort), Warnungen (Zusatzpakete unvollständig, tkinter fehlt).
11. **Fehler**: Schlägt ein Schritt fehl, erscheint ein Fehlerdialog mit Ursache und Abhilfe; die Installation bricht ab und räumt auf, was dieser Lauf angelegt hat (siehe 6.5); Rückgabewert 1.

Nach der Installation startet das Programm nicht von selbst, außer der Empfänger wählt es im Fertig-Fenster („Jetzt starten?“, Vorgabe Nein).

### 3.3 Haftungsausschluss (Installer und Honigtopfen selbst)

- **Gestalt**: schlichtes Bestätigungsfenster vor jeder Veränderung. Es hat nur den Zweck des Haftungsausschlusses. Es enthält keinen Werbetext, keine Optionen, keine Datenerhebung.
- **Bedienelemente**: Der Text (lesbar, rollbar, mit Tastatur und Screenreader erreichbar: Pfeiltasten/Bildtasten rollen, der Screenreader kann den Text lesen), ein Haken mit der Aussage „Ich habe den Haftungsausschluss gelesen und bin einverstanden“ (sinngemäß; Zweck: ausdrückliche Bestätigung „auf eigene Gefahr“), ein Knopf „Weiter“, ein Knopf „Abbrechen“.
- **Regeln**
  1. „Weiter“ ist erst bedienbar, wenn der Haken gesetzt ist. Der Zustand des Hakens und der gesperrte Knopf sind für den Screenreader erkennbar (nicht nur farblich).
  2. Der Haken ist nie vorgesetzt.
  3. Abbrechen oder Schließen oder Escape: „Ohne Bestätigung des Haftungsausschlusses wird nichts installiert. Die Installation wurde beendet.“ Es wurde nichts verändert. Rückgabewert 0.
  4. Die Bestätigung gilt nur für diesen einen Lauf. Sie wird nicht gespeichert.
- **Sinn des Textes** (Wortlaut ist frei, der Sinn ist verbindlich; der folgende Text ist ein Vorschlag, in dem `[Marke]` und `[Programmname]` durch Konfigurationswerte ersetzt werden):

  > **Haftungsausschluss**
  >
  > [Programmname] wird von [Marke] kostenlos und ohne jede Gewährleistung bereitgestellt. Sie nutzen es auf eigene Gefahr. Für Schäden, Datenverlust oder andere Folgen der Installation oder der Nutzung wird, soweit das Gesetz es erlaubt, keine Haftung übernommen.
  >
  > Die Installation schreibt nur in Ihren Benutzerordner. Systemdateien werden nicht verändert, und es sind keine Administratorrechte nötig. Sie können das Programm jederzeit mit dem mitgelieferten Deinstaller vollständig entfernen.
  >
  > Wenn Sie Zusatzpakete installieren lassen, werden diese aus dem Internet geladen. Für deren Inhalt ist [Marke] nicht verantwortlich.
  >
  > Lizenz: [Lizenzname]. Die Lizenzbedingungen stehen in der beiliegenden Lizenzdatei, falls sie dem Paket beiliegt. Weitergabe ist erwünscht; bitte geben Sie das Paket vollständig und mit allen Lizenzdateien weiter.

  Enthält die Konfiguration keine Marke, werden Sätze mit `[Marke]` ohne diesen Namen formuliert („wird kostenlos und ohne Gewährleistung bereitgestellt“).
- **Textfall (Rückfall im Terminal)**: Der Text wird ausgegeben. Bestätigt wird nur durch Eintippen der Worte „ich stimme zu“ (Groß-/Kleinschreibung egal, Leerraum am Rand egal). Alles andere, auch leere Eingabe, beendet ohne Änderung. Ende der Eingabe (Dateiende) zählt als Ablehnung.
- **Automatisierte Läufe** (nur für Tests und eigene Installation): Eine ausdrückliche Option „Haftung akzeptiert“ ersetzt die Eingabe und wird in der Ausgabe festgehalten („Der Haftungsausschluss wurde ausdrücklich bestätigt“). Ohne diese Option und ohne Bildschirm/Terminal wird nie installiert: Ausgabe „Ohne ausdrückliche Bestätigung wird nichts installiert“, Rückgabewert 1.

### 3.4 Installer im Textfall (kein Fenster, kein Bildschirm oder Fenster ausdrücklich abgewählt)

- Derselbe Ablauf wie 3.2, jede Frage als Text: „Frage: <Text>“ und die Anweisung, mit j oder n zu antworten und die Eingabetaste zu drücken; nur Eingabetaste bedeutet die Vorgabe (wird in der Frage gesagt). Akzeptiert werden j, ja, y, yes, n, nein, no (Groß-/Kleinschreibung egal). Unverständliche Eingabe: „Das habe ich nicht verstanden. Bitte j oder n eingeben.“ und erneut fragen. Dateiende der Eingabe: „Eingabe beendet. Installation abgebrochen.“, Rückgabewert 1.
- Fortschritt als einzelne Textzeilen. Fehler als Zeile „FEHLER: …“.
- Alle Ausgaben sind für Sprachausgabe geeignet: keine Rahmen aus Sonderzeichen, keine Fortschrittsbalken aus Zeichen, keine Farbcodes.

### 3.5 Deinstaller

1. Prüft, dass das Skript im erwarteten Installationsordner liegt (`~/.local/share/<Kurzname>`). Liegt es anderswo (zum Beispiel noch im entpackten Paket), wird nichts gelöscht: Fehler „Dieses Skript liegt nicht im erwarteten Ordner. Es wird nichts gelöscht.“ Rückgabewert 1.
2. Frage: „Soll <Name> entfernt werden? Der Ordner samt Python-Umgebung, der Menüeintrag und die Verknüpfung auf dem Schreibtisch werden gelöscht.“ Vorgabe Nein.
3. Bei Ja: Beenden laufender Prozesse des Programms (nur solche, die aus dem Installationsordner laufen), Verknüpfungen entfernen (nur Dateien, die im Register stehen und noch auf dieses Programm zeigen), Menüeintrag, Programmordner, Protokollordner im Zustandsordner; Menüdatenbank aktualisieren.
4. Danach prüft der Deinstaller selbst, was übrig ist, und zeigt das Ergebnis: „<Name> wurde vollständig entfernt.“ oder „<Name> wurde NICHT vollständig entfernt. Stehen geblieben ist: …“ mit jedem Rest einzeln und vollem Pfad. Misserfolg ist deutlich (Fehlerton im Fenster, „FEHLER“ im Text).
5. Alte Installationen, die der Installer beim Aktualisieren umbenannt hat, werden nicht gelöscht, sondern am Ende genannt („Es liegen noch ältere Fassungen: …“).
6. Nutzerdaten, die das Programm selbst außerhalb seines Ordners angelegt hat, kennt der Deinstaller nicht; er weist darauf hin („Daten, die das Programm selbst angelegt hat, wurden nicht berührt“) und löscht sie nie.

### 3.6 Starter im Programm (Start-Skript im Paket)

- Wählt zuerst die Python-Umgebung des Pakets (wenn vorhanden), sonst den System-Python.
- Fehlt Python: Eintrag im Start-Protokoll und Meldung auf der Standardfehlerausgabe; Rückgabewert 1.
- Setzt Arbeitsordner und Suchpfad (F4), schreibt jeden Start mit Zeitstempel ins Start-Protokoll im Zustandsordner (`~/.local/state/<Kurzname>/`), und lenkt die Fehlerausgabe des Programms dorthin. Aufrufargumente werden unverändert durchgereicht.
- Setzt keinen künstlichen „gepackter Zustand“-Merker, es sei denn, die Konfiguration verlangt es (Option, siehe 4.6).

### 3.7 Selbstinstallation durch Honigtopfen („für mich“)

Ohne Bildschirmbeteiligung des Benutzers; Ablauf siehe F14. Der Benutzer hört/sieht nur die Zusammenfassung. Zusätzlich ist ein Zwischenschritt dokumentiert: Honigtopfen entpackt sein eigenes Archiv in einen Temp-Ordner, startet den Installer im Vorgabenmodus und löscht den Temp-Ordner. Zeitgrenze 30 Minuten (Zusatzpakete laden kann dauern).

### 3.8 Hilfe, Einstellungen, Protokoll

- **Einstellungen** (F2): Marke (Firma, Kürzel, Autor, Web, Lizenz), Ablage der Webseite, Ziel für Veröffentlichung, Ausnahmeliste (Ort), KI-Anbieter und Modell, Stimme, Töne an/aus, Ansagen an/aus, Zoom. Speichern atomar, Abbrechen mit Escape ohne Änderung. Ungültige Werte (Ordner nicht vorhanden, Kürzel mit Sonderzeichen) werden beim Speichern abgewiesen mit Begründung.
- **Hilfe** (F1): Kurzanleitung als Text.
- **Protokoll anzeigen**: scrollbarer Text, Ort der Datei, Knopf „Schließen“.

---

## 4. Datenformate

Alle Textdateien sind UTF-8 ohne Byte-Order-Mark, Zeilenende LF. Alle JSON-Dateien sind mit Einrückung geschrieben, nicht ASCII-gezwungen (Umlaute bleiben Umlaute) und enden mit Zeilenumbruch.

### 4.1 Inhalt des Pakets (tar.gz)

Oberster Ordner `<Kurzname>-<Version>/` mit:
- Programmordner: Quelldateien des Projekts mit unveränderter Ordnerstruktur (im Einzelmodus flach),
- Abhängigkeitsliste im Programmordner (nur, wenn nötig),
- Installer, Starter, Deinstaller (ausführbar, Textskripte),
- Anleitung (Textdatei),
- Manifest (4.2),
- Lizenzdatei (falls vorhanden),
- Symbol (falls angegeben).

Nicht im Paket: Entwurfstexte, Audio der Vorstellung, Ausnahmeliste, Protokolle, Konfiguration, Honigtopfen selbst, Code-Index.

### 4.2 Manifest

JSON-Objekt mit den Feldern:

| Feld | Typ | Bedeutung |
|---|---|---|
| `format` | Ganzzahl | Version des Manifestformats, hier 1 |
| `erzeugt_von` | Text | Programmname und -version von Honigtopfen |
| `erzeugt_am` | Text | Zeitpunkt in UTC, Format ISO 8601 mit Z |
| `name` | Text | Anzeigename |
| `kurzname` | Text | Kurzname (5) |
| `netzname` | Text | Netzname (5) |
| `version` | Text | Version des Programms |
| `plattform` | Text | `Linux` |
| `python_min` | Text | kleinste Python-Version, `3.9` |
| `einstieg` | Text | relativer Pfad mit Schrägstrichen |
| `symbol` | Text oder null | Dateiname des Symbols |
| `tkinter` | Wahrheitswert | Programm braucht tkinter |
| `zusatzpakete` | Wahrheitswert | Abhängigkeitsliste vorhanden und nicht leer |
| `ziel` | Text | `mich`, `webseite` oder `beide` |
| `pfade_neutralisiert` | Wahrheitswert | wurde neutralisiert |
| `dateien` | Liste | je Datei: `pfad` (relativ zum obersten Ordner, Schrägstriche), `groesse` (Bytes), `sha256` (64 Hexzeichen, klein), `modus` (Oktalzahl als Text) |

Regeln: Das Manifest listet jede Datei des Pakets außer sich selbst, sortiert nach Pfad. Der Installer prüft vor dem Kopieren jede Datei gegen Größe und Prüfsumme und bricht bei Abweichung ab (3.2.3). Das Manifest enthält keine absoluten Pfade, keinen Benutzernamen, keinen Rechnernamen.

### 4.3 Prüfsummen für Archive

Neben jedem Archiv (tar.gz, ZIP) liegt eine Textdatei im üblichen Format der Prüfsummenwerkzeuge (`<sha256>  <Dateiname>`, zwei Leerzeichen). Beim Ablegen für die Webseite wird die Prüfsumme der ZIP außerdem im Steckbrief (4.5) vermerkt.

### 4.4 Installationsregister

Im Installationsordner des Programms (versteckte Textdatei oder JSON) steht:
- Kurzname, Anzeigename, installierte Version, Zeitpunkt (UTC),
- Liste aller vom Installer angelegten Verknüpfungen mit Art (Menü, Schreibtisch) und absolutem Pfad,
- Pfad der Python-Umgebung falls angelegt,
- Pfad einer umbenannten alten Installation falls vorhanden.

Der Installer schreibt jeden angelegten Pfad **sofort** ins Register, nicht erst am Ende. Bricht die Installation ab, steht trotzdem da, was entstand. Der Deinstaller arbeitet das Register ab.

### 4.5 Steckbrief für die Webseite

JSON-Objekt:

| Feld | Bedeutung |
|---|---|
| `titel` | Marke vorn, danach Anzeigename mit großem Anfangsbuchstaben; beginnt der Anzeigename schon mit der Marke, bleibt er (Marke wird nicht doppelt vorangestellt). Ohne Marke nur der Anzeigename |
| `marke` | Name der Marke (aus der Konfiguration, kann leer sein) |
| `autor` | Urheber (aus der Konfiguration) |
| `version` | Version |
| `plattform` | `Linux` |
| `kurz` | Kurztext, höchstens 200 Zeichen; Rückfall: „Werkzeug von <Autor>“ bzw. „Werkzeug“ |
| `beschreibung` | Langtext (F16) |
| `installer` | Name der Installer-Datei im Paket |
| `erzeugt_von` | Kennung von Honigtopfen und seiner Version (Kennzeichen für F15 Regel 1) |
| `sha256` | Prüfsumme der abgelegten ZIP |
| `groesse` | Größe der ZIP in Bytes |
| `stimme` | benutzte Stimme, nur wenn Audio vorhanden |
| `audio` | relativer Pfad zur Audiodatei, nur wenn vorhanden |

Der Steckbrief enthält nie Pfade des Erstellers und wird vor dem Schreiben denselben Prüfungen wie alle Paketdateien unterzogen.

Ein Titel, der die Marke enthält, ändert nicht den Netzname: Dieser bleibt klein und adressfähig.

### 4.6 Konfiguration von Honigtopfen

JSON-Datei im Konfigurationsordner des Benutzers (`~/.config/<Programmname>/`), Ort per Umgebungsvariable umlenkbar. Felder (alle optional):

| Feld | Bedeutung | Voreinstellung |
|---|---|---|
| `firma` | Name der Marke | leer |
| `kuerzel` | Kürzel für Netznamen | leer |
| `autor` | Urheber | leer |
| `web` | Adresse der Webseite | leer |
| `lizenz` | Name der Lizenz | `MIT` |
| `webseiten_ablage` | Ordner der Webseiten-Ablage | leer (kein Webseiten-Ziel) |
| `veroeffentlichen` | Beschreibung des Übertragungsziels (Art, Ziel) | leer |
| `ausnahmeliste` | Pfad der Ausnahmeliste | Ordner der Konfiguration |
| `ki_anbieter` | `attrappe`, `netz` oder `aus` | `aus` |
| `ki_modell`, `ki_adresse` | Angaben für den Netzanbieter | leer |
| `stimme` | Stimme für die Vorstellung | `de-DE-KatjaNeural` |
| `erlaubte_programme` | Namen fremder Hilfsprogramme (2.8) | `ffmpeg`, `ffprobe` |
| `paketnamen_zusatz` | Ergänzungen der Zuordnungstabelle (F6) | leer |
| `ordnernamen_ausschluss`, `ordnernamen_index` | Ergänzungen zu 2.1/2.2 | leer |
| `toene`, `ansagen` | Wahrheitswerte | wahr |
| `zoom` | Zahl 0,7 bis 3,0 | 1,0 |
| `haftung_bestaetigt` | Version des bestätigten Haftungstextes | leer |
| `gepackt_merker` | Wahrheitswert: Starter setzt einen „gepackt“-Merker | falsch |
| `zielordner_schreibtisch` | Ersatz für den Schreibtisch (nur Tests) | leer |

Unbekannte Felder werden bewahrt, nicht gelöscht. Schlüssel und Passwörter sind nicht erlaubt: Beim Lesen wird ein Feld, dessen Name `schluessel`, `passwort`, `token`, `secret` oder `key` enthält, abgewiesen und gemeldet.

### 4.7 Ausnahmeliste

JSON-Liste von Einträgen (F9). Feldnamen: `projekt`, `datei`, `zeile`, `zeilenhash`, `art`, `grund`, `eingetragen`.

### 4.8 Protokolldateien

Zeilenweise Text (F21). Start-Protokoll des installierten Programms: eine Zeile je Start („<Zeit> Start: <Interpreter> <Einstieg>“), danach alle Fehlerausgaben.

---

## 5. Geheimnisprüfung („blank“)

### 5.1 Grundsätze

1. Geprüft wird der **Inhalt**, nicht nur der Name. Der Name filtert bekannte Dateien vorab (2.6), der Inhalt fängt den Rest.
2. Es werden nie Werte ausgegeben, nur: relative Datei, Zeilennummer, Art des Fundes. Gespeichert wird nur ein Hash der Zeile (für F9).
3. Es gibt zwei Kategorien: **Geheimnis** (bricht immer ab) und **persönlicher Pfad** (bricht ab oder wird neutralisiert).
4. Geprüft wird zweimal: vor dem Bau (auf den aufgenommenen Quelldateien) und nach dem Bau (im fertigen Archiv und bei Webseiten-Zielen in der ZIP). Beim Veröffentlichen noch einmal (F18).
5. Nichts wird still übergangen: Dateien, die nicht geprüft werden konnten, werden gemeldet.
6. Falsche Alarme sind besser als verpasste Geheimnisse, aber offensichtliche Platzhalter und Namen von Umgebungsvariablen dürfen nicht melden.

### 5.2 Was geprüft wird

- **Textdateien** jeder Endung (auch ohne Endung) bis 3 000 000 Bytes. Als Text gilt eine Datei, deren erste 8000 Bytes kein Nullbyte enthalten. Dekodierung als UTF-8, ungültige Bytes werden ersetzt.
- **Nicht prüfbar** (wird namentlich gemeldet, bricht nicht ab): Binärdateien (mit Nullbyte), Dateien über 3 000 000 Bytes, nicht lesbare Dateien. Die Meldung nennt Anzahl und, im Protokoll, jede Datei mit Grund.
- Bereits ausgeschlossene Dateien (F2) werden nicht geprüft (sie sind ja draußen).
- Geprüft werden auch Dateien ohne Textendung wie Skripte ohne Endung.

### 5.3 Arten von Funden: Geheimnisse

Jede Zeile wird gegen folgende Muster geprüft; der erste Treffer bestimmt die Art.

| Art | Erkennung |
|---|---|
| privater Schlüssel | Kopfzeile eines privaten Schlüsselblocks (`-----BEGIN` … `PRIVATE KEY-----`, auch mit Zusatz wie RSA, EC, OPENSSH) |
| API-Schlüssel (sk-) | `sk-`, optional gefolgt von `proj-`, `ant-` oder `live-`, danach mindestens 16 Zeichen aus Buchstaben, Ziffern, Unterstrich, Bindestrich; mindestens eine Ziffer muss vorkommen |
| GitHub-Token | `ghp_`, `gho_`, `ghu_`, `ghs_`, `ghr_` mit mindestens 20 Zeichen, oder `github_pat_` mit mindestens 20 Zeichen |
| Google-Schlüssel | `AIza` mit mindestens 30 Zeichen danach |
| AWS-Schlüssel | `AKIA` mit genau 16 Großbuchstaben/Ziffern danach |
| Slack-Token | `xox` plus eines von `a b p r s`, Bindestrich, mindestens 10 Zeichen |
| GitLab-Token | `glpat-` mit mindestens 16 Zeichen |
| Google-Zugriffstoken | `ya29.` mit mindestens 20 Zeichen |
| API-Schlüssel (gsk_) | `gsk_` mit mindestens 20 Zeichen |
| JWT-Token | drei durch Punkte getrennte Blöcke, der erste beginnt mit `eyJ` und hat mindestens 15 Zeichen, der zweite mindestens 10, der dritte mindestens 5 |
| Passwort oder Schlüssel als Wert | Zuweisung (`=` oder `:`) an einen Namen, der eines der Wörter `password`, `passwort`, `passwd`, `pwd`, `secret`, `api_key`/`api-key`/`apikey`, `access_token`, `refresh_token`, `auth_token`, `private_key`, `kennwort`, `zugangsdaten`, `schluessel`, `token` enthält (auch als Teil eines längeren Namens wie `client_secret`, `DB_PASSWORD`, `meinToken`) |

Für die Zuweisungs-Art gilt:
- **In Anführungszeichen**: Wert zwischen gleichen Anführungszeichen, mindestens 6 Zeichen, gilt für Quelltext und Daten (der Name darf selbst in Anführungszeichen stehen, wie in JSON).
- **Ohne Anführungszeichen**: nur in Datendateien (Endungen `.json`, `.txt`, `.ini`, `.cfg`, `.conf`, `.yaml`, `.yml`, `.xml`, `.csv`, `.env`, `.properties`, `.toml`, `.md`, `.rst` und Dateien, deren Name mit `.env` beginnt). Wert ist die Zeichenfolge bis zum nächsten Leerzeichen, Anführungszeichen, Komma, Klammer oder `#`, mindestens 6 Zeichen.

### 5.4 Wann ein Wert **kein** Geheimnis ist (kein Fund)

Ein Wert der Zuweisungs-Art (nicht der festen Muster) gilt nicht als Geheimnis, wenn:
1. er leer ist oder mit `$`, `%`, `<`, `{`, `(` oder `&` beginnt (Verweis auf anderes, Vorlage, Aufruf),
2. er eine Klammer enthält (Aufruf oder Ausdruck),
3. er einen Pfad darstellt: Schrägstrich enthalten, aber keine zusammenhängende Folge von 16 oder mehr Buchstaben/Ziffern (nach Entfernung der Schrägstriche), oder einen Rückwärtsschrägstrich enthält,
4. er nur aus Großbuchstaben, Ziffern und Unterstrichen besteht (Name einer Umgebungsvariablen),
5. er ein Platzhalterwort enthält: `dein`, `deine`, `ihr`, `ihre`, `your`, `hier`, `here`, `xxx`, `yyy`, `zzz`, `abc123`, `changeme`, `change_me`, `beispiel`, `example`, `sample`, `todo`, `none`, `null`, `leer`, `empty`, `platzhalter`, `placeholder`, `insert`, `einfuegen`, `unset`, `notset`, `fixme`, `eingeben`, `enter`, `password`, `passwort`, `secret`, `token`, `apikey`, `api_key`, `...`, `***`, `•••`,
6. er ein Leerzeichen enthält (Satz, kein Schlüssel),
7. **nur in Quelltext** (strenge Prüfung): er hat keine Ziffer, kein Sonderzeichen aus `! @ # $ % ^ & * + = ?` und ist nicht gemischt groß/klein mit mindestens 12 Zeichen (Namen wie `password_input` sind harmlos).

Bei den festen Mustern (5.3, oberer Teil) ist ein Treffer kein Fund, wenn der Treffer einen der Platzhalter `xxx`, `your`, `example`, `dein` enthält.

Zusätzlich gilt der **Quelltextgrundsatz**: Das Wort „password“ in einem Programmtext ist für sich nie ein Fund. Ein Fund braucht einen konkreten, schlüsselförmigen Wert.

### 5.5 Arten von Funden: persönliche Pfade

Gesucht wird ein Pfad, der einen Benutzernamen enthält, in drei Formen:
1. Heimatordner unter Linux: das Wurzelverzeichnis `/home/` gefolgt von einem Namen,
2. Benutzerordner unter macOS: `/Users/` gefolgt von einem Namen,
3. Benutzerordner unter Windows: Laufwerksbuchstabe, Doppelpunkt, Trenner (Schrägstrich oder Rückwärtsschrägstrich, auch doppelt), das Wort `Users`, Trenner, Name.

Der Name beginnt mit Buchstabe oder Unterstrich (Form 1 und 2) und besteht aus Buchstaben, Ziffern, Unterstrich, Punkt, Bindestrich; bei Form 3 bis zum nächsten Trenner, Leerraum oder Anführungszeichen.

**Kein Fund**: Der Name (klein verglichen) gehört zur Liste allgemeiner Namen: `user`, `username`, `benutzer`, `name`, `you`, `yourname`, `dein`, `deinname`, `example`, `beispiel`, `runner`, `vagrant`, `node`, `app`, `appuser`, `www-data`, `test`, `tester`, `me`, `public`, `default`, `all`, `shared`, `xxx`, `foo`, `bar`, `meinname`, `ihrname`, `nutzer`, `user1`, `alice`, `bob`; oder der Name beginnt mit `<`, `$`, `%`, `{` oder `~` (Platzhalter).

Pro Zeile wird höchstens ein Pfadfund gemeldet. Ein Wert eines Geheimnisses hat Vorrang: Hat eine Zeile beides, wird nur das Geheimnis gemeldet.

### 5.6 Meldungen

- Listenform: `<Datei>, Zeile <n>: <Art>` je Fund; Art bei Pfaden mit dem gefundenen Pfadanfang (`persönlicher Pfad (/home/…)`), nie bei Geheimnissen mit Teilen des Werts.
- Höchstens 40 Zeilen werden ausgegeben, danach „… und n weitere“. Das Protokoll enthält die ganze Liste.
- Bei Geheimnissen lautet der Schluss: „Entfernen Sie die Stellen aus dem Programm (Umgebungsvariable oder Einstellung des Nutzers) und bauen Sie neu. Es wurde nichts mitgenommen.“
- Bei reinen Pfadfunden ohne Neutralisieren: Hinweis auf die Möglichkeit, Pfade zu neutralisieren, mit Erklärung, dass die Originaldateien unverändert bleiben.
- Beide Kategorien gleichzeitig: Geheimnisse zuerst, Pfade als „Außerdem“.
- Bekannte Fehlalarme (F9) werden einzeln als „Bekannter Fehlalarm übergangen: <Datei, Zeile, Art>. Grund: <Begründung>“ gemeldet.
- Ein Fund löst den Hinweiston aus (F20), der Abbruch den Fehlerton.

### 5.7 Besonderes für die Webseite

Für die Ziele „Webseite“ und „beides“ gelten zusätzlich: Pfadneutralisierung standardmäßig an; Steckbrief und Vorstellungstext werden ebenso geprüft; der Text, der an die KI geht, wird geprüft (F16); die ZIP wird nach dem Schreiben erneut geprüft (F15.5).

---

## 6. Installation, Verknüpfung, Deinstallation, Aktualisierung

### 6.1 Installationsort und Rechte

- Programmordner: `~/.local/share/<Kurzname>/` mit Unterordner für die Programmdateien, dem Starter, dem Deinstaller, der Anleitung, der Lizenzdatei, dem Symbol, dem Register und, falls angelegt, der Python-Umgebung.
- Menüeintrag: `~/.local/share/applications/<Kurzname>.desktop`.
- Schreibtisch-Verknüpfung: im Schreibtischordner unter `<Anzeigename>.desktop`.
- Protokollordner: `$XDG_STATE_HOME/<Kurzname>/` oder `~/.local/state/<Kurzname>/`.
- Es werden keine Administratorrechte verwendet, nichts außerhalb des Benutzerordners geschrieben, kein Systemdienst eingerichtet, kein Autostart eingetragen, kein fremdes Python verändert (benutzt wird es nur, in dieses wird nie etwas hineininstalliert).
- Der Benutzerordner wird aus der Umgebung bestimmt, damit Tests ihn umlenken können.

### 6.2 Python-Umgebung

- Der Installer nutzt das vorhandene `python3` (mindestens 3.9). Fehlt es, Fehlermeldung mit Befehl zum Nachinstallieren (Paketname der Distribution). Honigtopfen bringt kein eigenes Python mit.
- Wenn Zusatzpakete gewünscht sind: eigene Python-Umgebung im Installationsordner anlegen, darin die Abhängigkeitsliste installieren. Scheitert das Anlegen (Modul fehlt), Fehlermeldung mit Befehl. Scheitert das Installieren einzelner Pakete (kein Netz, Paket nicht gefunden), ist das eine **Warnung**, kein Abbruch: Die Installation endet, der Abschlussbericht nennt den Befehl zum Nachholen. Die Ausgabe der Paketinstallation geht im Fenster-Modus ins Installationsprotokoll im Zustandsordner, im Textmodus auf den Bildschirm.
- Ohne Zusatzpakete: kein virtuelles Anlegen, der Starter nutzt den System-Python.
- Ist `tkinter` nötig und fehlt, Warnung mit Befehl.

### 6.3 Verknüpfungen (Desktop-Dateien)

- Aufbau: Typ Anwendung; Name; Kommentar „<Name> starten“; Startbefehl mit dem absoluten Pfad des Starters in Anführungszeichen, Prozentzeichen verdoppelt; Arbeitsordner = Programmordner; Symbol (absoluter Pfad), falls vorhanden; Terminal=false; Kategorie Utility.
- Ausführbar markiert; bei der Schreibtisch-Verknüpfung zusätzlich als vertrauenswürdig gekennzeichnet (damit der Dateimanager nicht bei jedem Start fragt).
- Jede Verknüpfung wird im Register vermerkt (4.4).
- Menüeintrag und Verknüpfung sind einzeln wählbar (3.2 Schritte 7 und 8).
- Schreibtischordner nach F14.3.

### 6.4 Aktualisierung

- Ist der Zielordner schon vorhanden (frühere Installation), fragt der Installer, ob die vorhandene Installation ersetzt werden soll. Bei Ja wird der alte Ordner nicht gelöscht, sondern umbenannt in `<Zielordner>.alt-<Datum>-<Uhrzeit>`; bei Namenskonflikt wird eine laufende Nummer angehängt.
- Der Installer liest das Register der alten Installation. Ist die alte Version **höher** als die neue, warnt er: „Die installierte Fassung <alt> ist neuer als <neu>. Trotzdem ersetzen?“, Vorgabe Nein.
- Verknüpfungen der alten Installation, die auf den alten (jetzt umbenannten) Ordner zeigen, werden durch die neuen ersetzt; Menüeintrag und Verknüpfung werden überschrieben (atomar), nicht doppelt angelegt.
- Daten, die das Programm selbst außerhalb seines Ordners angelegt hat (Zustands- und Konfigurationsordner), bleiben unberührt.
- Der Fertig-Bericht nennt den Ort der alten Installation und sagt, dass sie gefahrlos gelöscht werden kann, wenn nichts mehr daraus gebraucht wird.
- Die Aktualisierung einer Webseiten-Ablage richtet sich nach F15.1 und F18.5.

### 6.5 Fehler und Abbruch während der Installation

- Der Installer legt vor dem ersten Schreiben nichts an. Ab dem ersten Schreiben notiert er alles im Register.
- Scheitert ein Schritt, räumt der Installer auf, was dieser Lauf angelegt hat (Programmordner, Verknüpfungen), und stellt, falls vorhanden, die umbenannte alte Installation wieder her. Der Fehlerdialog sagt, was passiert ist und dass der alte Zustand wiederhergestellt wurde.
- Die Installation hinterlässt niemals einen halben Programmordner ohne Register.

### 6.6 Deinstallation

Siehe 3.5. Ergänzend: Der Deinstaller ist auch vom Paket aus nicht ausführbar (Ort-Prüfung). Er löscht niemals ohne Ort-Prüfung, niemals außerhalb des Installationsordners und niemals Ordner, die er nicht kennt. Entfernte Verknüpfungen werden einzeln genannt.

---

## 7. Webseite, Hochladen, Vorstellung, Sprache

### 7.1 Aufbau der Webseiten-Ablage

Siehe F15. Zusammenfassung:
- `<Ablage>/<Netzname>/` mit dem ZIP-Unterordner (eine ZIP), dem Audio-Unterordner (eine Audiodatei, optional) und dem Steckbrief.
- Alle Dateien vollständig und erst nach bestandenen Prüfungen sichtbar (atomar).
- Die Webseite liest die Ablage bei jedem Aufruf selbst aus. Honigtopfen meldet nichts an.

### 7.2 Konfiguration und Verfügbarkeit

- Das Ziel „Webseite“ ist nur verfügbar, wenn die Ablage konfiguriert ist und existiert.
- Die Konfiguration kann im Test auf einen Temp-Ordner zeigen.

### 7.3 Hochladen

Siehe F18. Das Ziel ist konfigurierbar und im Test ein lokaler Ordner oder eine Attrappe. Vor dem Hochladen: Bestätigung; nach dem Hochladen: Nachprüfung.

### 7.4 Vorstellung und Sprache

Siehe F17. Der Weg: Entwurf → Zeigen → Freigabe → Sprechen → Prüfen → Ablegen. Textquellen: Beschreibung der KI, Rückfall, Angabe des Erstellers, Textdatei mit dem endgültigen Text.

### 7.5 Barrierefreie Wiedergabe auf der Webseite

Die Webseite selbst ist nicht Teil von Honigtopfen. Honigtopfen liefert aber den Steckbrief so, dass sie das Audio mit Titel und Beschreibung anbieten kann: Titel und Kurztext stehen im Steckbrief; die Audiodatei hat eine eindeutige Kennzeichnung.

---

## 8. Nichtfunktionale Anforderungen

### 8.1 Barrierefreiheit

1. **Volle Tastaturbedienung**: Jede Funktion von Honigtopfen und jedes Fenster des Installers sind ohne Maus bedienbar. Tab und Umschalt+Tab wechseln zwischen Elementen in einer sinnvollen Reihenfolge; Leertaste setzt/löscht Haken und löst Knöpfe aus; Eingabetaste löst die Hauptaktion aus; Escape bricht ab oder schließt (mit Rückfrage, wo Daten verloren gehen können). Pfeiltasten bedienen Auswahllisten und Optionsgruppen.
2. **Sichtbarer Fokus**: Das fokussierte Element ist deutlich erkennbar (starker Rahmen oder Hintergrund, Kontrast zur Umgebung mindestens 3:1), niemals nur durch Farbe.
3. **Namen für Screenreader**: Jedes bedienbare Element hat einen eindeutigen Namen und eine Beschreibung; Eingabefelder sind mit ihrer Beschriftung verbunden; Gruppen haben Überschriften; Fehlermeldungen sind als Statusmeldung erkennbar. Fenster haben Titel, die den Zweck nennen.
4. **Kontrast**: Text und Hintergrund mindestens 4,5:1 (große Schrift mindestens 3:1), bedienbare Elemente und Zustände mindestens 3:1 (WCAG 2.1 AA). Es gibt ein hochkontrastiges Farbschema, und Honigtopfen folgt dem Hochkontrast-Schema des Systems, soweit vorhanden.
5. **Keine Information nur durch Farbe oder Ton**: Erfolg und Fehler erscheinen immer auch als Text mit Wörtern wie „Fertig“ und „Fehler“.
6. **Skalierung**: Oberfläche und Schrift skalieren mit dem Zoom (F20) und den Systemeinstellungen für Schriftgröße bis 300 Prozent. Es gibt keine festen Pixelgrößen für Fenster und Elemente: flexible, responsive Raster, Fenster mit veränderlicher Größe, Umbruch von Text, Rollbalken bei Bedarf. Kein Abschneiden von Text bei großer Schrift.
7. **Struktur, Gestaltung und Logik getrennt**: Keine Inline-Skripte, keine Inline-Gestaltungsangaben, keine Inline-Ereignisbehandlung. Gestaltung steht in einer eigenen Stilbeschreibung, Logik in eigenen Programmteilen, Struktur/Texte in eigener Beschreibung. Das gilt für alle Oberflächen, die Honigtopfen oder seine Pakete erzeugen (zum Beispiel Textseiten, falls es welche gibt).
8. **Aussehen für Sehende**: Die Oberfläche muss auch für sehende Benutzer klar und angenehm aussehen (Ausrichtung, Abstände, einheitliche Gestaltung); Barrierefreiheit hat bei Konflikten Vorrang.
9. **Sprache**: Alle Texte Deutsch, einfache Sätze, keine Abkürzungen, die ein Screenreader falsch liest; keine Zierzeichen, Rahmen aus Sonderzeichen oder Emojis in Meldungen; Zahlen mit Einheit ausgeschrieben („12 Megabyte“).
10. **Zeit**: Keine Zeitüberschreitung für Entscheidungen des Benutzers; Fenster verschwinden nie von selbst, bevor der Benutzer sie gelesen haben kann. Fortschrittsfenster sagen, was geschieht.
11. **Fokusführung**: Nach dem Öffnen eines Fensters liegt der Fokus auf dem ersten bedienbaren Element (3.0), nach dem Schließen kehrt er zum auslösenden Element zurück; Bedienung verliert nie den Fokus ins Leere.
12. **Terminal-Texte**: Alle Textausgaben sind zeilenweise, ohne Wagenrücklauf-Tricks, ohne Farbcodes, ohne Fortschrittsbalken aus Zeichen.

### 8.2 Robustheit

1. Honigtopfen stürzt bei erwartbaren Fehlern (fehlende Dateien, kein Netz, volle Platte, beschädigte Dateien, fehlende Rechte) nie ab, sondern meldet sie verständlich (Abschnitt 2, Allgemeine Regeln).
2. Ein Fehler in einem Nebenzweig (KI, Sprache, Veröffentlichung) bricht den Bau des Pakets nie ab, sofern das Paket selbst in Ordnung ist. Ein Fehler in Prüfungen (Abschnitt 5) bricht immer ab.
3. Alle Dateivorgänge behandeln Namen mit Leerzeichen, Umlauten, Sonderzeichen (auch Anführungszeichen, `$`, `;`, Backtick) richtig.
4. Mehrere Bauvorgänge dürfen nicht kollidieren: Arbeitsordner sind einmalig benannt.
5. Zeichenkodierung: Eingabedateien in UTF-8 und, falls nicht dekodierbar, ersatzweise lesbar; die Ausgabe ist immer UTF-8.
6. Beim Beenden oder Abbrechen werden Temp-Ordner immer gelöscht.
7. Zeitgrenzen für alle externen Aufrufe (Netz, Sprachdienst, Installationsprobe): vorhanden, dokumentiert, Fehlermeldung bei Überschreitung.
8. Große Quellen (über 100 000 Dateien) führen zu einer Meldung, nicht zum Hängen; der Fortschritt bleibt sichtbar.
9. Spezialdateien (Sockets, Gerätedateien, benannte Pipes) in der Quelle werden nicht gelesen, sondern ausgelassen und gemeldet.

### 8.3 Sicherheit

1. **Pfade nach außen im Archiv verboten**: Kein Eintrag im Archiv hat einen absoluten Pfad oder `..` im Pfad; keine Verknüpfung im Archiv zeigt aus dem Paket heraus. Honigtopfen erzeugt solche Archive nicht, prüft jedes selbst erzeugte Archiv darauf und prüft fremde Archive, die es entpackt, vor dem Entpacken (Eintrag für Eintrag). Der Installer prüft das ebenfalls vor dem Kopieren.
2. **Symbolische Verknüpfungen in der Quelle**: Zeigt eine Verknüpfung aus dem Projektordner hinaus, wird sie nicht verfolgt, sondern ausgelassen und gemeldet. Zeigt sie innerhalb, wird die Zieldatei normal aufgenommen oder die Verknüpfung als Verknüpfung abgelegt; beides ist zulässig, muss aber getestet sein.
3. **Überschreiben nur nach Rückfrage**: Jedes Überschreiben einer vorhandenen Datei oder eines Ordners außerhalb des eigenen Arbeitsbereichs braucht eine ausdrückliche Bestätigung (Fenster) oder eine ausdrückliche Option (Kommandozeile). Das gilt für Archive, Ablagen, Steckbriefe, Audio, Verknüpfungen, Konfiguration und Ausnahmeliste.
4. **Nichts löschen, was nicht dem Programm gehört**: Honigtopfen löscht nur, was es selbst in diesem Lauf angelegt hat (Arbeitsordner, halbe Dateien). Alte Pakete, Ordner der Webseite, Installationsreste früherer Läufe werden nie gelöscht. Alte Installationen werden nur umbenannt.
5. **Atomare Schreibvorgänge**: Jede Datei, die ein anderer Prozess lesen könnte (Archiv, ZIP, Steckbrief, Audio, Konfiguration, Ausnahmeliste, Register, Verknüpfung), wird zuerst unter einem vorläufigen Namen im selben Ordner geschrieben, ausgeschrieben und dann umbenannt. Nach einem Abbruch liegt nie eine halbe Zieldatei dort.
6. **Keine Geheimnisse an Dritte**: Weder KI-Anfragen noch Übertragungen noch Protokolle enthalten Geheimnisse (F16, F18, F21). Zugangsdaten für Dienste kommen nur aus Umgebung oder geschützten Dateien außerhalb des Projekts.
7. **Minimale Rechte**: Die geschriebenen Dateien haben nur die nötigen Rechte; Dateien mit Zugangsdaten (Dienstzugang) werden mit Rechten nur für den Benutzer angelegt; Honigtopfen warnt, wenn eine vom ihm gelesene Schlüsseldatei für andere lesbar ist.
8. **Ausführung fremden Codes**: Honigtopfen führt den Code des Projekts beim Bau nie aus. Abhängigkeits- und Namensanalyse geschehen rein lesend durch Syntaxanalyse. Nur der Probelauf (F12.4) führt den Installer und den Starter aus; die Probe des Starters ruft den Einstieg nicht als Programm auf, sondern prüft nur das Übersetzen und das Auffinden.
9. **Eingaben nie als Befehle**: Werte aus Namen, Pfaden und Texten werden nie unquotiert in Befehle oder Skripte eingesetzt. Der Test mit Sonderzeichen im Namen (F13) ist Pflicht.
10. **Bekannte Muster nicht umgehen**: Die Geheimnisprüfung darf nicht durch Dateiendung, Dateigröße, Kodierung oder Archivierung umgangen werden können, soweit dies technisch möglich ist; was nicht prüfbar ist, wird gemeldet (5.2). Archive im Quellordner werden ausgeschlossen (2.3).

### 8.4 Protokollierung

Jede Werkzeugdatei und jeder Programmteil von Honigtopfen hat Fehler-Logging über das Protokollverfahren der Programmiersprache (F21). Kein Teil schluckt Fehler ohne Eintrag.

### 8.5 Wartbarkeit und Test

- Logik und Oberfläche sind getrennt; die Logik ist ohne Fenster ausführbar und testbar.
- Alles, was Zeit, Netz, Sprachdienst, KI, Schreibtisch, Benutzerordner und Webseiten-Ablage berührt, ist über Konfiguration/Schnittstellen austauschbar, damit Tests ohne Netz und ohne den echten Benutzerordner laufen.
- Eine ausführliche Dokumentation für Ersteller (Kurzanleitung) und für Entwickler (Beschreibung der Schnittstellen, Formate, Entscheidungen) liegt bei.
- Alle Entscheidungen, bei denen dieses Heft schweigt oder zwei Pflichten sich widersprechen, werden vom Umsetzer in einer Entscheidungsliste mit Begründung festgehalten.

### 8.6 Leistung

Ein Bau eines Projekts mit 1000 Dateien und 50 Megabyte Text ohne Netzschritte soll auf durchschnittlicher Hardware in unter 60 Sekunden fertig sein. Die Oberfläche reagiert während des Baus innerhalb einer Sekunde auf Eingaben.

---

## 9. Abnahmekriterien

Jedes Kriterium ist ein automatisierter oder protokollierter Test. Tests nutzen echte Dateien in einem Temp-Ordner, einen umgelenkten Benutzerordner und umgelenkte Schreibtisch- und Ablageordner. Der echte Benutzerordner darf nie verändert werden. Netz, echte Sprachdienste und echte KI werden durch Attrappen ersetzt; zusätzlich ist zu belegen, dass ohne Attrappe kein Netzaufruf stattfindet.

### 9.1 Quellen, Auswahl, Namen (F1 bis F5)

1. Ein Aufruf mit genau einem Ordner baut im Projektmodus; mit zwei Dateien im Einzelmodus. Die Meldung nennt den Modus.
2. Ein Aufruf mit einem Ordner und einer Datei gemischt endet mit Fehler, Rückgabewert 2, ohne dass etwas angelegt wird.
3. Ein nicht vorhandener Pfad endet mit Fehler, Rückgabewert 1 und Nennung des Pfads; im Temp-Bereich bleibt nichts liegen.
4. Eine Probe-Quelle enthält je eine Datei oder einen Ordner aus jeder Ausschlussklasse von 2.1, 2.3, 2.4, 2.5, 2.6, 2.7: Das fertige Archiv enthält keine davon, das Protokoll nennt jede mit Grund.
5. Ein Ordner namens wie ein Git-Ordner mit anderem Namen (enthält `HEAD` und `objects`) wird erkannt und ausgelassen.
6. Eine Quelltextdatei mit einem verdächtigen Namensteil (zum Beispiel `schluessel.py`, `zugangs_helfer_credentials.py`) ohne Geheimnis im Inhalt kommt mit; dieselbe Datei mit einem echten Schlüsselwert führt zum Abbruch.
7. Eine Einstellungsdatei (`einstellungen.json`) bleibt draußen; ein Archiv (`daten.tgz`) im Quellordner bleibt draußen.
8. Eine ausdrücklich genannte Datei im Einzelmodus, die eine Ausschlussregel trifft, bricht den Bau ab und nennt Datei und Grund. Zwei Dateien gleichen Namens aus verschiedenen Ordnern brechen den Bau ab.
9. Ein Code-Index-Ordner und eine Datei über 50 MB werden erkannt, ausgelassen und gemeldet.
10. Ein ausführbares Hilfsprogramm der erlaubten Liste kommt mit; ein selbst gebautes Programm (mit Spur eines Bauwerkzeugs) nicht; ein nirgends genanntes Programm nicht; ein genanntes unbekanntes kommt mit und wird gemeldet.
11. Der Einstieg wird in dieser Reihenfolge gefunden: Option, Steckbrief des Projekts, Vermutung; ein ausgeschlossener oder fehlender Einstieg ergibt einen Fehler; ein Einstieg in einem Unterordner wird mit Schrägstrich gespeichert.
12. Kurzname, Netzname und Version: Tabelle aus mindestens zehn Eingaben (Umlaute, Leerzeichen, Sonderzeichen, leer, über 50 Zeichen, Markenkürzel vorn, Unterstriche) ergibt genau die in F5 beschriebenen Werte. Ungültige Version → Fehler vor dem Bau.

### 9.2 Abhängigkeiten (F6)

13. Ein Projekt mit Importen aus der Standardbibliothek, eigenen Modulen, relativen Importen und fremden Paketen erzeugt eine Liste nur mit den fremden Paketen und den zugeordneten Namen (`PIL→pillow`).
14. Ein per Unterprozess („Modul ausführen“) aufgerufenes Modul wird erkannt.
15. Ein unbekannter Importname landet nicht in der Liste, sondern in der Meldung.
16. Bringt das Projekt eine eigene Liste mit, bleibt sie unverändert; fehlende Pakete werden als Hinweis genannt.
17. Die Zusatzliste wird nur im Paket angehängt; die Projektdatei bleibt bit-gleich.
18. `tkinter` im Quelltext setzt die Markierung im Manifest.

### 9.3 Prüfung blank (F7 bis F9, Abschnitt 5)

19. Für jede Fund-Art aus 5.3 gibt es eine Testdatei mit einem erfundenen, aber richtig geformten Wert; jede wird gefunden (Datei, Zeile, Art), kein Wert erscheint in Meldung oder Protokoll (Suche nach dem Wert im gesamten Ausgabetext und in allen Protokollen).
20. Für jede Regel aus 5.4 gibt es einen Gegenfall (Platzhalter, Umgebungsvariablenname, Pfad, Aufruf, Satz, `password_input` im Quelltext), der **keinen** Fund ergibt.
21. Die drei Pfadformen aus 5.5 werden gefunden; die allgemeinen Namen und Platzhalter nicht.
22. Eine Zeile mit Geheimnis und Pfad meldet nur das Geheimnis.
23. Eine Binärdatei und eine Datei über 3 000 000 Bytes werden als nicht prüfbar gemeldet, ohne Abbruch.
24. Ein Geheimnis in der Quelle bricht den Bau ab (Rückgabewert 3), es entsteht kein Archiv, der Arbeitsordner ist gelöscht, die Meldung enthält den Abhilfetext.
25. Ein persönlicher Pfad bei „nur für mich“ ohne Neutralisieren bricht ab; mit Neutralisieren wird er im Paket durch `benutzer` ersetzt, die Quelldatei bleibt bit-gleich (Prüfsumme vorher/nachher), die Meldung nennt Datei und Anzahl.
26. Bei „Webseite“ und „beides“ ist die Neutralisierung ohne Zutun aktiv; mit „Pfade behalten“ bricht der Bau ab.
27. Eine absichtlich nach dem Bau in das Archiv eingeschleuste Datei mit Geheimnis (Test manipuliert den Bau zwischen den Schritten) wird von der Endkontrolle gefunden, das Archiv gelöscht, Rückgabewert 3.
28. Das Gleiche gilt für die ZIP des Webseiten-Aufbaus.
29. Ausnahmeliste: Ein Eintrag mit passendem Hash lässt den Fund zu und meldet ihn mit Begründung; wird die Zeile um ein Zeichen geändert, gilt der Fund wieder; ein Eintrag für ein anderes Projekt oder eine andere Zeilennummer wirkt nicht; eine kaputte Liste ergibt eine Warnung und keine Ausnahmen; fehlt die Liste, passiert nichts.
30. Neutralisieren erhält Zeilenenden und Rechte der Datei; eine nicht als UTF-8 lesbare Datei wird nicht verändert und als Fund behandelt.

### 9.4 Zielwahl (F10)

31. Ohne Wahl (Abbrechen im Fenster, ungültige Zahl im Terminal, kein Terminal): Rückgabewert 2, Meldung „Keine Wahl getroffen. Es wurde nichts gebaut.“, kein Archiv, nichts installiert, nichts abgelegt.
32. „Nur für mich“: Installation erfolgt, es entsteht keine Ablage. „Nur Webseite“: Ablage entsteht, keine Installation, keine Verknüpfung. „Beides“: beides.
33. Das Ziel wird vor dem Bau genannt.

### 9.5 Bau, Archiv, Prüfungen (F11, F12)

34. Das tar.gz hat als obersten Eintrag `<Kurzname>-<Version>`, alle Einträge Besitzer root, Kennung 0, Ordner 755, Installer/Starter/Deinstaller 755, Sonstiges 644; kein Eintrag mit absolutem Pfad, `..` oder Verknüpfung nach außen.
35. Das Manifest ist gültig (alle Felder), listet jede Datei mit richtiger Größe und Prüfsumme (Test berechnet sie unabhängig neu) und enthält keinen Benutzernamen und keine absoluten Pfade (Suche).
36. Die Prüfsummen-Datei neben dem Archiv stimmt.
37. Ändert der Test ein Byte in einer entpackten Datei, bricht der Installer vor dem Kopieren mit Meldung ab, und es wurde nichts angelegt.
38. Eine Python-Datei mit Syntaxfehler in der Quelle verhindert die Auslieferung; die Meldung nennt die Datei.
39. Wird der Bau nach der Hälfte abgebrochen (Test löst Abbruch aus), liegt weder ein Arbeitsordner noch ein halbes Archiv herum.
40. Existiert das Zielarchiv, wird ohne Option nicht überschrieben (Kommandozeile Abbruch; Fenster Rückfrage); mit Option wird atomar ersetzt (zu keinem Zeitpunkt fehlt oder halbiert das Archiv, geprüft durch Lesen während des Schreibens).
41. Probelauf: Der Probelauf installiert, startet (Import-Probe), deinstalliert in umgelenktem Benutzerordner; ein absichtlich kaputtes Paket (fehlender Einstieg) fällt durch und das Archiv wird gelöscht.
42. Ein Bau mit 2000 Dateien läuft ohne Fehler durch und meldet Fortschritt.
43. Der Anzeigename `Mein "Test" $(echo x); \`y\`` erzeugt Installer, Starter und Deinstaller, die syntaktisch gültig sind (Skriptprüfung) und beim Ausführen nichts außer Installieren tun (eine Marker-Datei, die der Befehl in `$(…)` anlegen würde, darf nicht entstehen).

### 9.6 Installer, Haftung, Verknüpfung, Deinstallation (F13, F14, Abschnitt 6, 3.2 bis 3.5)

44. Der Installer im Textfall ohne Haftungsbestätigung installiert nichts (Rückgabewert 0, nichts angelegt); mit falscher Eingabe nichts; mit Eingabe „ich stimme zu“ geht er weiter.
45. Der automatisierte Lauf ohne die Option „Haftung akzeptiert“ und ohne Terminal installiert nichts (Rückgabewert 1); mit Option installiert er und vermerkt die Bestätigung in der Ausgabe.
46. Der Fenster-Installer wird durch einen Test-Ersatz für das Fenstersystem geprüft: Der Haftungsdialog hat Text, Haken, „Weiter“ und „Abbrechen“; „Weiter“ ist ohne Haken nicht bedienbar; Abbrechen beendet ohne Änderung; die Reihenfolge der Schritte entspricht 3.2 (aufgezeichnete Reihenfolge der Dialoge).
47. Python älter als 3.9 (Test täuscht Version vor) und fehlendes Python führen zu Fehlermeldung ohne Änderung.
48. Nach der Installation existieren: Programmordner mit allen Dateien (Prüfsummen gleich dem Manifest), Starter, Deinstaller, Register mit Einträgen, Menüeintrag, Schreibtisch-Verknüpfung (falls gewählt); nichts außerhalb des umgelenkten Benutzerordners wurde geschrieben (Vorher-/Nachher-Vergleich des gesamten Testbaums).
49. Die Desktop-Datei ist gültig (Syntax, Pflichtfelder), ausführbar, vertrauenswürdig gekennzeichnet (sofern Werkzeug vorhanden), enthält den Startbefehl mit Anführungszeichen; ein Pfad mit Leerzeichen und einem Prozentzeichen funktioniert. Ein Test führt den dort stehenden Befehl aus und sieht den Einstieg laufen (Testprogramm schreibt eine Marker-Datei).
50. Ohne Schreibtisch-Ordner entfällt die Frage, es entsteht keine Verknüpfung, der Bericht sagt es.
51. Ohne Zusatzpakete entfällt die Frage; mit Zusatzpaketen und abgelehnter Frage gibt es eine Warnung im Abschlussbericht; bei simuliertem Netzfehler endet die Installation mit Warnung statt Fehler und nennt den Befehl zum Nachholen.
52. Ersetzen: Bei vorhandener Installation erscheint die Frage; bei Nein bleibt alles unverändert; bei Ja entsteht ein umbenannter alter Ordner, nichts wird gelöscht, es gibt keine doppelten Verknüpfungen. Eine neuere installierte Fassung löst die Warnung aus.
53. Ein simulierter Fehler mitten in der Installation (Schreibschutz auf dem Menüordner) führt zu Fehlermeldung, Aufräumen des in diesem Lauf Angelegten und Wiederherstellen der alten Installation.
54. Deinstaller: Aus dem falschen Ort gestartet löscht er nichts; am richtigen Ort mit Nein löscht er nichts; mit Ja entfernt er Programmordner, Menüeintrag, Verknüpfung(en); danach prüft er und meldet „vollständig entfernt“; ein künstlich festgehaltener Rest wird namentlich als „NICHT vollständig entfernt“ gemeldet (Rückgabewert 1). Eine fremde Datei mit anderem Inhalt am Verknüpfungsort wird nicht gelöscht. Alte Installationen bleiben und werden genannt.
55. Der Starter schreibt ins Start-Protokoll, reicht Argumente durch, fängt Python-Fehlen ab, setzt Arbeitsordner und Suchpfad richtig (Testprogramm gibt beides aus).
56. **Für-mich-Installation (F14)**: Der Bau mit Ziel „mich“ installiert ins umgelenkte Home, legt Menüeintrag und echte Verknüpfung an (Kriterium 49), ohne Haftungsfenster, und die Ausgabe nennt „Haftungsausschluss entfällt“.
57. Die Anleitung im Paket nennt alle in F13 geforderten Punkte (Stichwortprüfung).

### 9.7 Webseite, Hochladen, KI, Vorstellung (F15 bis F18)

58. Das Ziel „Webseite“ legt in der umgelenkten Ablage `<Netzname>/` mit einer ZIP, Steckbrief und (bei Freigabe) Audio ab; die Namen der Unterordner entsprechen der Konfiguration; ein Lesewerkzeug des Tests findet die erste ZIP und das erste Audio rekursiv.
59. Der Steckbrief hat alle Felder aus 4.5 mit richtigen Werten; die Prüfsumme und Größe stimmen mit der ZIP; der Titel trägt die Marke (und nicht doppelt); ohne Marke fehlt sie ohne Lücke.
60. Existiert der Ordner schon, wird nichts überschrieben und nichts gelöscht (Vorher-/Nachher-Vergleich); mit Option „ersetzen“ wird nur ein Ordner mit Kennung von Honigtopfen erneuert, ein fremder Ordner bricht ab; zusätzliche fremde Dateien im Ordner bleiben.
61. Nicht konfigurierte oder fehlende Ablage: Fehlermeldung mit Hinweis; die Oberfläche bietet „Webseite“ nicht an (Test mit leerer Konfiguration).
62. Im Ablageordner liegen nie: Entwurfstext, tar.gz, Protokoll, Konfiguration (Auflistung nach dem Bau).
63. Die ZIP erhält Ausführungsrechte des Installers (Test liest Rechte aus der ZIP, entpackt und führt den Installer aus).
64. Atomar: Ein Abbruch während des Schreibens der ZIP (Test simuliert) hinterlässt keine halbe Datei am Ziel.
65. KI: Mit Attrappe wird die Beschreibung gesäubert (Auszeichnung entfernt, Länge begrenzt) und in den Steckbrief übernommen, nachdem sie freigegeben wurde; bei Attrappe „Fehler“, „zu kurz“, „abgeschnitten“, „Zeitüberschreitung“, „kein Schlüssel“ läuft der Bau mit dem Rückfall weiter, die Meldung nennt die Quelle der Beschreibung.
66. Die Anfrage an die KI enthält nie mehr als die in F16 genannten Grenzen (Test misst Länge, Dateizahl, Zeilenzahl); enthält die Quelle ein Geheimnis oder einen persönlichen Pfad, wird der Wert nicht gesendet (Test sucht den Wert in der aufgezeichneten Anfrage); bei Geheimnis wird keine Anfrage gesendet.
67. Der Schlüssel des Netzanbieters kommt nur aus der Umgebung; er steht in keiner Datei des Projekts, des Pakets, der Konfiguration, des Protokolls (Suche).
68. Vorstellung: Ohne Freigabe entsteht ein Entwurf neben dem Archiv, keine Audiodatei, und die Meldung nennt die fehlende Freigabe. Mit Freigabe (oder Textdatei) wird die Attrappe der Stimme mit genau dem freigegebenen Text und der Stimme `de-DE-KatjaNeural` aufgerufen (aufgezeichnet), die Datei landet im Audio-Unterordner. Die Stimme aus dem Steckbrief des Projekts überstimmt die Voreinstellung.
69. Der Entwurf enthält die geforderten Teile (Begrüßung, Beschreibung, Fassung/Plattform, Einrichtung mit Haftungsausschluss, Benutzerordner-Hinweis), 100 bis 220 Wörter, und enthält keinen der verbotenen Inhalte (Suche nach „Quelltext“, „Virus“, „Zertifikat“, Tastenkürzeln, Pfaden, Dateinamen der Quelle).
70. Die Textvorbereitung entfernt Auszeichnungszeichen und Bindestriche und lässt Umlaute stehen (Tabellentest).
71. Ausfall der Stimme (Attrappe „Fehler“, zu kleine Datei) ergibt Meldung „Keine gesprochene Vorstellung“, keine Ersatzdatei, das Paket ist trotzdem abgelegt, die Gesamtmeldung sagt „ohne gesprochene Vorstellung“.
72. Eine fertig angegebene MP3 wird geprüft (zu klein, kein MP3-Kopf → abgelehnt) und kopiert.
73. Hochladen: Nur nach Bestätigung; die Attrappe erhält genau die Dateien des Webseiten-Aufbaus und sonst nichts; bei lokalem Ordner sind nachher Größe und Prüfsumme gleich und die Erfolgsmeldung erscheint erst danach; bei Attrappe „Fehler mitten im Upload“ bleibt am Ziel kein halbes Paket, Ergebnis „fehlgeschlagen“; bei bereits vorhandenem Paket wird gefragt; ein Geheimnis in der ZIP (Test schleust es zwischen Ablage und Hochladen ein) verhindert die Übertragung; ohne Ziel ist die Funktion nicht angeboten; ohne Bestätigung wird nie übertragen (Attrappe erhält keinen Aufruf).
74. Nach „Webseite“ allein (ohne Veröffentlichen) lautet die Meldung „Nichts hochgeladen“ und die Attrappe hat keinen Aufruf erhalten.

### 9.8 Bedienung, Konfiguration, Protokoll (F19 bis F23)

75. Der Starter von Honigtopfen selbst: Ein Aufruf mit umgelenktem Zielordner legt eine gültige, ausführbare Desktop-Datei mit richtigem Startbefehl an (der Befehl wird ausgeführt und zeigt die Hilfe bzw. startet das Fenster im Testmodus); bei vorhandener Datei Rückfrage/Abbruch; atomar; Entfernen löscht nur eine Datei, die noch auf Honigtopfen zeigt.
76. Rückgabewerte 0, 1, 2, 3 treten in den vorgesehenen Fällen auf (je ein Test).
77. Nicht interaktiver Modus fragt nie; wo eine Entscheidung fehlt, bricht er mit Hinweis ab.
78. Das Fenster lässt sich ausschließlich mit der Tastatur durchlaufen (Test steuert über Tastaturereignisse; jedes Element erreicht Fokus; Reihenfolge entspricht der Lesereihenfolge); jedes Element hat Name und Beschreibung (Test liest die Zugänglichkeitsschnittstelle aus und findet keine leeren Namen).
79. Der erste Start zeigt das Haftungsfenster; ohne Haken ist „Weiter“ gesperrt; Abbrechen beendet ohne Speichern; nach Bestätigung erscheint es nicht mehr, nach Änderung der Textversion wieder.
80. Zoom: Strg+Plus/Minus/0 (und Zehnerblock-Entsprechungen) ändern in Stufen von 0,1 im Bereich 0,7 bis 3,0, an den Grenzen Fehlerton und keine Änderung, die Stufe wird gespeichert und beim Neustart angewandt; ein ungültiger gespeicherter Wert ergibt 1,0; Dialoge, die später erscheinen, skalieren ebenfalls.
81. Das Fenster zeigt bei Schriftgröße 300 Prozent und bei kleiner Fenstergröße keinen abgeschnittenen Text und kein unerreichbares Element (Test misst Geometrie, Rollbereich erreichbar).
82. Kontrast: Alle Farbpaare des Farbschemas (und des Hochkontrastschemas) erreichen die geforderten Verhältnisse (Test berechnet sie aus der Stilbeschreibung).
83. Die Gestaltung steht nur in der Stilbeschreibung; eine Suche im Quelltext der Oberfläche und in erzeugten Textseiten findet keine Inline-Skripte, Inline-Gestaltung oder Inline-Ereignisbehandlung.
84. Töne: Erfolg und Fehler lösen verschiedene Töne aus (Test fängt die Tonaufrufe ab), immer zusammen mit einer Textmeldung; Abschalten wirkt.
85. Protokoll: Jede Werkzeugdatei hat Protokollierung (Test sucht die Einbindung in jeder Programmdatei von Honigtopfen); ein erzwungener Fehler steht mit Ablaufspur in der Protokolldatei; kein Geheimnis im Protokoll; Rotation bei 1 MB; unbeschreibbares Protokoll führt nicht zum Absturz.
86. Konfiguration: Vorrang Kommandozeile vor Umgebung vor Datei vor Voreinstellung (Tabellentest); beschädigte Datei → Voreinstellungen, Warnung, Datei wird als Sicherung umbenannt; Schlüsselfelder werden abgewiesen; unbekannte Felder bleiben erhalten; ohne Marke gibt es keine Platzhalter oder fest eingebauten Markennamen in Texten (Suche in Ausgaben und im Quelltext von Honigtopfen nach dem Namen früherer Marken ist leer).
87. Das Logo wird kopiert und als Symbol eingetragen; fehlendes Logo bei ausdrücklicher Angabe → Abbruch; aus Konfiguration → Warnung.
88. Der Selbsttest läuft ohne Netz, ohne Eingriff, nur in Temp-Ordnern und liefert ein Gesamtergebnis mit Rückgabewert 0 oder 1.

### 9.9 Sicherheit (Abschnitt 8.3)

89. Ein manipuliertes Archiv mit absolutem Pfad, `..` und Verknüpfung nach außen wird vom Installer und von der Selbstinstallation abgelehnt, bevor etwas entpackt wird; außerhalb der Test-Ordner entsteht nichts.
90. Eine Verknüpfung in der Quelle, die aus dem Projekt herausführt, wird nicht verfolgt und gemeldet.
91. Honigtopfen löscht in keinem Test etwas, das es nicht selbst angelegt hat (Vorher-/Nachher-Vergleich der Test-Bäume nach jedem Szenario, außer den dokumentierten Temp- und Arbeitsordnern).
92. Fremder Code der Quelle wird beim Bau nicht ausgeführt (die Quelle enthält ein Skript, das beim Import eine Marker-Datei anlegt; nach dem Bau existiert sie nicht).
93. Alle Schreibvorgänge nach 8.3.5 sind atomar (Test unterbricht das Schreiben und prüft, dass nie eine halbe Zieldatei liegt).

### 9.10 Durchlauftest: bauen, installieren, prüfen, deinstallieren

94. **Durchlauftest mit echten Dateien in einem Temp-Ordner** (Pflicht, vollständig automatisch):
    1. Test legt im Temp-Ordner ein kleines Beispielprojekt an (mehrere Python-Dateien in Unterordnern, eine Einstellungsdatei, ein Protokoll, ein Betriebsordner, eine Sicherungsdatei, eine Datei mit erfundenem Schlüssel in einer *Kopie* des Projekts für den Negativtest, eine Datei mit persönlichem Pfad, eine Lizenzdatei, ein Logo, ein fremder Import mit bekanntem Paketnamen).
    2. Negativlauf: Bau der Kopie mit Schlüssel → Rückgabewert 3, nichts entstanden.
    3. Hauptlauf: Bau des sauberen Projekts mit Ziel „beides“, Attrappe für KI, Attrappe für Stimme, Freigabe des Entwurfs, umgelenkter Benutzerordner, Schreibtisch und Ablage → Rückgabewert 0.
    4. Prüfung des Archivs: Inhalt gegen Erwartung (Ausschlüsse, Neutralisierung), Manifest, Prüfsummen, Rechte, keine Pfade nach außen.
    5. Prüfung der Ablage: ZIP, Steckbrief, Audio vorhanden, Steckbrief-Werte richtig, ZIP-Inhalt gleich Archiv-Inhalt.
    6. Prüfung der Installation: Programmordner, Register, Menüeintrag, Schreibtisch-Verknüpfung (gültig, ausführbar), Start per Verknüpfungsbefehl führt das Beispielprogramm aus (Marker), Start-Protokoll geschrieben.
    7. Aktualisierung: zweiter Bau mit höherer Version, Ersetzen bestätigt → alter Ordner umbenannt, neuer läuft.
    8. Veröffentlichen gegen die Attrappe und gegen einen lokalen Ordner → Nachprüfung grün.
    9. Deinstallation: Deinstaller entfernt Programmordner, Menüeintrag, Verknüpfungen; Nachprüfung meldet „vollständig entfernt“; die umbenannte alte Fassung bleibt und wird genannt.
    10. Abschlussprüfung: Vergleich des gesamten Testbaums mit dem Anfangszustand; übrig bleiben nur die Dinge, die laut Heft bleiben dürfen (Archive im Ausgabeordner, Ablage, alte umbenannte Installation, Protokolle von Honigtopfen); der echte Benutzerordner wurde nie berührt (Prüfung über eine Überwachung der Schreibzugriffe oder Vergleich vor/nach); kein Netzaufruf fand statt.
    11. Gesamtergebnis wird als Bericht (Text) geschrieben und als Rückgabewert 0 oder 1 gemeldet.

### 9.11 Starter-Abnahme (Anforderung 10)

95. Honigtopfen legt mit seiner Funktion „Starter anlegen“ auf Anforderung einen Starter von sich selbst in einem Testordner an (Kriterium 75).
96. Beim Bau mit dem Ziel „mich“ oder „beides“ entsteht eine echte, startbare Verknüpfung des gebauten Programms auf dem (im Test umgelenkten) Schreibtisch und im Menü (Kriterium 49 und 56). In einer manuellen Abnahme auf einem echten Linux-Desktop (Dokumentation der Prüfung mit Datum und Ergebnis) lässt sich das Programm per Doppelklick auf die Verknüpfung starten, auch mit Tastatur und Screenreader.

---

## 10. Starter und Verknüpfungen (Zusammenfassung der Pflicht)

1. **Honigtopfen selbst** kann einen Starter (Verknüpfung) für sich auf dem Schreibtisch des Benutzers anlegen (F19). Im Test geschieht das in einem Testordner.
2. **Beim Bau** (Ziele „für mich“ und „beides“) wird zusätzlich eine echte, startbare Verknüpfung für das gebaute Programm erzeugt (F14), im Menü und auf dem Schreibtisch.
3. **Beim Empfänger** legt der Installer des Pakets auf Wunsch Menüeintrag und Schreibtisch-Verknüpfung an (3.2).
4. Alle Verknüpfungen sind echte Desktop-Dateien, ausführbar, mit Anführungszeichen um Pfade, mit Register-Eintrag und entfernbar durch den jeweiligen Deinstaller.

---

## 11. Offene Punkte (bewusst dem Umsetzer überlassen)

- Aussehen, Aufbau, Anordnung und Beschriftung aller Fenster außer dem Sinn des Haftungstextes.
- Programmiersprache und Bibliotheken, Aufteilung in Programmteile.
- Namen der Dateien im Paket, Namen der Unterordner der Ablage, Namen der Optionen (nur: dokumentiert und konsistent).
- Wahl des Fenstersystems und der Sprachausgabeschnittstelle.
- Genauer Wortlaut aller Meldungen (der Sinn ist verbindlich).
- Art der Tonerzeugung und konkrete Töne.
- Art des Netzanbieters bei KI und bei Hochladen.
- Gestaltung der Hilfe und der Anleitung (Inhalt: siehe F13).

Widersprüche dieses Hefts oder Lücken entscheidet der Umsetzer begründet und hält sie in der Entscheidungsliste fest (8.5).
