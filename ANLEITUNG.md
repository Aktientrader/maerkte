# Märkte-App: kostenlos auf iPhone und iPad

Die Seite wird kostenlos bei GitHub Pages veröffentlicht und lässt sich wie eine App auf den Home-Bildschirm legen. Die Einrichtung machst du am besten einmal am Computer.

## Teil 1: Veröffentlichen (kostenlos)

1. Konto bei github.com anlegen (kostenlos).
2. Oben rechts auf "+" und "New repository". Name z. B. `maerkte`, Sichtbarkeit **Public** (für kostenloses Pages nötig), "Create repository".
3. "uploading an existing file" anklicken und diese Dateien hineinziehen: `index.html`, `data.json`, `manifest.webmanifest`, `sw.js`, `update.py`, `icon-180.png`, `icon-192.png`, `icon-512.png`. Dann "Commit changes".
4. Den Ordner für die Automatik anlegen: "Add file", "Create new file", als Namen `.github/workflows/update.yml` eintippen (die Schrägstriche erzeugen die Ordner) und den Inhalt der mitgelieferten Datei einfügen. "Commit changes".
5. Oben auf "Settings", links "Pages". Bei "Branch" `main` und `/ (root)` wählen, "Save".
6. Nach 1 bis 2 Minuten steht dort dein Link: `https://DEINNAME.github.io/maerkte/`

## Teil 2: Auf iPhone und iPad installieren

1. Den Link in **Safari** öffnen.
2. Auf "Teilen" tippen, "Zum Home-Bildschirm", "Hinzufügen".
3. Auf dem iPad genauso.

Wichtig: iOS speichert Daten getrennt für Safari und die Home-Bildschirm-App, und getrennt pro Gerät. Deinen Kurs-Key und dein Planspiel trägst du in der App und auf jedem Gerät einmal ein. Das Planspiel wird nicht zwischen iPhone und iPad abgeglichen.

## Teil 3: Tägliche Analyse automatisch (kostet etwas)

Die Analyse schreibt Claude über die API. Das kostet pro Lauf Geld, rechne mit wenigen Cent bis etwa einem Euro, je nach Modell und Suche. Kosten und Limit stellst du in der Anthropic Console ein.

1. Bei console.anthropic.com ein Konto anlegen, Guthaben aufladen, unter "API Keys" einen Key erzeugen. Setze dort ein Ausgabenlimit.
2. In deinem GitHub-Repository: "Settings", "Secrets and variables", "Actions", "New repository secret". Name `ANTHROPIC_API_KEY`, als Wert deinen Key. Den Key niemals in eine Datei oder einen Chat schreiben.
3. Reiter "Actions", den Workflow "Tägliche Analyse" öffnen, "Run workflow". So testest du es sofort.
4. Klappt der Test, läuft es danach von Dienstag bis Samstag um 05:30 UTC (etwa 6:30 oder 7:30 Uhr deutscher Zeit). Die App holt sich beim Öffnen die neue `data.json`.

Wenn der Lauf fehlschlägt, steht der Grund im Protokoll des Laufs. Typische Ursachen: falscher Key, kein Guthaben, oder die Modellbezeichnung hat sich geändert (stelle sie im Skript `update.py` oder über die Variable `CLAUDE_MODEL` ein).

## Hinweise

- Die Texte sind von einer KI aus Websuchen erzeugt und können Fehler enthalten. Keine Anlageberatung.
- iOS lädt Web-Apps nicht im Hintergrund nach. Neue Daten erscheinen, sobald du die App öffnest.
- Ohne eigenen API-Key für Kurse läuft das Planspiel im Demo-Modus mit simulierten Kursen.
- Ich konnte die Einrichtung nicht auf einem iPhone oder bei GitHub testen. Rechne mit kleinen Anpassungen.

## Profile

Beim Start wählst du ein Profil oder erstellst ein neues (Name, optional eine PIN mit 4 bis 8 Ziffern). Jedes Profil hat sein eigenes Planspiel, seine Watchlist und seinen API-Key. Oben rechts wechselst du das Profil, im Planspiel unter "Kursquelle, API-Key und Profil" löschst du es.

Wichtig: Das sind Profile im Browser, keine Online-Konten. Die Daten liegen nur auf diesem Gerät und werden nicht zwischen iPhone und iPad abgeglichen. Die PIN hält nur Neugierige fern und verschlüsselt nichts. Löschst du die Browserdaten, sind die Profile weg. Echte Konten mit Anmeldung auf jedem Gerät brauchen einen Server (z. B. Supabase).

## Neue Funktionen

- **Spielstand sichern:** Planspiel, Einstellungen und Quiz-Stand lassen sich als Datei oder Text exportieren und auf einem anderen Gerät importieren (Planspiel, "Kursquelle, API-Key und Profil").
- **Warnung vor dem Kauf** bei über 40 % in einer Aktie oder über 60 % in einer Branche.
- **Euro-Anzeige:** Der Wechselkurs wird automatisch geladen oder von Hand eingetragen.
- **Rangliste:** Alle Profile auf demselben Gerät im Vergleich.
- **Orderarten:** Gebühr pro Trade (beim Spielstart), Limit-Käufe und manuelle Dividenden. Limit-Orders werden nur ausgeführt, solange die Seite offen ist.
- **Quiz** mit 20 Fragen, **Sektor-Heatmap** und **Tagesanalyse als Bild teilen**.
- Das Update-Skript liefert nun auch die Sektor-Zahlen (`sectors`).

## Bedienung

- **Schnellsuche:** Lupe oben rechts oder Taste `/` (am Computer auch Strg+K). Sucht Firmen, Symbole und Bereiche. Von dort geht es direkt zum Chart oder zum Handeln.
- **iPhone:** Unten gibt es eine Tab-Leiste, weitere Bereiche stehen unter "Mehr".
- **Hinweise** erscheinen als kurze Meldung unten statt in einer Statuszeile.
- **Startseite** zeigt dein Depot oder einen Einstieg ins Planspiel und eine kurze Einführung für neue Profile.

## Experten-Stimmen

Der Tab "Experten" zeigt, welche Analysten, Moderatoren und Videos oder Podcasts welche Aktien wie einschätzen (Kauf, Neutral, Skeptisch), mit Kursziel, kurzer Begründung und Link zur Quelle. Filter nach Einschätzung, Quelle und Aktie, dazu ein Überblick je Aktie.

Wichtig: Videos und Podcasts hört die Seite nicht ab. Die Einträge stammen aus Artikeln und Zusammenfassungen, die verlinkt sind. Das ist eine kleine Auswahl und kein Marktdurchschnitt. Unter "Eigene Notizen" trägst du selbst ein, wer was gesagt hat. Die Seite merkt sich den Kurs von heute und zeigt später, wie die Aktie seitdem gelaufen ist.

Das tägliche Update-Skript (`update.py`) füllt die Expertenliste mit auf. Es darf nur belegte Aussagen mit Link eintragen, prüfe die Einträge trotzdem stichprobenartig.

## Aktien-Check

Im Tab "Aktien-Check" gibst du eine Aktie ein, die du kaufen willst. Du bekommst:
- **Wichtige Termine:** Quartalszahlen (mit Finnhub-Key automatisch, sonst Hinweis), gespeicherte Ereignisse und die nächsten Markttermine.
- **Schwankungsspanne:** Wie weit der Kurs in 1 Woche, 1 Monat und 3 Monaten statistisch nach oben oder unten gehen kann, berechnet aus den letzten rund 100 Handelstagen.
- **Einschätzung:** Schwankungsrisiko (niedrig bis sehr hoch), möglicher Verlust in einem schlechten Monat oder Quartal, Pro und Contra, Experten-Stimmen.

Wichtig: Die Spanne ist eine Statistik und keine Prognose. Der Kursverlauf braucht Twelve Data, Alpha Vantage oder Financial Modeling Prep, der Gratis-Tarif von Finnhub liefert keinen. Im Demo-Modus sind Kurs und Verlauf simuliert. Pro, Contra und Ereignisse gibt es nur für Aktien in `stockinfo` (aktuell NVDA), das tägliche Update-Skript kann sie für die Aktien der Expertenliste ergänzen.

## Weltlage und Deutschland

In der Analyse stehen zwei neue Bereiche. "Weltlage" erklärt aktuelle Nachrichten (Nahost, Zölle, Zinsen, KI, Asien) und welche Branchen eher Rückenwind oder Gegenwind haben. "Deutschland" zeigt DAX-Gewinner und Verlierer des Monats mit Gründen. Deutsche Aktien findest du in Suche und Aktien-Check mit der Endung .DE (z. B. SAP.DE). Gratis-Kursanbieter liefern für deutsche Werte oft keine Daten, dann bleibt der Chart. Das Update-Skript füllt die Felder `de` und `news` nicht automatisch, sie müssen ergänzt werden.

## Gemini statt Claude für das tägliche Update

`update.py` nutzt Google Gemini mit Google-Suche, sobald das Repository-Secret `GEMINI_API_KEY` gesetzt ist (Settings, Secrets and variables, Actions, New repository secret). Ohne dieses Secret wird `ANTHROPIC_API_KEY` verwendet. Das Modell stellst du mit der Variable `GEMINI_MODEL` ein (Standard `gemini-2.5-flash`). Den Key niemals in `index.html` oder `data.json` schreiben: Die Seite ist öffentlich, jeder könnte ihn lesen und auf deine Kosten nutzen.

## Trefferquote und Lernen

Beim täglichen Update speichert `update.py` jede Idee im News-Tab und jede neue Expertenaussage (der letzten 3 Tage) mit dem Kurs von damals (Yahoo Finance, ohne Key). Nach `TRACK_DAYS` Tagen (Standard 5) wird der Kurs erneut geholt. Kauf-Tipps zählen als Treffer, wenn die Aktie besser als der S&P 500 lief, Meiden-Tipps, wenn sie schlechter lief. Bei bewerteten Tipps schreibt das Modell einen Rückblick (per Websuche), und bei Fehlschlägen eine Lehre. Die letzten 12 Lehren werden jeden Tag der Analyse mitgegeben. Die Ergebnisse stehen im Tab "Trefferquote" unter "Mehr".

Grenzen: Das Modell lernt nicht im technischen Sinn, es bekommt nur die Lehren als Text. Mit wenigen Tipps ist die Quote Zufall. Erklärungen sind Deutungen, keine Beweise. Fällt der Yahoo-Abruf aus, wird der Tipp später bewertet. Die Startdaten haben noch keinen Einstiegskurs, er wird beim ersten Lauf gesetzt (nicht der Kurs vom 2.12.).

## Steuern, Gebühren und Spread im Planspiel

Beim Spielstart stellst du ein: Gebühr pro Trade, Gebühr in Prozent vom Kurswert, Spread (Aufschlag beim Kauf, Abschlag beim Verkauf, je zur Hälfte) und die Steuer (Abgeltungsteuer 26,375 %, also 25 % plus Soli, ohne Kirchensteuer) mit Freibetrag (Standard 1.000). Die Steuer wird bei Verkäufen und Dividenden vom Bargeld abgezogen und auf alle Gewinne und Verluste zusammen berechnet. Ein Verlust senkt die Steuer, auch rückwirkend (Erstattung). Das ist vereinfacht: Der Freibetrag gilt für das ganze Spiel und nicht pro Jahr, die Kaufgebühr mindert den Gewinn nicht, Dollar werden wie Euro behandelt, und Kirchensteuer, Teilfreistellung bei Fonds und Verlusttöpfe für Aktien und Sonstiges sind nicht abgebildet. Alte Spielstände bleiben unverändert (ohne Steuer und Gebühren), erst ein neues Spiel nutzt die neuen Einstellungen.

## KI-Einschätzung im Aktien-Check (Gemini)

Im Tab "Aktien-Check" erscheint unter jeder geprüften Aktie eine KI-Einschätzung: Zusammenfassung, Termine, Pro und Contra, Analystenstimmen, mögliche Kursspanne, Risiken, Urteil und Quellen. Sie nutzt Gemini mit Google-Suche. Den Gemini-Key trägst du in der App unter "Gemini einrichten" ein (nur dort, pro Profil und Gerät). Er wird nur im Browser gespeichert, nicht in der Seite. Ergebnisse werden pro Aktie und Tag zwischengespeichert, "Neu erstellen" fragt noch einmal an. Das Modell (Standard `gemini-2.5-flash`) kannst du im selben Feld ändern. Im Claude-Vorschaufenster funktioniert es nicht, weil dort Internetzugriffe blockiert sind, nur in der installierten App. Der Key liegt im Browser auf dem Gerät: Nutze einen Key mit Ausgabenlimit und gib ihn nie weiter.

## Wischen, Ziehen und iPad

Auf iPhone und iPad wechselst du mit einem Wisch nach links oder rechts zwischen den Bereichen (Reihenfolge wie im Menü). Das Wischen ist abgeschaltet auf Charts, Tabellen, Eingabefeldern, dem Kursband und geöffneten Fenstern, und am äußersten Bildschirmrand (dort geht in iOS "Zurück"). Ziehe oben auf der Seite nach unten, um neu zu laden und frische Daten zu holen. Auf dem iPad gibt es jetzt ebenfalls die Tab-Leiste unten.

## Modellwechsel und Dauerbetrieb

Fällt ein Gemini-Modell aus (Limit leer, Modell abgeschaltet, Fehler), probieren `update.py` und die Einzelanalyse in der App automatisch das nächste: erst `gemini-2.5-flash`, dann `gemini-2.5-flash-lite`, `gemini-2.5-pro`, `gemini-2.0-flash`, danach alle weiteren verfügbaren Flash-Modelle laut Google. Eigene Reihenfolge: Variable `GEMINI_MODELS` (mit Komma getrennt) in GitHub unter Settings, Secrets and variables, Actions, Variables. GitHub schaltet geplante Läufe nach 60 Tagen ohne Änderungen im Repository ab. Der Workflow macht deshalb einen Leer-Commit, falls 30 Tage nichts passiert ist. "Für immer" kann niemand garantieren: Wenn Google den Key sperrt, alle Modelle abschaltet oder das Gratis-Limit streicht, scheitert der Lauf, GitHub schickt dann eine E-Mail über den fehlgeschlagenen Lauf.

## Verbindungen und Design

Oben rechts in der Leiste (iPhone: unter "Mehr") steht der Tab "Verbindungen". Er zeigt, welche Dienste verbunden sind (Kurs-API, Gemini, Euro-Kurs, TradingView, Tagesanalyse), maskiert die Keys (nur die letzten 4 Zeichen), testet jede Verbindung einzeln oder alle auf einmal und listet die letzten Läufe von GitHub Actions mit Link zum Protokoll. Der Punkt am Symbol ist grün, orange (etwas fehlt) oder rot (Fehler). GitHub-Secrets kann die App nicht lesen. `update.py` schreibt deshalb in `data.json` unter `meta`, ob Gemini oder Claude gelaufen ist, mit welchem Modell und ob mit Websuche.

Das Design ist jetzt neutral im Stil von Liquid Glass (Graphit statt Blau, keine farbigen Leuchtflächen). Die Akzentfarbe stellst du im Tab "Verbindungen" ein: Graphit, Indigo, Lila, Orange, Mint oder wieder Blau.

## Podcasts

Der Tab "Podcasts" (auf dem iPhone unter "Mehr", dazu ein Hinweis oben in der Analyse) zeigt, was aktuelle Finanzpodcasts sagen: Fazit, Themen, Termine, Ideen, Widersprüche zwischen den Quellen und Links zu den Folgen. Die Folgen schreibt Claude im Chat mit dem Konnektor Scriptivox ab (Apple-Podcasts- oder MP3-Links, keine Spotify-Links; Gratis-Tarif 3 Folgen pro Tag, höchstens 30 Minuten). Die Auswertung steht in `data.json` unter `podcasts`. Das tägliche Update überschreibt sie nicht. Neu erstellen: im Chat "Podcasts auswerten" sagen.

Hinweis: Arbeiten zwei Claude-Sitzungen gleichzeitig am Repository, kann eine die Änderungen der anderen überschreiben. Lass Änderungen an `index.html` möglichst nur in einer Sitzung laufen.

## Das Bot-Duell

- **Drei Bots:** Vorsichtig, Ausgewogen und Mutig führen je ein eigenes Depot mit virtuellem Geld und echten Kursen (Yahoo Finance, Xetra bis 15 Minuten verzögert). Jeder hat eigene Grenzen und lernt nur aus seinen eigenen Trades. Kein Broker, kein Echtgeld. Die Grenzen stehen oben in `bot.py` unter `PROFILE`.
- **Wann:** Montag bis Freitag stündlich von 08:17 bis 20:17 UTC (`.github/workflows/bot.yml`). Bei jedem Lauf werden Stops und Ziele geprüft, höchstens zwei Bots entscheiden neu.
- **Startgeld setzen:** Auf GitHub unter Actions, "Bot-Depot", "Run workflow". "Neu starten", den Bot und den Betrag wählen. Dort gibt es auch "Geld einzahlen", "Pause", "Weiter" und "Wochenbericht" (Zwischenstand).
- **Quartalszahlen:** Termine kommen von Yahoo. Vorsichtig kauft 7 Tage davor nicht und verkauft am Tag davor, Ausgewogen kauft 3 Tage davor nicht, Mutig nur mit halber Größe. Bei geschätzten Terminen gelten 2 Tage mehr.
- **Kosten:** 1 Euro pro Order, Spread 0,05 bis 0,4 % (US-Aktien 0,1 % mehr), Abgeltungsteuer 26,375 % über 1.000 Euro Freibetrag mit Verlustverrechnung.
- **Lernen:** Nach jedem Verkauf schreibt Gemini auf, woran es lag. Daraus werden Regeln, die spätere Trades bestätigen oder widerlegen. Arten von Trades mit Verlust werden kleiner gehandelt (50 bis 125 % der Größe).
- **Wochenbericht:** Samstags, bei einem Ausfall spätestens am Montag. Die Zahlen rechnet der Code, nur der Text kommt vom Modell.
- **Fragen:** Im Reiter Bot unter "Fragen". Die Antwort kommt immer aus den gespeicherten Notizen in `bot.json`, mit Gemini-Key im Browser ausführlicher.
- **Mitteilungen:** In ntfy die Themen mit der Endung `-bot` (Trades) und `-woche` (Wochenbericht) abonnieren.
- **Dateien:** `bot.json` enthält alle Depots. `form.py` prüft die Tagesdaten, damit ein falsches Feld die Seite nicht mehr lahmlegt.
