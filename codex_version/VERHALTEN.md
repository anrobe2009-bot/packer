# Verhalten der Originale und verbindliche Spezifikation der Zweitfassung

Gelesene Grundlagen: packer_einfuehrung.py einschließlich ZEIGER,
packer_vorstellung.py, README.md, PACKER_AUFBAU.txt, packer_zoom.txt,
einfuehrung.txt und CLAUDE.md. Für Start und Zoom zusätzlich die betreffenden
Abschnitte von packer.py und für den Aufruf den Starter in packer_pakete.py.
Die Originalmodule werden weder ausgeführt noch importiert.

Diese Fassung bildet die Einführung nach, einschließlich Textgewinnung,
Paketaufbereitung, optionaler Aufnahmen, Webvorstellung, Erststart und Zoom.
Sie baut keinen vollständigen Packer und installiert oder startet keine
fremden Programme. Abweichungen aufgrund der ausdrücklichen Offline-,
Ordner- und Barrierefreiheitsregeln stehen unten. Die Zweitfassung ist
bewusst ein eigenständiges Python-Paket, kein Austauschmodul für den alten
Tkinter-Packer und kein bytegleicher Generator seiner eingebetteten Skripte.

## 1. Drei unterschiedliche Originalwege

**Packer selbst unter Windows:** Die echte Funktion show_splash in packer.py
zeigt beim ersten Start den älteren Zustimmungsbildschirm. Erst ein zunächst
leerer Haken mit dem Text „Ich habe den Hinweis gelesen und nutze das Tool
auf eigene Gefahr.“ aktiviert „Starten“. Schließen beendet den Packer.
Die Aussage lautet: „Dieses Tool ist ausschliesslich fuer die Erstellung
von KI Stammtisch Software. Es wird ohne Gewaehrleistung bereitgestellt.
Nutzung auf eigene Gefahr.“ Programmname Packer, Unterzeile „Build-Tool fuer
KI Stammtisch Software“, Marke KI Stammtisch Cologne und optional Logos.
Diese Definition wird NICHT durch die weiter unten stehende Vorlage ersetzt.
Unter Linux verzweigt der Packer stattdessen zu packer_linux.main.

**Gebautes Windows-Programm:** WRAPPER_TPL ist eine Zeichenkettenvorlage in
packer.py, keine zweite wirksame Definition derselben Python-Funktion.
Der daraus gebaute Wrapper hat einen eigenen Startbildschirm ohne Haken.
Diesen Paketweg verwendet die Zweitfassung, weil er zusammen mit der
anschließenden Einführung die Empfängerführung darstellt. Beide Originalwege
sind hier beschrieben; eine versehentliche Gleichsetzung im Zwischenstand
wurde korrigiert. Die tatsächliche Verknüpfung des Wrappers mit jedem
Bauweg ist nicht Gegenstand dieser Einführung und wurde nicht ausgeführt.

**Linux-Webvorstellung:** packer_vorstellung.py schreibt einen Text über die
Installation. Der darin genannte Haftungshaken gehört zum Linux-Installer,
nicht zum Paket-Startbildschirm. Eine Vorstellung ist kein weiteres Fenster
der Einführung. Die Zweitfassung liefert den Entwurf und die getrennte
Freigabe-/Aufnahmeschnittstelle, jedoch keinen neuen Installer.

## 2. Paket-Startbildschirm im Original

Fenstertitel: „KI Stammtisch Cologne - APP_NAME“. Sichtbar sind, von oben:
optionales großes Logo (sonst „KI STAMMTISCH COLOGNE“), Marke,
Programmname, Autor, „Lizenz: LIZENZ“, Webseite, Haftung und Weitergabe,
Hinweis „Eingabetaste - oder zehn Sekunden warten“, Knopf „Weiter“.
Haftungstext auf dem Bildschirm:

„Dieses Tool wird ohne Gewaehrleistung bereitgestellt. Nutzung auf eigene
Gefahr. Weitergabe erwuenscht - bitte vollstaendig, mit LICENSE.txt und
NOTICE.txt.“

Das Original verwendet ein starres, nicht vergrößerbares Tk-Fenster
480 × 620, dunklen Hintergrund, türkisfarbene Akzente, kleinere graublaue
Nebeninformationen und feste Logo-/Schriftgrößen. Das wird durch flexible
Qt-Layouts ersetzt. Fehlende Logos sind kein Fehler; die Zweitfassung
verwendet dauerhaft den beschrifteten Markenbereich ohne Logo.

Fokus liegt auf Weiter. Knopf, Return, Ziffernblock-Enter, Escape,
Leertaste und Fensterschließen führen alle weiter. Es gibt keinen
Zustimmungshaken. Automatisch geht es nach max(10000, MP3-Dauer + 1000)
Millisekunden weiter. Vorher wird splash.mp3, falls vorhanden, über Windows
MCI abgespielt und deren Länge gemessen. Fehlt sie oder scheitert die
Wiedergabe, bleibt dieser Originalbildschirm still. Weiter beendet die
Aufnahme und schreibt „ok“ in APP_NAME_accepted.flag im Paketordner.
Bei vorhandener Flagge wird der Bildschirm vollständig übersprungen.
Schreibfehler werden im Original verschluckt.

Die beim Bauen erzeugte Splash-Aufnahme hat einen etwas anderen Text:
„NAME. Ein Werkzeug von AUTOR. Lizenz LIZENZ. Dieses Programm wird ohne
Gewährleistung bereitgestellt, die Nutzung erfolgt auf eigene Gefahr.
Mit der Eingabetaste geht es weiter, sonst nach zehn Sekunden von selbst.“
Der Autorsatz entfällt bei leerem Autor; Lizenz standardmäßig MIT,
auch bei leerem Lizenzfeld. Die Webseite und Weitergabe fehlen in diesem
Original-Sprachtext. Die Zweitfassung vereinigt diese sichtbaren und
hörbaren Informationen und sagt wegen der Dauerprüfung „mindestens zehn
Sekunden“. Marke ohne explizite Angaben: KI Stammtisch Cologne,
MIT, https://ki-stammtisch-cologne.de. Ein explizites leeres Markenobjekt
bleibt leer, statt heimlich Robert als Urheber einzusetzen.

## 3. Einführung beim ersten Start im Original

Der generierte Anzeiger einfuehrung_zeigen.py wird vom Starter vor dem
Programmeinstieg aufgerufen. Fehlt einfuehrung.txt, existiert bereits das
Gesehen-Kennzeichen oder scheitert das Lesen/Anzeigen, wird die Einführung
übersprungen und der Starter läuft weiter. Das Original schreibt sein
Kennzeichen unter APPDATA, ersatzweise Home, in
KI-Stammtisch/einfuehrung_NAME.txt. Inhalt „gesehen“, Existenz genügt.

Fenstertitel „Einfuehrung - NAME“, ursprünglich Tk 760 × 560. Es gibt ein
nicht bearbeitbares, umgebrochenes Textfeld und unten den anfangs gesetzten
Haken „Nicht mehr zeigen“ sowie die Knöpfe „Noch einmal“, „Stopp“, „Weiter“.
Die Packreihenfolge des Originals erzeugt nicht zuverlässig eine sinnvolle
Tabfolge; die Zweitfassung legt sie ausdrücklich fest. Nach 80 ms bekommt
„Noch einmal“ den Fokus, nach 400 ms beginnt das Vorlesen.

Noch einmal beginnt den gesamten Text von vorn, bevorzugt einfuehrung.mp3
im angegebenen Programmordner. Ohne MP3 wird System.Speech über einen
unsichtbaren PowerShell-Unterprozess verwendet. Vor der Systemstimme werden
Leerraum sowie die Zeichen =, -, einfache und doppelte Anführungszeichen
bereinigt. Eine MP3 muss nur existieren; ein späterer Audiofehler löst im
Original keinen zuverlässigen Rückfall aus. Wiederholung stoppt zuerst die
vorherige Stimme. Stopp und die globale Leertaste stoppen die Stimme.
Weiter, Return, Escape und Fensterschließen stoppen die Stimme und beenden
das Fenster. Nur bei gesetztem Haken wird „gesehen“ geschrieben.
Ohne Haken erscheint die Einführung beim nächsten Start wieder.
Es gibt hier keinen automatischen Weiter-Timer.

Wenn tkinter nicht geladen werden kann, druckt das Original den Text.
Die Zweitfassung verlangt PySide6 und protokolliert unbehandelte Fehler;
sie bietet kein Konsolenfenster als Ersatzoberfläche.

## 4. Verbindliche Bildschirme und Bedienung der Zweitfassung

Der Automat kennt start, einfuehrung und fertig. Unbekannter Startzustand
zeigt start. Nach Weiter wird start vermerkt und, sofern Text vorhanden
und nicht gesehen, einfuehrung gezeigt; andernfalls fertig. Einführung
endet mit oder ohne Kennzeichen entsprechend dem Haken. Erneutes Weiter
bei fertig bleibt wirkungslos. Getrennte Programmnamen haben getrennte
Kennzeichen. Es wird kein fremdes Programm gestartet.

Eigenständiger Einstieg: `python3 -m codex_version`. Er liest ausschließlich
die lokale ../einfuehrung.txt, bereitet sie wie einen Pakettext mit Name
„packer“ und Bedienhinweis auf und startet den Automaten. Ist der Text leer
oder fehlt er, entfällt die Einführung nach dem Startbildschirm. Der
mitgelieferte Ausgangstext beschreibt das Weitergeben eigener Python-
Programme an Freunde und Familie ohne Programmierkenntnisse.

Qt-Oberfläche: Marken-/Programmtitel, Klartextfeld, vertikal angeordnete
Knöpfe Noch einmal, Stopp, Weiter, Haken und Status. Auf start sind nur
Weiter und das Textfeld bedienbar. Anfangsfokus auf Weiter bzw. Noch einmal.
Tabfolge Einführung: Noch einmal → Stopp → Weiter → Nicht mehr zeigen →
Text → Noch einmal; Umschalt+Tab umgekehrt. Start: Weiter → Text → Weiter.
Alle Bedienfelder haben Name und Beschreibung für Accessibility.
Fokus wird sichtbar markiert, eingeblendet und mit Beschreibung angesagt.
Das Textfeld ist per Maus und Tastatur auswählbar, aber nicht bearbeitbar.
Pfeil-/Bildtasten und Strg+Pos1/Ende erlauben Lesen und Scrollen.

Eingabe und Ziffernblock-Enter lösen auf einem Knopf dessen eigene Aktion
aus; außerhalb eines Knopfes gehen sie weiter. Escape geht immer weiter.
Leertaste auf Noch einmal liest erneut, auf Nicht mehr zeigen ändert sie
den Haken, sonst stoppt sie die Stimme. Auf start führt sie weiter.
Dies löst die Kollision der ursprünglichen globalen Tastenzuordnungen mit
einer vollständig bedienbaren Checkbox und den Wiederholungsknöpfen.
Alt+Pfeiltasten scrollt den gesamten Fensterinhalt seitenweise in der
gewählten Richtung und sagt „Fensterinhalt gescrollt.“ an.
Fensterschließen auf start führt zur Einführung und lässt das Fenster offen;
auf der Einführung beendet es diese. F1 liest die komplette Tastenhilfe.

Nach 400 ms wird vorgelesen; Stopp oder Weiter vorher verhindert diesen
Aufruf. Jede Aktion erzeugt einen sichtbaren Status und eine Sprachmeldung:
„Text wird vorgelesen“ wird durch das eigentliche Vorlesen hörbar;
„Stimme gestoppt.“, „Nicht mehr zeigen: angehakt.“ bzw. „… nicht angehakt.“,
„Weiter zur Einführung.“, „Einführung beendet.“, „Schriftgröße N Prozent.“.
Eine neue Aktionsansage stoppt die vorherige Ausgabe, damit keine zwei
Stimmen zugleich sprechen. Fokusansagen können laufendes Lesen ebenfalls
unterbrechen; Noch einmal beginnt dann von vorn. Vorhandene MP3 wird
bevorzugt, sonst lokale deutsche Qt-Systemstimme. Bei kaputter Aufnahme
folgt die Systemstimme. Fehlende Stimme wird sichtbar und im Log gemeldet.
Unter CWB_STILL=1 wird keine Engine und kein Audio-Gerät geöffnet.

Der Starttimer berücksichtigt die gemessene Aufnahme und wartet zusätzlich
auf eine noch aktive Systemstimme. Benutzer dürfen jederzeit vorher weiter.
Nach Ende sind beide Seitentimer gestoppt, fertig wird genau einmal
signalisiert und das Fenster geschlossen. Der eigenständige Einstieg hält
Qt für die abschließende Ansage am Leben; nach Sprachabschluss endet er,
bei defekter Engine spätestens nach 15 Sekunden. Eine Einbettung steuert
ihren eigenen Programmabschluss über fertig.

## 5. Lokale Textsuche des Originals und der Zweitfassung

1. Nichtleere einfuehrung.txt im Quellordner: außen trimmen, innen unverändert.
2. Nichtleeres Feld einfuehrung aus paket.json: Zeichenkette, außen trimmen.
3. Geeignete Beschreibungsdateien in unten stehender Reihenfolge, wenn der
   aufbereitete Text mehr als 80 Zeichen lang ist; auf 700 Zeichen kürzen.
4. Alphabetisch erste Python-Datei mit geeignetem Moduldocstring über
   80 Zeichen. Leerraum zusammenfassen, auf 700 Zeichen kürzen.
5. Anderer vorhandener Zweitordner: zuerst Beschreibungen nach denselben
   Regeln, dann nichtleere einfuehrung.txt. Kein rekursiver Durchlauf und
   dort keine paket.json- oder Docstring-Auswertung.
6. Sonst leere Zeichenkette. Lesen fehlerhafter Quellen blockiert die
   normalen Alternativen nicht. Die neue Fassung protokolliert Fehler.

Namenspriorität: liesmich, lies_mich, lies mich, readme, read_me, read me,
bedienung, anleitung, handbuch, doku. Erst sämtliche exakten Treffer,
dann sämtliche Treffer mit durch _ oder - getrenntem Präfix. Innerhalb
jedes Namens alphabetisch. Endungen: keine, .md, .txt, .rst, .markdown,
.text. Groß-/Kleinschreibung ignorieren. projekt_README.md passt,
readme_generator.py und anleitung_bauen.txt passen nicht.

Markdown: geschlossene dreifache Backtick-Codeblöcke entfernen. An leeren
Zeilen in Absätze teilen. Ganze Absätze verwerfen, wenn sie mit |, >, ---
oder === beginnen. Sonst zeilenweise diese Formen ebenfalls entfernen.
Überschrift mit # nur behalten, wenn ihr Text mit ? endet; normale
Überschrift entfernen, darunter stehende Antwort behalten. Sternchen,
Unterstriche, Backticks entfernen, Markdown-Link auf Linktext reduzieren,
führende Listenmarkierung entfernen, Leerraum zusammenfassen. Nur Absätze
mit mehr als 25 Zeichen übernehmen. Sobald die Summe ihrer Textlängen 700
übersteigt, abbrechen; die eigentliche Kürzung erfolgt danach.

Kürzen: trimmen; bis zur Grenze unverändert. Im ersten Grenzstück werden
nacheinander „. “, „! “, „? “ und Punkt+Zeilenumbruch gesucht. Die erste
solche Zeichenart, deren letzter Treffer hinter der halben Grenze liegt,
bestimmt das Satzende. Es ist somit nicht zwingend das letzte Satzende.
Sonst letztes Leerzeichen, bei einem einzigen langen Wort hart an der
Grenze. Positive Standardgrenze 700. Die Dokumentation „immer Satzgrenze“
ist deshalb zu stark; die Zweitfassung bildet den tatsächlichen Algorithmus ab.

Das Original verwendet für die Einführung eine einfache Docstring-Regex;
die Webvorstellung verwendet Python-AST. Die Zweitfassung verwendet immer
AST, akzeptiert deshalb auch Shebang/Kommentare vor dem Docstring und
verwirft syntaktisch ungültigen Python-Code. Sie führt ihn niemals aus.

## 6. Pakettext und Aufnahmen

Pakettext: NAME, Zeilenumbruch, genau len(NAME) Bindestriche, Leerzeile,
gekürzte Beschreibung, Leerzeile, Bedienhinweis, abschließender Zeilenumbruch.
Bedienhinweis in der Zweitfassung mit echten Umlauten:
„Dieses Fenster erscheint nur beim ersten Start. Mit der Eingabetaste geht
es weiter. Mit der Leertaste hört die Stimme auf.“

Ohne Text: „Zu diesem Programm liegt keine Beschreibung bei. Näheres steht
in der Datei LIESMICH.md im Programmordner.“ Das Original verwendet an diesen
Stellen teils ae/oe/ue; hörbare neue Texte verwenden echte Umlaute.
Nur die Aufnahme erhält vor dem Kurztext zusätzlich:
„NAME ist installiert und startet jetzt. “. Der Titel und seine
Unterstreichung werden nicht mitgesprochen.

Original schreibe versucht entgegen seiner Modulbeschreibung zuerst eine
KI-Beschreibung über packer_beschreibung. Diese kann im Projekt abgelegt
werden. Erst bei Fehlschlag greift die lokale Suche. In der Zweitfassung
entfällt dieser Weg vollständig: kein Netzwerk, keine Schlüsseldateien,
keine Veränderung der Quellen. Ein expliziter eigener Einführungstext wird
bei der Sammlung nicht gekürzt, bei der Paketaufbereitung aber doch.

Originale Aufnahmeerzeugung: edge-tts beim Bauen, Standardstimme
 de-DE-KatjaNeural, alternativ Feld stimme in paket.json. Bindestriche durch
Leerzeichen ersetzen, Leerraum zusammenfassen. sprich_datei schreibt
ZIEL/einfuehrung.mp3; sprich_text einen freien Zielpfad und legt Eltern an.
Import-, Netzwerk- und Schreibfehler liefern leeren Pfad. Dateien unter
2000 Byte werden gelöscht und als Fehlschlag behandelt. Splash scheitert
entsprechend ohne Bauabbruch. Im Original nimmt schreibe_zeiger die feste
Tkinter-Vorlage als Python-Datei ins Paket auf.

Die neue Fassung erzeugt keinerlei eingebetteten Tkinter-Code. Ihr
komplettes Qt-Paket ist der eigenständige Anzeiger. Aufnahmeerzeugung
verwendet ausschließlich eine ausdrücklich übergebene synchrone Funktion
anbieter(pfad, text, stimme). Ohne Anbieter leeres Ergebnis und Logmeldung,
Textdatei trotzdem vorhanden. Es gibt keinen stillen Download, kein
Edge-TTS und keine künstliche Ersatz-MP3. Die ursprüngliche Größenprüfung
bleibt erhalten; ein gültiger Audio-Codec wird dadurch nicht garantiert.

## 7. Webvorstellung

Beschreibung mit dieser Priorität: expliziter nichtleerer Kurztext;
paket.json beschreibung vor kurz; erste brauchbare README.md, readme.md,
README.txt oder README; zuletzt Moduldocstring der Einstiegsdatei.
Bereinigung: Links/Bilder auf Beschriftung reduzieren, Backticks, Sternchen,
Unterstriche, # und > entfernen, Leerraum zusammenfassen. Für README und
Docstring den ersten Absatz mit mindestens 40 Zeichen wählen; Zeilen mit
#, dreifachen Backticks, |, -, ![ am Anfang ignorieren. Höchstens 420
Zeichen beim README bzw. 300 beim Docstring, an Wortgrenze mit abschließendem
Punkt; fällt die Absatzsuche beim Docstring aus, die ersten 300 bereinigten
Zeichen verwenden. Kein brauchbarer Text: leer.

Vollständiger Entwurf, die Großbuchstaben sind einzusetzende Werte:

„Willkommen bei NAME, einem Werkzeug der KI Stammtisch Cologne Community.
BESCHREIBUNG. NAME ist kostenlos. Auf dieser Seite können Sie das Programm
in Fassung VERSION für Linux herunterladen. So richten Sie es ein:
Entpacken Sie die heruntergeladene ZIP-Datei und starten Sie darin die Datei
installieren Punkt S H. Es öffnet sich ein Fenster, das Sie Schritt für
Schritt durch die Installation führt. Zuerst erscheint ein Haftungsausschluss,
den Sie ausdrücklich bestätigen. Danach fragt der Installer, ob installiert
werden soll, und legt auf Wunsch einen Eintrag im Anwendungsmenü an.
Das Programm wird nur in Ihrem Benutzerordner eingerichtet und verändert
keine Systemdateien. Die Nutzung erfolgt auf eigene Gefahr, ohne
Gewährleistung. Viel Freude mit NAME.“

Beschreibung entfällt, wenn leer; ein zusätzlicher Punkt entfällt bei
vorhandenem ., ! oder ?. Wörter zählen durch Leerraumtrennung. Der Entwurf
ist keine Tatsachenprüfung des fremden Programms. Aufnahme erst nach
expliziter Freigabe, entsprechend den ursprünglichen Optionen
--vorstellung-freigeben oder --vorstellung-text. Die Zweitfassung bietet
hierfür eine Funktion mit freigegeben=False als Standard und erzeugt ohne
Freigabe auch dann keine Aufnahme, wenn ein Anbieter vorhanden ist.

## 8. Zoom, Gestaltung und Speicherung

Originale Hauptoberfläche: Strg+Plus, Strg+=, Strg+Ziffernblock-Plus erhöhen
um 0,1; Minus entsprechend verringern; Strg+0/Ziffernblock-0 auf 1,0.
Grenzen 0,7 bis 3,0. Jede Skalierung bezieht sich auf die ursprüngliche
Schrift je Element, nicht auf die zuletzt vergrößerte Schrift. Neue
Einstellungsfenster werden nachträglich skaliert. Speicher packer_zoom.txt
im Originalordner, aktueller gelesener Inhalt 1.00. Dieser Zoom gehört zur
Packer-Hauptoberfläche, nicht zum generierten Tkinter-Einführungsfenster.

Zweitfassung erweitert die Einführung ausdrücklich um diesen Zoom mit
Anfang und Rücksetzung 1,8 gemäß Nutzerregel. Gespeicherte gültige Werte
0,7–3,0 bleiben erlaubt; NaN, unendliche und unlesbare Werte ergeben 1,8.
Schrift immer von der Ausgangsschrift des aktuellen Qt-Systems berechnen,
auch bei wiederholter Änderung kein kumulativer Fehler. Der Fokus bleibt
und wird in den sichtbaren Bereich gescrollt. Die Vorlage verwendet nur
externe oberflaeche.qss, keine eingebauten Stilzeichenketten und keine
festen Pixelgeometrien. Das Anfangsfenster orientiert sich relativ am
verfügbaren Bildschirm; Innenlayout und Schriften skalieren. Bei wenig
Platz bleiben Inhalte über Scrollflächen erreichbar, einschließlich
horizontaler Scrollmöglichkeit, wenn ein langer Bedientext nicht hineinpasst.
Alle Texte werden als Klartext angezeigt, auch bei enthaltenen HTML-Zeichen.

Farben: Hintergrund #142132, Text #f3f6fb, Textfeld #1c3047,
Knöpfe #254969 mit Weiß, Hover/Pressed #356083 mit Weiß,
Titel #77f2da, Fokus #ffdf75, Rahmen #afc4da. Die definierten Textpaare
und Fokuskontraste werden mit der WCAG-Leuchtdichteformel auf mindestens
4,5:1 geprüft. Aktionen haben zusätzlich Text und/oder Hakenstatus,
nie allein eine Farbcodierung.

Laufzeitdaten ausschließlich in codex_version/laufzeit/ oder einem explizit
übergebenen Unterordner der Zweitfassung. Gesehen-Dateien je Art start und
einfuehrung mit SHA-256 des unveränderten Programmnamens, damit Namen keine
Pfade einschleusen. Zoom in eigener packer_zoom.txt. Schreiben atomar über
eine temporäre Datei im Zielordner, fsync und replace. Fehler bei Zustand
oder Zoom werden geloggt, sichtbar genannt und angesagt; Weiter wird nicht
blockiert. Ein nicht gespeichertes Kennzeichen bedeutet erneutes Zeigen.
Fehlerprotokoll rotierend, 500000 Byte und drei Sicherungen.

## 9. Weitere bewusste Grenzen und Prüfungen

README und PACKER_AUFBAU widersprechen sich beim Vorrang eines vorhandenen
oder mitgelieferten Python. Das betrifft den Packer, nicht die Einführung;
diese Fassung wählt kein fremdes Python aus. Das ältere Verbot einer
Zweitkopie in PACKER_AUFBAU wird für den ausdrücklich beauftragten separaten
Nachbau von der aktuellen Nutzeranweisung aufgehoben.

Die neue Fassung liest keine geschützten Pfade oder Schlüsseldateien,
begrenzt Quellen auf den Projektordner, Ausgaben auf codex_version/ und
verwirft auch Symlinks, deren Ziel diese Grenzen verlässt. Gegen böswillige
gleichzeitige Dateisystemänderungen ist dies keine vollständige Sandbox.
Alle Originaldateien bleiben unangetastet. Die Ergänzung der Landkarte
steht ausschließlich in codex_version/LANDKARTE.md, da keine Datei außerhalb
der Zweitfassung geändert werden darf. wissen/offen.md und tagebuch.md
werden nicht gepflegt.

Tests ausschließlich über tools/tests_still.sh in diesem Ordner, mit
QT_QPA_PLATFORM=offscreen und CWB_STILL=1. Prüfkriterien: Quellenpriorität,
Textaufbereitung, Webentwurf/Freigabe, Speicherfehler, Zustandswechsel,
Tasten, echte Tabfolge, zugängliche Namen/Beschreibungen, Zoom einschließlich
Schriftvererbung, Scrollen, Timer, Sprachsteuerung mit Attrappen, Kontrast
und Startverdrahtung. Keine echten Fenster, kein Ton, kein Netzwerk.
Die Zeilenmessung erfasst Funktionsanweisungen, keine Zweigabdeckung und
keine Modulinitialisierung. Tatsächliches Aussehen, reale Sprach-Engines,
Audio-Codecs, Windows und echte Screenreader bleiben ausdrücklich ungeprüft.
