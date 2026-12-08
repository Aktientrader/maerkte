"""Diagnose: zeigt, ob der Gemini-Key grundsätzlich Kontingent hat (ohne und mit Google-Suche). Gibt den Key nie aus."""
import os, json, urllib.request, urllib.error
K = os.environ.get("GEMINI_API_KEY", "")
if not K:
    raise SystemExit("Diagnose: GEMINI_API_KEY ist leer")
print("Key vorhanden, Länge:", len(K), "Anfang:", K[:4] + "...")
H = {"x-goog-api-key": K, "content-type": "application/json"}
def call(model, tools):
    body = {"contents": [{"role": "user", "parts": [{"text": "Antworte nur mit dem Wort OK."}]}]}
    if tools:
        body["tools"] = [{"google_search": {}}]
    rq = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", data=json.dumps(body).encode(), headers=H)
    try:
        with urllib.request.urlopen(rq, timeout=60) as r:
            t = json.load(r)["candidates"][0]["content"]["parts"][0].get("text", "")
            return "OK: " + t.strip()[:30]
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code} " + " ".join(e.read().decode("utf-8", "ignore").split())[:260]
    except Exception as e:
        return "Fehler " + str(e)[:100]
try:
    rq = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200", headers=H)
    ms = [m["name"].split("/")[-1] for m in json.load(urllib.request.urlopen(rq, timeout=60)).get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]
    print("Modelle mit generateContent:", len(ms))
    print(", ".join(sorted(ms)[:60]))
except Exception as e:
    print("Modellliste Fehler:", str(e)[:200]); ms = []
for m in ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-flash-latest", "gemini-flash-lite-latest"]:
    print(f"[{m}] ohne Suche:", call(m, False))
    print(f"[{m}] mit Suche :", call(m, True))
