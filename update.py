"""Erzeugt jeden Tag eine neue Analyse und schreibt data.json.
Benötigt die Umgebungsvariable ANTHROPIC_API_KEY. Nur Standardbibliothek."""
import time, json, os, re, sys, urllib.request, urllib.parse, datetime

MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")
TODAY = datetime.date.today()
TAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MONATE = ["", "Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
heute = f"{TAGE[TODAY.weekday()]}, {TODAY.day}. {MONATE[TODAY.month]} {TODAY.year}"

prev = json.load(open("data.json", encoding="utf-8"))
template = {k: v for k, v in prev.items() if k not in ("history", "track")}

PROMPT = """Heute ist @@HEUTE@@. Recherchiere per Websuche den letzten US-Börsenhandelstag (Schlusskurse S&P 500, Nasdaq Composite, Dow, Nasdaq 100), die größten Gewinner und Verlierer mit Gründen, Zinsen, Makrodaten, Sektoren und die Termine der nächsten Tage.
Antworte NUR mit einem JSON-Objekt, ohne Text davor oder danach, mit genau denselben Schlüsseln und derselben Struktur wie diese Vorlage (Texte auf Deutsch, keine langen Gedankenstriche, sachlich, Quellen im Text nennen, Zwischenstände kennzeichnen, keine Anlageberatung):
- date: Datum des Handelstags, z. B. "Freitag, 6. November 2026"
- updated: "@@UPDATED@@"
- indices, drawdown, tl, summary, today (3 bis 4 Punkte), movers (8 Einträge mit Grund), report (5 bis 6 Abschnitte mit je 2 bis 3 Absätzen), scenarios (3), calendar, risks
- sectors: Liste aller 11 S&P-500-Sektoren (Felder n und p, Veränderung in % im Berichtszeitraum), sectorsNote: Zeitraum und Quelle. Nur belegte Zahlen, sonst leere Liste.
- experts: Objekt mit note, updated und items. Jeder Eintrag in items hat die Felder who, kind (Analyst, Video, Podcast oder Artikel), sym, tv (Symbol mit Börse, z. B. NASDAQ:NVDA), stance (Kauf, Neutral oder Skeptisch), t (Kursziel als Zahl oder null), date, why, src, url. Nur Einschätzungen, die du in den gesuchten Quellen mit Link belegen kannst, jeden Eintrag mit url. Videos und Podcasts nicht erfinden: nur über Artikel oder Zusammenfassungen belegte Aussagen, paraphrasiert statt zitiert. Bei Anthropic-Bezug den Interessenkonflikt vermerken (Anthropic stellt Claude her).
- feed: Objekt mit updated, note und den Listen items und ideas. items: 6 bis 8 aktuelle Nachrichten der letzten 24 Stunden aus belegten Quellen (Felder t, src, h, sum, mood = pos, neg oder neu, prio = 3 sehr wichtig für Anleger, 2 normal, 1 Randthema, höchstens 2 Einträge mit 3, tk = Liste mit Börsensymbolen wie NASDAQ:NVDA). ideas: 4 bis 6 Aktienideen. Wähle die Kandidaten aus, die du nach der Recherche wirklich für am aussichtsreichsten hältst, jede Größe und Börse, nicht nur große bekannte Aktien und nicht nur die Tagesgewinner. Höchstens 1 bis 2 davon Eher meiden. Felder sym, tv (Symbol mit Börse, z. B. NASDAQ:NVDA oder XETR:SAP), call = Kaufidee prüfen, Beobachten oder Eher meiden, why (mit Beleg aus der Recherche), risk. Nutze die Lehren aus früheren Fehlern. Keine Kaufempfehlung, immer ein Risiko nennen. X/Twitter wird nicht ausgewertet, nur Nachrichtenseiten.
- de: DAX-Überblick mit updated, summary, winners, losers (Felder n, p, why, s mit Symbol wie XETR:SAP), nur belegte Zahlen. news: Weltlage mit updated, note, items (h, reg, dir, what, up, down, tk).
- longterm, radar, media, videos, ticker: unverändert aus der Vorlage übernehmen
Erfinde keine Zahlen. Wenn du einen Wert nicht findest, lass ihn weg oder kennzeichne ihn.
Vorlage:
@@VORLAGE@@"""
updated = f"{TODAY.day}. {MONATE[TODAY.month]} {TODAY.year}"
prompt = PROMPT.replace("@@HEUTE@@", heute).replace("@@UPDATED@@", updated).replace("@@VORLAGE@@", json.dumps(template, ensure_ascii=False))

GEMINI = os.environ.get("GEMINI_API_KEY", "").strip()



# ---- Material ohne Websuche: Kurse und Schlagzeilen aus offenen Quellen ----
import html as _html, xml.etree.ElementTree as ET, concurrent.futures as _cf, csv, io
NOSEARCH = os.environ.get("GEMINI_SEARCH", "auto").lower() in ("off", "0", "no", "aus")
_CTX = None
_PCT = {}
UA = {"User-Agent": "Mozilla/5.0 (compatible; maerkte-update)"}

def _get(u, to=25):
    u = urllib.parse.quote(u, safe=":/?&=+%~,;@!$*()'-._#")
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=to) as r:
        return r.read().decode("utf-8", "ignore")

def _closed(rows):
    """Lässt den heutigen, noch laufenden Handelstag weg (US-Schluss 21 Uhr UTC), damit nur Schlusskurse zählen."""
    now = datetime.datetime.now(datetime.timezone.utc)
    if now.hour < 21 and rows and rows[-1][0] == now.date().isoformat():
        return rows[:-1]
    return rows

def _closes_yahoo(sym):
    d = json.loads(_get("https://query1.finance.yahoo.com/v8/finance/chart/" + urllib.parse.quote(sym) + "?range=10d&interval=1d"))
    r = d["chart"]["result"][0]
    ts, cl = r["timestamp"], r["indicators"]["quote"][0]["close"]
    rows = [(datetime.date.fromtimestamp(t).isoformat(), c) for t, c in zip(ts, cl) if c is not None]
    return _closed(rows)

def _closes_stooq(sym):
    rows = []
    for ln in csv.DictReader(io.StringIO(_get("https://stooq.com/q/d/l/?s=" + urllib.parse.quote(sym) + "&i=d"))):
        try: rows.append((ln["Date"], float(ln["Close"])))
        except Exception: pass
    return _closed(rows)

def _quote(item):
    name, ys, ss = item
    for fn, s in ((_closes_yahoo, ys), (_closes_stooq, ss)):
        if not s: continue
        try:
            rows = fn(s)
            if len(rows) >= 2:
                (d1, c1), (d0, c0) = rows[-1], rows[-2]
                _PCT[name] = (c1 / c0 - 1) * 100
                return f"{name}: {c1:.2f} ({(c1/c0-1)*100:+.2f} % ggü. {d0}), Stand {d1}"
        except Exception:
            continue
    return None

Q_INDEX = [("S&P 500", "^GSPC", "^spx"), ("Nasdaq Composite", "^IXIC", "^ndq"), ("Dow Jones", "^DJI", "^dji"), ("Nasdaq 100", "^NDX", "^ndx"),
           ("DAX", "^GDAXI", "^dax"), ("VIX", "^VIX", "^vix"), ("Gold (USD)", "GC=F", None), ("Rohöl WTI", "CL=F", None),
           ("US 10-Jahres-Rendite (%)", "^TNX", None), ("EUR/USD", "EURUSD=X", "eurusd"), ("Bitcoin (USD)", "BTC-USD", None)]
Q_SECT = [(n, s, s.lower() + ".us") for n, s in (("Technologie XLK", "XLK"), ("Finanzen XLF", "XLF"), ("Gesundheit XLV", "XLV"), ("Energie XLE", "XLE"),
          ("Zyklischer Konsum XLY", "XLY"), ("Basiskonsum XLP", "XLP"), ("Industrie XLI", "XLI"), ("Versorger XLU", "XLU"),
          ("Immobilien XLRE", "XLRE"), ("Rohstoffe XLB", "XLB"), ("Kommunikation XLC", "XLC"))]
Q_US = [(s, s, s.lower() + ".us") for s in "AAPL MSFT NVDA AMZN GOOGL META TSLA AVGO JPM V LLY WMT XOM UNH COST ORCL NFLX AMD INTC BA DIS KO PEP CRM ADBE PLTR UBER JNJ PG HD MA".split()]
Q_DE = [(n, s + ".DE", s.lower() + ".de") for n, s in (("SAP", "SAP"), ("Siemens", "SIE"), ("Allianz", "ALV"), ("Dt. Telekom", "DTE"), ("Airbus", "AIR"), ("Mercedes", "MBG"),
        ("BMW", "BMW"), ("Volkswagen", "VOW3"), ("BASF", "BAS"), ("Bayer", "BAYN"), ("Adidas", "ADS"), ("Dt. Bank", "DBK"), ("Infineon", "IFX"),
        ("Munich Re", "MUV2"), ("Rheinmetall", "RHM"))]

FEEDS = [("CNBC Märkte", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664"),
         ("MarketWatch", "https://feeds.content.dowjones.io/public/rss/mw_topstories"),
         ("Tagesschau Wirtschaft", "https://www.tagesschau.de/wirtschaft/index~rss2.xml"),
         ("Google News Wall Street", "https://news.google.com/rss/search?q=Wall+Street+stocks+when:1d&hl=en-US&gl=US&ceid=US:en"),
         ("Google News Börse", "https://news.google.com/rss/search?q=Börse+DAX+when:1d&hl=de&gl=DE&ceid=DE:de"),
         ("Google News Weltlage", "https://news.google.com/rss/search?q=Zölle+OR+Zinsen+OR+Ölpreis+OR+Krieg+Märkte+when:1d&hl=de&gl=DE&ceid=DE:de"),
         ("Google News Fed", "https://news.google.com/rss/search?q=Fed+Powell+rates+when:2d&hl=en-US&gl=US&ceid=US:en")]

def _feed(item):
    name, u = item
    try:
        root = ET.fromstring(_get(u))
        out = []
        for it in root.iter("item"):
            t = (it.findtext("title") or "").strip()
            d = re.sub(r"<[^>]+>", " ", _html.unescape(it.findtext("description") or ""))
            d = " ".join(d.split())[:220]
            if t: out.append(f"- {t}" + (f" | {d}" if d and d[:40] not in t else "") + f" ({(it.findtext('pubDate') or '')[:22]})")
            if len(out) >= 12: break
        return name, out
    except Exception as e:
        print("Feed nicht abrufbar:", name, str(e)[:70]); return name, []

def context():
    global _CTX
    if _CTX is not None: return _CTX
    with _cf.ThreadPoolExecutor(8) as ex:
        groups = [("INDIZES, ROHSTOFFE, ZINSEN (Schlusskurse, jüngster Handelstag)", Q_INDEX), ("S&P-500-SEKTOREN (ETF-Veränderung, 1 Tag)", Q_SECT),
                  ("US-AKTIEN, großer Korb (1 Tag, daraus Gewinner und Verlierer wählen)", Q_US), ("DAX-AKTIEN, Korb (1 Tag)", Q_DE)]
        res = [list(ex.map(_quote, g)) for _, g in groups]
        feeds = list(ex.map(_feed, FEEDS))
    parts, n_idx = [], sum(1 for x in res[0][:5] if x)
    for (title, _), lines in zip(groups, res):
        parts.append("## " + title + "\n" + "\n".join(x for x in lines if x))
    for name, lines in feeds:
        if lines: parts.append("## SCHLAGZEILEN " + name + "\n" + "\n".join(lines))
    print(f"Material: {n_idx}/5 Indizes, {sum(1 for r in res for x in r if x)} Kurse, {sum(len(l) for _, l in feeds)} Schlagzeilen")
    if n_idx < 3:
        raise SystemExit("Keine Kursdaten abrufbar (Yahoo und Stooq blockiert?). Abbruch, damit nichts erfunden wird.")
    mv = sorted(((p, n) for n, p in _PCT.items() if n in {x[0] for x in Q_US + Q_DE}), reverse=True)
    pick = [n for _, n in mv[:4] + mv[-4:]]
    de_names = {x[0] for x in Q_DE}
    hb = heads_block([(n, n, n in de_names) for n in pick])
    if hb:
        parts.append("## URSACHEN: gezielt gesuchte Schlagzeilen zu den größten Gewinnern und Verlierern (nutze sie für das Feld why)\n" + hb)
    ir = idea_research()
    if ir:
        parts.append("## IDEEN-RECHERCHE (gezielte Nachrichtensuche nach Kauf- und Meidekandidaten, beliebige Größe und Börse)\n" + ir)
    _CTX = "\n\n".join(parts)[:44000]
    return _CTX

NS_NOTE = ("WICHTIG: In diesem Lauf gibt es keine Websuche. Die Daten unten wurden heute automatisch aus offenen Quellen abgerufen "
           "und sind deine einzige Faktenbasis. Ersetze jedes 'Recherchiere per Websuche' durch dieses Material. Nenne nur Zahlen und Ereignisse, "
           "die dort stehen. Was nicht belegt ist, lässt du weg oder markierst du als 'nicht belegt'. Experten, Videos und Podcasts: nur übernehmen, "
           "was aus den Schlagzeilen hervorgeht, sonst die Vorlage unverändert lassen. Gewinner und Verlierer wählst du aus den Körben. Das Feld date ist der Handelstag aus dem Wert 'Stand' der Indizes (mit Wochentag, z. B. 'Montag, 7. Dezember 2026'), nicht das heutige Datum.\n\n")


TAVILY = os.environ.get("TAVILY_API_KEY", "").strip()

def news_for(term, de=False, days=3, n=5):
    """Schlagzeilen zu einer Aktie: Tavily (wenn Key da), sonst Google News RSS. Fehler geben eine leere Liste."""
    try:
        if TAVILY:
            rq = urllib.request.Request("https://api.tavily.com/search", headers={"content-type": "application/json", "authorization": "Bearer " + TAVILY},
                data=json.dumps({"query": term + (" Aktie" if de else " stock"), "topic": "news", "days": days, "max_results": n}).encode())
            with urllib.request.urlopen(rq, timeout=30) as r:
                return [f"- {x.get('title','')} | {' '.join((x.get('content') or '').split())[:240]}" for x in json.load(r).get("results", [])][:n]
        q = urllib.parse.quote(f'{term} {"Aktie" if de else "stock"} when:{days}d')
        loc = "hl=de&gl=DE&ceid=DE:de" if de else "hl=en-US&gl=US&ceid=US:en"
        root = ET.fromstring(_get(f"https://news.google.com/rss/search?q={q}&{loc}"))
        return [f"- {(it.findtext('title') or '').strip()} ({(it.findtext('pubDate') or '')[:16]})" for it in root.iter("item")][:n]
    except Exception as e:
        print("Nachrichtensuche fehlgeschlagen:", term, str(e)[:60]); return []

def heads_block(items):
    """items: Liste von (Anzeigename, Suchbegriff, de[, Tage])."""
    with _cf.ThreadPoolExecutor(6) as ex:
        res = list(ex.map(lambda t: news_for(t[1], t[2], t[3] if len(t) > 3 else 3, 6 if len(t) > 3 else 5), items))
    return "\n".join(f"### {t[0]}\n" + "\n".join(r) for t, r in zip(items, res) if r)


def tav(query, days=3, n=6):
    """Rohe Tavily-Nachrichtensuche (nur mit Key). Gibt Zeilen mit Titel, Auszug und Domain zurück."""
    rq = urllib.request.Request("https://api.tavily.com/search", headers={"content-type": "application/json", "authorization": "Bearer " + TAVILY},
        data=json.dumps({"query": query, "topic": "news", "days": days, "max_results": n}).encode())
    with urllib.request.urlopen(rq, timeout=40) as r:
        out = []
        for x in json.load(r).get("results", []):
            dom = urllib.parse.urlparse(x.get("url", "")).netloc.replace("www.", "")
            out.append(f"- {x.get('title','')} | {' '.join((x.get('content') or '').split())[:300]} ({dom})")
        return out

IDEA_Q = ["analyst upgrade price target raised stock", "stock earnings beat raises guidance", "undervalued stocks to buy now analysts say",
          "insider buying stock purchase this week", "stock downgrade cuts guidance shares plunge", "small cap stock breakout contract win",
          "Aktie Kaufempfehlung Analyst Kursziel angehoben", "Aktie Abstufung Kursziel gesenkt"]

def idea_research():
    if not TAVILY: return ""
    with _cf.ThreadPoolExecutor(4) as ex:
        def one(q):
            try: return q, tav(q)
            except Exception as e:
                print("Ideen-Suche fehlgeschlagen:", q, str(e)[:60]); return q, []
        res = list(ex.map(one, IDEA_Q))
    txt = "\n".join(f"### Suche: {q}\n" + "\n".join(l) for q, l in res if l)
    print("Ideen-Recherche:", sum(len(l) for _, l in res), "Treffer")
    return txt


# ---- Mitteilungen aufs iPad über ntfy (Thema aus Secret NTFY_TOPIC, Unterthemen -tag -ideen -news -track) ----
NTFY = os.environ.get("NTFY_TOPIC", "").strip()
_repo = os.environ.get("GITHUB_REPOSITORY", "Aktientrader/maerkte").split("/")
SITE = f"https://{_repo[0].lower()}.github.io/{_repo[-1]}/"

def push(sub, title, msg, prio=3, tags=None):
    if not NTFY: return
    try:
        body = {"topic": f"{NTFY}-{sub}", "title": title[:120], "message": msg[:900], "priority": prio, "click": SITE}
        if tags: body["tags"] = tags
        rq = urllib.request.Request("https://ntfy.sh/", data=json.dumps(body).encode("utf-8"), headers={"content-type": "application/json"})
        urllib.request.urlopen(rq, timeout=20).read()
    except Exception as e:
        print("Mitteilung fehlgeschlagen:", sub, str(e)[:80])

_SKIP = re.compile(r"(embed|image|imagen|tts|audio|live|veo|robotics|computer-use|aqa|vision|learnlm|gemma|native|dialog)")

def _rank(n):
    m = re.search(r"gemini-(\d+(?:\.\d+)?)", n)
    return ("pro" in n, -(float(m.group(1)) if m else 0), "latest" in n, n)

def gemini_models():
    """Alle Gemini-Textmodelle, die der Key nutzen darf: erst die Wunschliste, dann alle übrigen (neueste Version zuerst, Pro zuletzt)."""
    pref = [m.strip() for m in os.environ.get("GEMINI_MODELS", os.environ.get("GEMINI_MODEL", "") + ",gemini-3.5-flash,gemini-3.5-flash-lite,gemini-3.8-flash,gemini-flash-latest,gemini-flash-lite-latest").split(",") if m.strip()]
    pref = [m for i, m in enumerate(pref) if m not in pref[:i]]
    try:
        avail, tok = set(), ""
        for _ in range(5):
            rq = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200" + (f"&pageToken={tok}" if tok else ""), headers={"x-goog-api-key": GEMINI})
            with urllib.request.urlopen(rq, timeout=60) as r:
                d = json.load(r)
            avail |= {m["name"].split("/")[-1] for m in d.get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])}
            tok = d.get("nextPageToken", "")
            if not tok: break
        ordered = [m for m in pref if m in avail]
        extra = sorted((m for m in avail if m.startswith("gemini") and not _SKIP.search(m) and m not in ordered), key=_rank)
        out = ordered + extra
        print(f"Gemini-Modelle verfügbar: {len(out)}")
        return out or pref
    except Exception as e:
        print("Modellliste nicht abrufbar, nutze Standardliste:", str(e)[:80])
        return pref

USED = {}
_s429 = [0]

def llm(prompt, maxtok=12000, ctx=False):
    global NOSEARCH
    """Fragt Gemini (mit Google-Suche) oder Claude (mit Websuche) und gibt den Text zurück."""
    if GEMINI:
        last = None
        if NOSEARCH and ctx:
            prompt = NS_NOTE + context() + "\n\n=====\n\n" + prompt
        for mi, gm in enumerate(gemini_models()):
            body = json.dumps({
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                **({} if NOSEARCH else {"tools": [{"google_search": {}}]}),
                "generationConfig": {"maxOutputTokens": 32000, "temperature": 0.3, **({"responseMimeType": "application/json"} if NOSEARCH and ctx else {})},
            }).encode()
            req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{gm}:generateContent", data=body,
                headers={"x-goog-api-key": GEMINI, "content-type": "application/json"})
            for attempt in range(2):
                try:
                    with urllib.request.urlopen(req, timeout=600) as r:
                        resp = json.load(r)
                    parts = (resp.get("candidates") or [{}])[0].get("content", {}).get("parts", [])
                    text = "".join(x.get("text", "") for x in parts)
                    if text.strip():
                        print("Gemini-Modell:", gm)
                        USED.update(engine="gemini", model=gm, search=not NOSEARCH)
                        return text
                    last = f"{gm}: leere Antwort"
                    break
                except urllib.error.HTTPError as e:
                    detail = " ".join(e.read().decode("utf-8", "ignore").split())[:700]
                    last = f"{gm}: HTTP {e.code} {detail}"
                    print("Modell fällt aus:", last)
                    if e.code in (401, 403):
                        raise SystemExit("Gemini-Key ungültig oder gesperrt: " + last)
                    if e.code == 429 and not NOSEARCH:
                        _s429[0] += 1
                        if _s429[0] >= 3:  # drei Modelle nacheinander ohne Kontingent mit Suche: Suche ist gesperrt
                            NOSEARCH = True
                            print("Google-Suche ohne Kontingent. Wechsel auf Material aus offenen Quellen.")
                            return llm(prompt, maxtok, ctx)
                    if e.code in (500, 503) and attempt == 0 and mi < 3:
                        time.sleep(20); continue
                    break  # 429 (Limit leer), 404 (Modell weg), 400: nächstes Modell
                except Exception as e:
                    last = f"{gm}: {e}"; print("Modell fällt aus:", last); break
        raise SystemExit("Alle Gemini-Modelle ausgefallen. Letzter Fehler: " + str(last))
    body = json.dumps({
        "model": MODEL, "max_tokens": maxtok,
        "tools": [{"type": "web_search_20250305", "name": "web_search", "max_uses": 10}],
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, headers={
        "x-api-key": os.environ["ANTHROPIC_API_KEY"],
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=600) as r:
        resp = json.load(r)
    USED.update(engine="claude", model=MODEL, search=True)
    return "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text")

def jsonof(text, kind="{"):
    m = re.search(r"\{.*\}" if kind == "{" else r"\[.*\]", text, flags=re.S)
    return json.loads(m.group(0)) if m else None

# ---- Kurse (Yahoo Finance, ohne Key; Ausfall wird abgefangen) ----
def yahoo_sym(tv):
    s = (tv or "").split(":")[-1].strip()
    ex = (tv or "").split(":")[0] if ":" in (tv or "") else ""
    return s + ".DE" if ex == "XETR" else s

def price(tv):
    try:
        u = "https://query1.finance.yahoo.com/v8/finance/chart/" + yahoo_sym(tv) + "?range=5d&interval=1d"
        rq = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(rq, timeout=30) as r:
            return float(json.load(r)["chart"]["result"][0]["meta"]["regularMarketPrice"])
    except Exception as e:
        print("Kurs nicht abrufbar:", tv, str(e)[:80])
        return None

# ---- Lehren aus früheren Fehlern in den Prompt geben ----
track = prev.get("track") or {"items": [], "lessons": []}
lessons = [l["text"] for l in track.get("lessons", [])][-12:]
if lessons:
    prompt += "\n\nLehren aus eigenen früheren Fehlern (beachte sie bei feed.ideas und stance, wiederhole sie nicht):\n- " + "\n- ".join(lessons)

new, text = None, ""
for _try in range(3):
    text = llm(prompt, ctx=True)
    try:
        new = jsonof(text)
    except Exception as e:
        print(f"JSON ungültig (Versuch {_try + 1}/3):", str(e)[:90]); new = None
    if new:
        break
if not new:
    sys.exit("Keine JSON-Antwort erhalten:\n" + text[:500])
if NOSEARCH and _CTX:
    _m = re.search(r"S&P 500: .*Stand (\d{4})-(\d\d)-(\d\d)", _CTX)
    if _m:
        _d = datetime.date(int(_m[1]), int(_m[2]), int(_m[3]))
        new["date"] = f"{TAGE[_d.weekday()]}, {_d.day}. {MONATE[_d.month]} {_d.year}"
# Falsche Form reparieren: Das Modell liefert manchmal eine Liste statt eines Objekts (Absturz am 19.12.2026).
if isinstance(new, list):
    new = next((x for x in new if isinstance(x, dict) and "indices" in x), {})
for k, alt in template.items():
    if k not in new or alt is None or isinstance(new[k], type(alt)):
        continue
    if isinstance(alt, dict) and isinstance(new[k], list) and "items" in alt:
        new[k] = {**alt, "items": [x for x in new[k] if isinstance(x, dict)], "updated": updated}
    elif isinstance(alt, (dict, list)):
        new[k] = alt
    else:
        continue
    print("Feld repariert:", k)
for k in ("feed", "experts", "news"):  # die Seite braucht diese Listen
    if isinstance(new.get(k), dict) and isinstance(template.get(k), dict):
        for u in ("items", "ideas"):
            if u in template[k]:
                v = new[k].get(u)
                new[k][u] = [x for x in v if isinstance(x, dict)] if isinstance(v, list) else template[k][u]
for k in ("date", "indices", "report", "today"):
    if k not in new:
        sys.exit(f"Antwort unvollständig, Feld fehlt: {k}")

# ---- Trefferquote: neue Tipps erfassen, alte prüfen, Fehler erklären ----
HORIZON = int(os.environ.get("TRACK_DAYS", "5"))
iso = TODAY.isoformat()
items = track.get("items", [])
known = {i["id"] for i in items}
spy_now = price("AMEX:SPY")

def add(src, who, sym, tv, call, why):
    iid = f"{iso}|{who}|{sym}|{call}"
    if iid in known or not sym:
        return
    known.add(iid)
    items.append({"id": iid, "date": iso, "src": src, "who": who, "sym": sym, "tv": tv, "call": call,
                  "why": why[:300], "entry": price(tv), "spy0": spy_now, "verdict": "offen"})

for x in (new.get("feed") or {}).get("ideas", []):
    add("Claude", "Claude-Idee", x.get("sym"), x.get("tv"), x.get("call"), x.get("why", ""))
MON = {"jan": 1, "feb": 2, "mär": 3, "apr": 4, "mai": 5, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "okt": 10, "nov": 11, "dez": 12}
def recent(txt):
    """Nur Expertenaussagen der letzten 3 Tage erfassen, sonst stimmt der Einstiegskurs nicht."""
    m = re.match(r"\s*(\d{1,2})\.\s*([A-Za-zä]{3})", txt or "")
    if not m or m.group(2).lower() not in MON:
        return False
    try:
        d = datetime.date(TODAY.year, MON[m.group(2).lower()], int(m.group(1)))
    except ValueError:
        return False
    return 0 <= (TODAY - d).days <= 3

for x in (new.get("experts") or {}).get("items", []):
    if not recent(x.get("date")):
        continue
    add("Experte", x.get("who", "?"), x.get("sym"), x.get("tv"), x.get("stance"), x.get("why", ""))

fresh = []
for i in items:
    if i["verdict"] != "offen":
        continue
    # fehlender Einstiegskurs (z. B. Startdaten): jetzt setzen
    if i.get("entry") is None:
        i["entry"] = price(i["tv"]); i["spy0"] = i.get("spy0") or spy_now; continue
    age = (TODAY - datetime.date.fromisoformat(i["date"])).days
    if age < HORIZON:
        continue
    now = price(i["tv"])
    if now is None or not i["entry"]:
        continue
    perf = (now / i["entry"] - 1) * 100
    spy = ((spy_now / i["spy0"] - 1) * 100) if (spy_now and i.get("spy0")) else 0.0
    i.update({"now": round(now, 2), "perf": round(perf, 1), "spy": round(spy, 1), "checked": iso})
    if i["call"] in ("Kauf", "Kaufidee prüfen"):
        i["verdict"] = "Treffer" if perf > spy else "Fehlschlag"
    elif i["call"] in ("Skeptisch", "Eher meiden"):
        i["verdict"] = "Treffer" if perf < spy else "Fehlschlag"
    else:
        i["verdict"] = "nicht bewertet"
    if i["verdict"] in ("Treffer", "Fehlschlag"):
        fresh.append(i)

# Rückblick durch das Modell: warum lag es richtig oder falsch? Daraus entstehen Lehren.
if fresh:
    q = ("Du bist ein ehrlicher Rückblicker. Pro Eintrag: Die Einschätzung, der Zeitraum und das Ergebnis (perf gegen spy, in Prozent). "
         "Recherchiere per Websuche, was in dem Zeitraum bei der Aktie passiert ist (Nachrichten, Zahlen, Markt). "
         "Erkläre knapp auf Deutsch (keine langen Gedankenstriche), warum die Einschätzung stimmte oder nicht, und formuliere bei Fehlschlägen eine allgemeine Lehre. "
         "Unterscheide echte Ursachen von Zufall und sag es, wenn es Zufall oder unklar war. Antworte NUR mit einem JSON-Array aus Objekten "
         "{id, why, lesson} (lesson leer bei Treffern). Einträge:\n" + json.dumps(
             [{k: i.get(k) for k in ("id", "who", "sym", "call", "why", "date", "entry", "now", "perf", "spy", "verdict")} for i in fresh],
             ensure_ascii=False))
    if NOSEARCH:
        hb = heads_block([(i["sym"], i["sym"], i["tv"].startswith("XETR"), min(30, max(3, (TODAY - datetime.date.fromisoformat(i["date"])).days + 2))) for i in fresh])
        q = q.replace("Recherchiere per Websuche, was", "Nutze die unten gelieferten Schlagzeilen (keine eigene Suche), was") + ("\n\nSchlagzeilen zu den Aktien (Quelle: Nachrichtensuche, letzte Tage):\n" + hb if hb else "\n\nEs liegen keine Schlagzeilen vor: sag bei der Ursache offen, dass sie nicht belegt ist.")
    try:
        res = jsonof(llm(q, 8000), "[") or []
    except Exception as e:
        print("Rückblick fehlgeschlagen:", str(e)[:100]); res = []
    by = {r.get("id"): r for r in res if isinstance(r, dict)}
    for i in fresh:
        r = by.get(i["id"], {})
        i["post"] = (r.get("why") or "")[:500]
        if r.get("lesson") and i["verdict"] == "Fehlschlag":
            track.setdefault("lessons", []).append({"date": iso, "sym": i["sym"], "text": r["lesson"][:300]})

track["items"] = items[-300:]
track["lessons"] = track.get("lessons", [])[-30:]
track["updated"] = f"{TODAY.day}. {MONATE[TODAY.month]} {TODAY.year}"
track["days"] = HORIZON
new["track"] = track

# Bisherigen Tag ins Archiv verschieben (älteste zuerst, max. 30)
hist = list(prev.get("history", []))
if prev.get("date") != new["date"]:
    hist.append({k: prev.get(k) for k in ("date", "tl", "summary", "indices", "today", "report", "scenarios")})
new["history"] = hist[-30:]
if prev.get("podcasts") and not new.get("podcasts"):
    new["podcasts"] = prev["podcasts"]  # von Hand gepflegt, nicht vom Modell
new["meta"] = {**USED, "tavily": bool(TAVILY), "ntfy": bool(NTFY), "run": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")}
json.dump(new, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("data.json aktualisiert für", new["date"])

# ---- Mitteilungen senden ----
try:
    pf = prev.get("feed") or {}
    nf = new.get("feed") or {}
    old_ideas = {(x.get("sym") or "").upper() for x in pf.get("ideas", [])}
    old_heads = {x.get("h") for x in pf.get("items", [])}
    push("tag", "Märkte: " + str(new.get("date", "")), str(new.get("tl") or new.get("summary") or "Neue Analyse ist da."), 3, ["chart_with_upwards_trend"])
    for x in [x for x in nf.get("ideas", []) if (x.get("sym") or "").upper() not in old_ideas][:4]:
        push("ideen", f"Idee: {x.get('sym')} ({x.get('call')})", f"{x.get('why','')}\nRisiko: {x.get('risk','')}", 3, ["bulb"])
    for x in [x for x in nf.get("items", []) if x.get("prio") == 3 and x.get("h") not in old_heads][:3]:
        push("news", str(x.get("h", "Wichtige Nachricht")), str(x.get("sum", "")), 4, ["rotating_light"])
    for i in fresh:
        push("track", f"{i.get('verdict')}: {i.get('sym')} ({i.get('call')})", f"{i.get('perf')} % gegen Markt {i.get('spy')} % seit {i.get('date')}", 3, ["white_check_mark" if i.get("verdict") == "Treffer" else "x"])
    print("Mitteilungen:", "gesendet" if NTFY else "aus (NTFY_TOPIC fehlt)")
except Exception as e:
    print("Mitteilungen übersprungen:", str(e)[:100])

