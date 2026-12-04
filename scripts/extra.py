"""Egyptian, Arab and African competitions from TheSportsDB free API (shared public key).
Slow and polite: ~2.7s between calls, a few leagues per run, per-league cache so a failure keeps old data."""
import json, os, sys, time, datetime, urllib.request, urllib.error

BASE = "https://www.thesportsdb.com/api/v1/json/123/"
CAIRO = datetime.timezone(datetime.timedelta(hours=2))
LEAGUES = [
    ("EGY", "4829", "الدوري المصري الممتاز"), ("EGC", "5185", "كأس الرابطة المصرية"),
    ("CAFCL", "4720", "دوري أبطال أفريقيا"), ("CAFCC", "5057", "كأس الكونفدرالية الأفريقية"),
    ("AFCON", "4496", "كأس الأمم الأفريقية"),
    ("KSA", "4668", "الدوري السعودي للمحترفين"), ("KSC", "5649", "كأس الملك السعودي"),
    ("MAR", "4520", "الدوري المغربي"), ("TUN", "4828", "الدوري التونسي"),
    ("ALG", "4753", "الدوري الجزائري"), ("QAT", "4663", "دوري نجوم قطر"),
]
EXTRA_AR = {
 "ASC Kara":"كارا","Abou Qir Fertilizers":"أبو قير للأسمدة","Al Ahli Tripoli":"الأهلي طرابلس","Al-Mokawloon al-Arab":"المقاولون العرب",
 "Asyut Petroleum":"بترول أسيوط","Azam":"أزام","Black Bulls":"بلاك بولز","Colombe Sportive":"كولومب سبورتيف","Durban City":"دوربان سيتي",
 "El Qanah":"القناة","Espérance de Tunis":"الترجي التونسي","Horoya":"حوروية","Maghreb Fez":"المغرب الفاسي","Maniema Union":"مانييما يونيون",
 "Nouadhibou":"نواذيبو","Primeiro de Agosto":"بريميرو دي أغوستو","Red Arrows":"ريد أروز","Réal Bamako":"ريال باماكو","Simba":"سيمبا",
 "Singida Black Stars":"سينجيدا بلاك ستارز","Young Africans":"يانج أفريكانز",
 "Al Ahly":"الأهلي","Zamalek":"الزمالك","Pyramids":"بيراميدز","Pyramids FC":"بيراميدز","Ceramica Cleopatra":"سيراميكا كليوباترا",
 "Al Masry":"المصري","Al Ittihad Alexandria":"الاتحاد السكندري","Al Ittihad":"الاتحاد","ENPPI":"إنبي","Enppi":"إنبي","Petrojet":"بتروجت",
 "Ghazl El Mahalla":"غزل المحلة","Tala'ea El Gaish":"طلائع الجيش","Wadi Degla":"وادي دجلة","ZED":"زد","ZED FC":"زد",
 "Smouha":"سموحة","Modern Sport":"مودرن سبورت","Future FC":"مودرن سبورت","El Gouna":"الجونة","Haras El Hodoud":"حرس الحدود",
 "Pharco":"فاركو","Ismaily":"الإسماعيلي","National Bank of Egypt":"البنك الأهلي","Al Mokawloon":"المقاولون العرب","Arab Contractors":"المقاولون العرب",
 "Kahrabaa Ismailia":"كهرباء الإسماعيلية","El Entag El Harby":"الإنتاج الحربي","Baladiyat El Mahalla":"بلدية المحلة","Telecom Egypt":"وي",
 "Al Hilal":"الهلال","Al Nassr":"النصر","Al-Nassr":"النصر","Al-Hilal":"الهلال","Al Ittihad Jeddah":"الاتحاد","Al-Ittihad":"الاتحاد","Al-Ahli":"الأهلي السعودي",
 "Al-Ettifaq":"الاتفاق","Al-Shabab":"الشباب","Al-Fateh":"الفتح","Al-Taawoun":"التعاون","Al-Fayha":"الفيحاء","Al-Khaleej":"الخليج","Al-Raed":"الرائد",
 "Al-Riyadh":"الرياض","Damac":"ضمك","Al-Okhdood":"الأخدود","Al-Qadsiah":"القادسية","Al-Kholood":"الخلود","Neom":"نيوم","Al-Hazem":"الحزم",
 "Wydad":"الوداد","Wydad AC":"الوداد","Raja Casablanca":"الرجاء","Raja CA":"الرجاء","FAR Rabat":"الجيش الملكي","AS FAR":"الجيش الملكي","RS Berkane":"نهضة بركان",
 "Esperance de Tunis":"الترجي","Esperance":"الترجي","Club Africain":"النادي الأفريقي","Etoile du Sahel":"النجم الساحلي","CS Sfaxien":"الصفاقسي",
 "MC Alger":"مولودية الجزائر","CR Belouizdad":"شباب بلوزداد","JS Kabylie":"شبيبة القبائل","USM Alger":"اتحاد الجزائر",
 "Mamelodi Sundowns":"صنداونز","Orlando Pirates":"أورلاندو بيراتس","TP Mazembe":"مازيمبي","Al Hilal Omdurman":"الهلال السوداني",
 "Al-Sadd":"السد","Al Sadd":"السد","Al-Duhail":"الدحيل","Al-Gharafa":"الغرافة","Al-Rayyan":"الريان","Al-Arabi":"العربي",
}
STATUS_OK = {"FT": "FINISHED", "AET": "FINISHED", "PEN": "FINISHED", "NS": "SCHEDULED", "": "SCHEDULED", "Not Started": "SCHEDULED",
             "Match Finished": "FINISHED"}
AR_DAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
AR_MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
MISSING = set()

def log(*a): print(*a, file=sys.stderr)

def call(path):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE + path, headers={"User-Agent": "Mozilla/5.0 matchday"}), timeout=30) as r:
                body = json.loads(r.read().decode("utf-8"))
            time.sleep(2.7)
            return body
        except urllib.error.HTTPError as e:
            log("extra HTTP", e.code, path)
            if e.code in (429, 403):
                time.sleep(20 + 20 * i); continue
            return None
        except Exception as e:
            log("extra err", e, path); time.sleep(5)
    return None

def ar(n):
    if not n: return "؟"
    v = EXTRA_AR.get(n) or EXTRA_AR.get(n.replace("-", " "))
    if v: return v
    MISSING.add(n); return n

def fetch_league(code, lid, name_ar, today):
    nx = call("eventsnextleague.php?id=" + lid); ps = call("eventspastleague.php?id=" + lid)
    if nx is None and ps is None: return None
    ev0 = ((nx or {}).get("events") or []) + ((ps or {}).get("events") or [])
    if not ev0: return []
    season = ev0[0].get("strSeason")
    rounds = []
    for e in ev0:
        if e.get("intRound") is not None and e["intRound"] not in rounds: rounds.append(e["intRound"])
    events = {e["idEvent"]: e for e in ev0}
    for r in rounds[:3]:
        j = call("eventsround.php?id=%s&r=%s&s=%s" % (lid, r, season))
        for e in (j or {}).get("events") or []: events[e["idEvent"]] = e
    rows = []
    for e in events.values():
        ts = e.get("strTimestamp")
        if not ts: continue
        try: dtu = datetime.datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc)
        except Exception: continue
        cai = dtu.astimezone(CAIRO); delta = (cai.date() - today).days
        if delta < -2 or delta > 17: continue
        st = STATUS_OK.get((e.get("strStatus") or "").strip())
        if st is None: continue
        d = cai.date()
        h = cai.hour % 12 or 12
        label = {0: "النهاردة", 1: "بكرة", -1: "امبارح"}.get(delta) or "%s %d %s" % (AR_DAYS[d.weekday()], d.day, AR_MONTHS[d.month - 1])
        row = {"id": 100000000 + int(e["idEvent"]), "comp": code, "compAr": name_ar,
               "compEmblem": e.get("strLeagueBadge"), "utc": dtu.strftime("%Y-%m-%dT%H:%M:%SZ"),
               "cairo": "%d:%02d %s" % (h, cai.minute, "ص" if cai.hour < 12 else "م"), "dateLabel": label, "day": d.isoformat(),
               "home": ar(e.get("strHomeTeam")), "away": ar(e.get("strAwayTeam")),
               "homeCrest": e.get("strHomeTeamBadge"), "awayCrest": e.get("strAwayTeamBadge"),
               "status": st, "matchday": int(e["intRound"]) if str(e.get("intRound") or "").isdigit() and int(e["intRound"]) < 60 else None,
               "basic": True, "pre": {}, "text": ""}
        if st == "FINISHED" and e.get("intHomeScore") not in (None, "") and e.get("intAwayScore") not in (None, ""):
            row["score"] = [int(e["intHomeScore"]), int(e["intAwayScore"])]
        elif st == "SCHEDULED" and datetime.datetime.now(datetime.timezone.utc) > dtu + datetime.timedelta(hours=3):
            row["pending"] = True
        rows.append(row)
    return rows

def run(data_dir, today):
    path = os.path.join(data_dir, "extra.json")
    try: cache = json.load(open(path, encoding="utf-8"))
    except Exception: cache = {}
    now = time.time()
    order = sorted(LEAGUES, key=lambda L: cache.get(L[0], {}).get("ts", 0))
    done = 0
    for code, lid, name in order:
        if done >= 4: break
        if now - cache.get(code, {}).get("ts", 0) < 55 * 60: continue
        t0 = time.time()
        rows = fetch_league(code, lid, name, today)
        done += 1
        if rows is None: log("extra: failed", code); continue
        cache[code] = {"ts": now, "rows": rows}
        log("extra:", code, len(rows), "rows", int(time.time() - t0), "s")
    os.makedirs(data_dir, exist_ok=True)
    json.dump(cache, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    out = []
    for code, lid, name in LEAGUES:
        for r in cache.get(code, {}).get("rows", []):
            cai = datetime.datetime.strptime(r["utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).astimezone(CAIRO).date()
            if -2 <= (cai - today).days <= 17: out.append(r)
    if MISSING: log("EXTRA MISSING ARABIC:", sorted(MISSING))
    return out
