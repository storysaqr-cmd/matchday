#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch fixtures, results, tables, rest days and weather, then write data.json."""
import json, os, sys, time, datetime, urllib.request, urllib.parse, urllib.error

TOKEN = os.environ.get("FOOTBALL_DATA_TOKEN", "").strip()
GROQ = os.environ.get("GROQ_API_KEY", "").strip()
BASE = "https://api.football-data.org/v4"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
CAIRO = datetime.timezone(datetime.timedelta(hours=2))
AR_DAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
AR_MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]

COMP_AR = {
    "PL": "الدوري الإنجليزي", "ELC": "دوري البطولة الإنجليزي", "CL": "دوري أبطال أوروبا",
    "BL1": "الدوري الألماني", "SA": "الدوري الإيطالي", "PD": "الدوري الإسباني",
    "FL1": "الدوري الفرنسي", "DED": "الدوري الهولندي", "PPL": "الدوري البرتغالي",
    "BSA": "الدوري البرازيلي", "WC": "كأس العالم", "EC": "كأس أوروبا",
}

def log(*a):
    print(*a, file=sys.stderr)

def api(path):
    if not TOKEN:
        log("no token"); return {}
    req = urllib.request.Request(BASE + path, headers={"X-Auth-Token": TOKEN})
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                body = json.loads(r.read().decode("utf-8"))
            time.sleep(6.2)          # free tier allows 10 calls/minute
            return body
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = int(e.headers.get("Retry-After", "12") or 12) + 3
                log("429, waiting", wait); time.sleep(wait); continue
            log("HTTP", e.code, path); time.sleep(6.5); return {}
        except Exception as e:
            log("ERR", e, path); time.sleep(4)
    return {}

def plain(url):
    for _ in range(2):
        try:
            with urllib.request.urlopen(url, timeout=25) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            log("plain err", e, url); time.sleep(2)
    return {}

def load_json(name, default):
    p = os.path.join(DATA, name)
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def save_json(name, obj):
    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)

def parse(dt):
    return datetime.datetime.strptime(dt, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)

def cairo_str(dtu):
    d = dtu.astimezone(CAIRO)
    h = d.hour % 12 or 12
    ap = "ص" if d.hour < 12 else "م"
    return "%d:%02d %s" % (h, d.minute, ap)

def date_label(dtu, today):
    d = dtu.astimezone(CAIRO).date()
    delta = (d - today).days
    if delta == 0: return "النهاردة"
    if delta == 1: return "بكرة"
    if delta == -1: return "امبارح"
    return "%s %d %s" % (AR_DAYS[d.weekday()], d.day, AR_MONTHS[d.month - 1])

def days_ar(n):
    if n is None:
        return "أكتر من أسبوع"
    if n == 0:
        return "النهاردة"
    if n == 1:
        return "يوم"
    if n == 2:
        return "يومين"
    if 3 <= n <= 10:
        return "%d أيام" % n
    return "%d يوم" % n

def form_ar(form):
    m = {"W": "ف", "D": "ت", "L": "خ"}
    return " ".join(m.get(c, "?") for c in (form or "").split(",") if c)

def form_points(form):
    pts = 0
    for c in (form or "").split(","):
        pts += 3 if c == "W" else (1 if c == "D" else 0)
    return pts

def geocode_city(city):
    if not city: return None
    q = urllib.parse.quote(city)
    d = plain("https://geocoding-api.open-meteo.com/v1/search?name=%s&count=1&language=en&format=json" % q)
    res = (d or {}).get("results") or []
    if not res: return None
    return {"lat": res[0]["latitude"], "lon": res[0]["longitude"]}

def weather_for(lat, lon, dtu):
    day = dtu.astimezone(datetime.timezone.utc).date().isoformat()
    url = ("https://api.open-meteo.com/v1/forecast?latitude=%.3f&longitude=%.3f"
           "&hourly=temperature_2m,precipitation,wind_speed_10m&start_date=%s&end_date=%s&timezone=UTC"
           % (lat, lon, day, day))
    d = plain(url)
    h = (d or {}).get("hourly") or {}
    times = h.get("time") or []
    if not times: return None
    want = dtu.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:00")
    idx = times.index(want) if want in times else min(range(len(times)), key=lambda i: abs(i - len(times) // 2))
    try:
        t = h["temperature_2m"][idx]; p = h["precipitation"][idx]; w = h["wind_speed_10m"][idx]
    except Exception:
        return None
    if p is None or p < 0.05: rain = "من غير مطر"
    elif p < 1: rain = "مطر خفيف"
    elif p < 4: rain = "مطر"
    else: rain = "مطر غزير"
    if t is not None and t <= 5: cold = "برد"
    elif t is not None and t >= 28: cold = "حر"
    else: cold = "جو معتدل"
    return {"temp": round(t) if t is not None else None,
            "rain_mm": p, "wind": round(w) if w is not None else None,
            "desc": "%s، %s، رياح %s كم/س" % (cold, rain, round(w) if w is not None else "؟")}

def build_text(m):
    pre = m.get("pre") or {}
    t = pre.get("table") or {}
    h, a = t.get("home") or {}, t.get("away") or {}
    parts = []
    if h and a:
        parts.append("%s %s بـ%s نقطة من %s ماتش، و%s %s بـ%s نقطة من %s." % (
            m["home"], "الأول" if h.get("pos") == 1 else "في المركز %s" % h.get("pos"),
            h.get("pts"), h.get("p"),
            m["away"], "الأول" if a.get("pos") == 1 else "في المركز %s" % a.get("pos"),
            a.get("pts"), a.get("p")))
    f = pre.get("form") or {}
    if f.get("home") or f.get("away"):
        parts.append("آخر 5: %s %s (%s نقطة)، %s %s (%s نقطة)." % (
            m["home"], form_ar(f.get("home")), form_points(f.get("home")),
            m["away"], form_ar(f.get("away")), form_points(f.get("away"))))
    r = pre.get("rest") or {}
    if r.get("home") is not None and r.get("away") is not None:
        parts.append("الراحة: %s آخر ماتش قبل %s، و%s قبل %s." % (
            m["home"], days_ar(r["home"]), m["away"], days_ar(r["away"])))
    w = pre.get("weather")
    if w:
        parts.append("الجو وقت الانطلاق: %s درجة، %s." % (w.get("temp"), w.get("desc")))
    # reading
    hp = form_points(f.get("home")); ap = form_points(f.get("away"))
    if h and a:
        ppg_h = (h.get("pts") or 0) / max(1, h.get("p") or 1)
        ppg_a = (a.get("pts") or 0) / max(1, a.get("p") or 1)
        lead = m["home"] if ppg_h > ppg_a else m["away"]
        if abs(ppg_h - ppg_a) < 0.15:
            read = "الفريقين قريبين في المعدل، والماتش مفتوح."
        else:
            read = "%s أقوى في المعدل (%0.2f نقطة/ماتش مقابل %0.2f)، وهو الأقرب." % (lead, max(ppg_h, ppg_a), min(ppg_h, ppg_a))
        if hp != ap:
            read += " الفورمة تميل لـ%s (%s نقطة في آخر 5 مقابل %s)." % (m["home"] if hp > ap else m["away"], max(hp, ap), min(hp, ap))
        if r.get("home") is not None and r.get("away") is not None and abs(r["home"] - r["away"]) >= 3:
            read += " في فرق راحة واضح: %s مرتاح أكتر." % (m["home"] if r["home"] > r["away"] else m["away"])
        parts.append("القراءة: " + read)
    if m.get("status") == "FINISHED" and m.get("score"):
        post = m.get("post") or {}
        s = "بعد الماتش: النتيجة %s-%s" % (m["score"][0], m["score"][1])
        if post.get("scorers"):
            s += ". الأهداف: " + "، ".join(post["scorers"])
        parts.append(s + ".")
    return "\n".join(parts)

def ai_text(m):
    if not GROQ: return None
    facts = {"home": m["home"], "away": m["away"], "competition": m.get("compAr"),
             "kickoff_cairo": m.get("cairo"), "table": (m.get("pre") or {}).get("table"),
             "form": (m.get("pre") or {}).get("form"), "rest_days": (m.get("pre") or {}).get("rest"),
             "weather": (m.get("pre") or {}).get("weather"), "score": m.get("score"),
             "scorers": (m.get("post") or {}).get("scorers")}
    payload = {
        "model": "openai/gpt-oss-120b",
        "temperature": 0.2,
        "max_tokens": 450,
        "messages": [
            {"role": "system", "content": "اكتب تحليل ماتش قصير بالمصري (4-6 سطور) اعتمادًا على البيانات المرفقة فقط. ممنوع تضيف أي رقم أو لاعب أو إصابة أو معلومة مش موجودة في البيانات. لو حاجة ناقصة اكتب (غير متوفر). ممنوع تتوقع نتيجة نهائية بشكل قاطع، استخدم صياغة قراءة."},
            {"role": "user", "content": json.dumps(facts, ensure_ascii=False)},
        ],
    }
    req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions",
                                 data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer " + GROQ})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            out = json.loads(r.read().decode("utf-8"))
        text = out["choices"][0]["message"]["content"].strip()
    except Exception as e:
        log("groq err", e); return None
    # every number in the text must exist in the facts
    import re
    allowed = set(re.findall(r"\d+", json.dumps(facts, ensure_ascii=False)))
    for n in re.findall(r"\d+", text):
        if n not in allowed:
            log("ai rejected: number not in data:", n); return None
    if "إصاب" in text or "غياب" in text:
        log("ai rejected: injury talk"); return None
    return text

def main():
    today = datetime.datetime.now(CAIRO).date()
    now_ts = time.time()
    d0 = (today - datetime.timedelta(days=7)).isoformat()
    d1 = (today + datetime.timedelta(days=2)).isoformat()
    feed = api("/matches?dateFrom=%s&dateTo=%s" % (d0, d1))
    all_matches = feed.get("matches") or []
    log("matches in window:", len(all_matches))

    upcoming = [m for m in all_matches
                if m["competition"]["code"] in COMP_AR
                and 0 <= (parse(m["utcDate"]).astimezone(CAIRO).date() - today).days <= 2]
    comps = []
    for m in sorted(upcoming, key=lambda x: x["utcDate"]):
        c = m["competition"]["code"]
        if c not in comps:
            comps.append(c)

    cache = load_json("tables.json", {})
    budget = 4
    for code in comps:
        entry = cache.get(code)
        fresh = entry and (now_ts - entry.get("ts", 0)) < 6 * 3600
        if fresh or budget <= 0:
            continue
        st = api("/competitions/%s/standings" % code)
        try:
            rows = st["standings"][0]["table"]
        except Exception:
            continue
        cache[code] = {"ts": now_ts, "rows": {str(r["team"]["id"]): {
            "pos": r["position"], "pts": r["points"], "p": r["playedGames"],
            "gf": r["goalsFor"], "ga": r["goalsAgainst"], "form": r.get("form") or ""} for r in rows}}
        budget -= 1
    save_json("tables.json", cache)

    teams = load_json("teams.json", {})
    team_budget = 6
    out = []
    for m in all_matches:
        dtu = parse(m["utcDate"])
        cai = dtu.astimezone(CAIRO)
        delta = (cai.date() - today).days
        if delta < -2 or delta > 2:
            continue
        code = m["competition"]["code"]
        if code not in COMP_AR:
            continue
        home, away = m["homeTeam"], m["awayTeam"]
        row = {
            "id": m["id"], "comp": code, "compAr": COMP_AR[code],
            "utc": m["utcDate"], "cairo": cairo_str(dtu), "dateLabel": date_label(dtu, today),
            "day": cai.date().isoformat(),
            "home": home.get("shortName") or home.get("name"),
            "away": away.get("shortName") or away.get("name"),
            "homeCrest": home.get("crest"), "awayCrest": away.get("crest"),
            "status": m["status"], "venue": m.get("venue") or "", "matchday": m.get("matchday"),
        }
        sc = ((m.get("score") or {}).get("fullTime") or {})
        if sc.get("home") is not None:
            row["score"] = [sc["home"], sc["away"]]
        goals = m.get("goals") or []
        if goals:
            row["post"] = {"scorers": ["%s %s'" % (g["scorer"]["name"], g.get("minute")) for g in goals]}
        rows = (cache.get(code) or {}).get("rows") or {}
        hrow, arow = rows.get(str(home["id"])), rows.get(str(away["id"]))
        pre = {}
        if hrow and arow:
            pre["table"] = {"home": hrow, "away": arow}
            pre["form"] = {"home": hrow.get("form"), "away": arow.get("form")}

        def last_match(tid):
            prev = [x for x in all_matches if x["status"] == "FINISHED" and x["utcDate"] < m["utcDate"]
                    and tid in (x["homeTeam"]["id"], x["awayTeam"]["id"])]
            if not prev:
                return None
            return (dtu - parse(max(prev, key=lambda x: x["utcDate"])["utcDate"])).days
        pre["rest"] = {"home": last_match(home["id"]), "away": last_match(away["id"])}

        if m["status"] in ("SCHEDULED", "TIMED") and 0 <= delta <= 1:
            key = str(home["id"])
            geo = teams.get(key)
            if not geo and team_budget > 0:
                info = api("/teams/%s" % home["id"])
                city = (info.get("address") or "").split(",")[0].strip()
                coords = geocode_city(city) or {}
                geo = {"city": city, "lat": coords.get("lat"), "lon": coords.get("lon")}
                teams[key] = geo
                team_budget -= 1
            if geo and geo.get("lat") is not None:
                pre["weather"] = weather_for(geo["lat"], geo["lon"], dtu)
        row["pre"] = pre
        row["text"] = ai_text(row) or build_text(row)
        out.append(row)

    out.sort(key=lambda x: x["utc"])
    payload = {"updated": datetime.datetime.now(CAIRO).strftime("%Y-%m-%d %H:%M"), "matches": out}
    with open(os.path.join(ROOT, "data.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
    save_json("teams.json", teams)
    log("wrote", len(out), "matches")

if __name__ == "__main__":
    main()
