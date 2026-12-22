"""Feste Form der Tagesdaten. Das Sprachmodell liefert manchmal falsche Typen (Text statt Liste, Felder an falscher Stelle).
Hier wird jedes Feld geprüft. Was nicht passt, wird repariert oder durch den letzten gültigen Stand ersetzt."""
import re

TV = re.compile(r"^[A-Z0-9_]+:[A-Z0-9.!\-]+$")


def num(v):
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    m = re.search(r"[-+]?\d+(?:[.,]\d+)?", str(v).replace("\u2212", "-"))
    return float(m.group(0).replace(",", ".")) if m else None


# Listen aus Objekten: Pflichtfelder, Zahlenfelder, Symbolfelder, Symbollisten
LISTEN = {
    "indices": (("n", "v"), ("p",), (), ()), "movers": (("n", "why"), ("p",), ("s",), ()), "sectors": (("n",), ("p",), (), ()),
    "scenarios": (("t", "x"), (), (), ()), "today": (("h", "x"), (), (), ()), "calendar": (("d", "t"), (), (), ()),
    "longterm": (("t", "x", "r"), (), (), ("tk",)), "radar": (("n", "s", "th", "src", "r"), (), ("s",), ()), "report": (("h", "p"), (), (), ()),
    "videos": (("n", "ch"), (), (), ()),
}
IDEE = (("sym", "call", "why", "risk"), (), ("tv",), ())
NEWS = (("h", "src", "sum"), (), (), ("tk",))
WELT = (("h", "what"), (), (), ("tk",))
EXP = (("who", "sym", "stance", "why"), (), ("tv",), ())
DAX = (("n", "why", "s"), ("p",), ("s",), ())


def liste(v, form):
    """Gibt nur die brauchbaren Einträge zurück."""
    pflicht, zahlen, symbole, symlisten = form
    out = []
    for x in v if isinstance(v, list) else []:
        if not isinstance(x, dict) or any(x.get(k) in (None, "", []) for k in pflicht):
            continue
        x = dict(x)
        for k in pflicht:
            if k == "p" and form is LISTEN["report"]:
                x[k] = [str(t) for t in x[k]] if isinstance(x[k], list) else [str(x[k])]
            elif not isinstance(x[k], str):
                x[k] = str(x[k])
        for k in zahlen:
            x[k] = num(x.get(k))
        if any(x[k] is None for k in zahlen):
            continue
        for k in symbole:
            if not TV.match(str(x.get(k) or "")):
                if k in pflicht:
                    break
                x.pop(k, None)
        else:
            for k in symlisten:
                x[k] = [t for t in x.get(k) or [] if isinstance(t, str) and TV.match(t)] if isinstance(x.get(k), list) else []
            out.append(x)
    return out


def pruefen(neu, alt, stand=""):
    """Bringt `neu` in die feste Form. `alt` ist der letzte Stand, stand das Datum als Text. Gibt (Daten, Liste der Reparaturen) zurück."""
    if isinstance(neu, list):
        neu = next((x for x in neu if isinstance(x, dict) and "indices" in x), {})
    neu, rep = dict(neu), []

    # Weltlage und Ähnliches landet manchmal in einem anderen Objekt
    for k in ("news", "feed", "experts"):
        if not isinstance(neu.get(k), dict) and not isinstance(neu.get(k), list):
            for wo in ("de", "feed", "news", "experts"):
                o = neu.get(wo)
                if wo != k and isinstance(o, dict) and isinstance(o.get(k), dict):
                    neu[k] = o[k]
                    rep.append(f"{k} aus {wo} geholt")
    if isinstance(neu.get("de"), dict):
        neu["de"] = {k: v for k, v in neu["de"].items() if k != "news"}

    for k, form in LISTEN.items():
        roh, gut = neu.get(k), liste(neu.get(k), form)
        if not gut:
            gut = liste(alt.get(k), form)
            if k != "videos" and (k == "calendar" or roh is not None or gut):  # videos kommen immer vom letzten Stand
                rep.append(k)
        elif len(gut) < len(roh):
            rep.append(f"{k}: {len(roh) - len(gut)} Einträge verworfen")
        neu[k] = gut
    for k in ("risks", "ticker"):
        if not (isinstance(neu.get(k), list) and neu[k] and all(isinstance(x, str) for x in neu[k])):
            neu[k] = [x for x in alt.get(k) or [] if isinstance(x, str)]
            rep.append(k)
    neu["ticker"] = [t for t in neu["ticker"] if TV.match(t)]

    for k, felder in (("experts", {"items": EXP}), ("feed", {"items": NEWS, "ideas": IDEE}), ("news", {"items": WELT}), ("de", {"winners": DAX, "losers": DAX})):
        v, a = neu.get(k), alt.get(k) if isinstance(alt.get(k), dict) else {}
        if isinstance(v, list):
            v = {**a, "items": v, "updated": stand or a.get("updated", "")}
            rep.append(k)
        if not isinstance(v, dict):
            v = dict(a)
            rep.append(k)
        v = dict(v)
        for f, form in felder.items():
            gut = liste(v.get(f), form)
            if not gut and not isinstance(v.get(f), list):
                gut = liste(a.get(f), form)
                rep.append(f"{k}.{f}")
            v[f] = gut
        for f in ("updated", "note", "summary"):
            if f in v and not isinstance(v[f], str):
                v[f] = str(v[f] or "")
        neu[k] = v if any(v[f] for f in felder) or k != "news" else None
        if neu[k] is None:
            del neu[k]
    for x in (neu.get("feed") or {}).get("items", []):
        x["mood"] = x.get("mood") if x.get("mood") in ("pos", "neg", "neu") else "neu"
        x["t"] = str(x.get("t") or "")
    for x in neu["experts"]["items"]:
        x["t"] = num(x.get("t"))
        for f in ("kind", "date", "src"):
            x[f] = str(x.get(f) or "")

    for k in ("date", "updated", "summary", "tl", "sectorsNote"):
        if not isinstance(neu.get(k), str):
            neu[k] = neu[k][0] if isinstance(neu.get(k), list) and neu[k] and isinstance(neu[k][0], str) else str(alt.get(k) or "")
            rep.append(k)
    dd = neu.get("drawdown")
    if not (isinstance(dd, dict) and num(dd.get("close")) and num(dd.get("record"))):
        neu["drawdown"] = alt.get("drawdown")
        rep.append("drawdown")
    else:
        neu["drawdown"] = {**dd, "close": num(dd["close"]), "record": num(dd["record"])}
    md = alt.get("media")
    if isinstance(md, dict) and isinstance(md.get("yt"), list):
        neu["media"] = md                      # Suchbegriffe sind von Hand gepflegt
    elif not isinstance(neu.get("media"), dict):
        neu["media"] = {"yt": [], "sp": []}
    if liste(alt.get("videos"), LISTEN["videos"]):
        neu["videos"] = alt["videos"]          # Videokanäle auch
    return neu, list(dict.fromkeys(rep))
