#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch fixtures, results, tables, rest days, weather and a numbers-only estimate, then write data.json."""
import json, os, sys, time, math, hashlib, datetime, urllib.request, urllib.parse, urllib.error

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
    "PL": "الدوري الإنجليزي الممتاز", "ELC": "دوري البطولة الإنجليزي", "CL": "دوري أبطال أوروبا",
    "BL1": "الدوري الألماني", "SA": "الدوري الإيطالي", "PD": "الدوري الإسباني",
    "FL1": "الدوري الفرنسي", "DED": "الدوري الهولندي", "PPL": "الدوري البرتغالي",
    "BSA": "الدوري البرازيلي", "WC": "كأس العالم", "EC": "كأس أوروبا",
}

TEAM_AR = {
 # إنجلترا
 "Arsenal":"أرسنال","Aston Villa":"أستون فيلا","Bournemouth":"بورنموث","Brentford":"برينتفورد",
 "Brighton Hove":"برايتون","Burnley":"بيرنلي","Chelsea":"تشيلسي","Crystal Palace":"كريستال بالاس",
 "Everton":"إيفرتون","Fulham":"فولهام","Leeds United":"ليدز يونايتد","Liverpool":"ليفربول",
 "Man City":"مانشستر سيتي","Man United":"مانشستر يونايتد","Newcastle":"نيوكاسل","Nottingham":"نوتنجهام فورست",
 "Sunderland":"سندرلاند","Tottenham":"توتنهام","West Ham":"وست هام","Wolverhampton":"وولفرهامبتون",
 "Birmingham":"بيرمنجهام","Blackburn":"بلاكبيرن","Bolton":"بولتون","Bristol City":"بريستول سيتي",
 "Cardiff":"كارديف","Charlton":"تشارلتون","Coventry City":"كوفنتري سيتي","Derby County":"ديربي كاونتي",
 "Hull City":"هال سيتي","Ipswich Town":"إبسويتش تاون","Lincoln City":"لينكولن سيتي","Middlesbrough":"ميدلسبره",
 "Millwall":"ميلوول","Norwich":"نوريتش","Portsmouth":"بورتسموث","Preston NE":"بريستون",
 "QPR":"كوينز بارك رينجرز","Sheffield Utd":"شيفيلد يونايتد","Southampton":"ساوثهامبتون","Stoke":"ستوك سيتي",
 "Swansea":"سوانزي","Watford":"واتفورد","West Brom":"وست بروميتش","Wrexham":"ريكسهام",
 # إسبانيا
 "Alavés":"ألافيس","Athletic":"أتلتيك بلباو","Atleti":"أتلتيكو مدريد","Barça":"برشلونة","Celta":"سيلتا فيجو",
 "Deportivo":"ديبورتيفو لاكورونيا","Elche":"إلتشي","Espanyol":"إسبانيول","Getafe":"خيتافي","Levante":"ليفانتي",
 "Málaga":"مالاجا","Osasuna":"أوساسونا","Rayo Vallecano":"رايو فاييكانو","Real Betis":"ريال بيتيس",
 "Real Madrid":"ريال مدريد","Real Sociedad":"ريال سوسيداد","Santander":"راسينج سانتاندير","Sevilla FC":"إشبيلية",
 "Valencia":"فالنسيا","Villarreal":"فياريال",
 # إيطاليا
 "Atalanta":"أتالانتا","Bologna":"بولونيا","Cagliari":"كالياري","Como 1907":"كومو","Fiorentina":"فيورنتينا",
 "Frosinone":"فروزينوني","Genoa":"جنوى","Inter":"إنتر ميلان","Juventus":"يوفنتوس","Lazio":"لاتسيو",
 "Lecce":"ليتشي","Milan":"ميلان","Monza":"مونزا","Napoli":"نابولي","Parma":"بارما","Roma":"روما",
 "Sassuolo":"ساسولو","Torino":"تورينو","Udinese":"أودينيزي","Venezia FC":"فينيسيا",
 # ألمانيا
 "1. FC Köln":"كولن","Augsburg":"أوجسبورج","Bayern":"بايرن ميونخ","Bremen":"فيردر بريمن",
 "Dortmund":"بوروسيا دورتموند","Elversberg":"إلفرسبيرج","Frankfurt":"أينتراخت فرانكفورت","Freiburg":"فرايبورج",
 "HSV":"هامبورج","Hoffenheim":"هوفنهايم","Leverkusen":"باير ليفركوزن","M'gladbach":"مونشنجلادباخ",
 "Mainz":"ماينز","RB Leipzig":"لايبزيج","SC Paderborn":"بادربورن","Schalke":"شالكه","Stuttgart":"شتوتجارت",
 "Union Berlin":"يونيون برلين",
 # فرنسا
 "Angers SCO":"أنجيه","Auxerre":"أوكسير","Brest":"بريست","Le Havre":"لوهافر","Le Mans":"لومان","Lille":"ليل",
 "Lorient":"لوريان","Marseille":"مارسيليا","Monaco":"موناكو","Nice":"نيس","Olympique Lyon":"ليون",
 "PSG":"باريس سان جيرمان","Paris FC":"باريس إف سي","RC Lens":"لانس","Stade Rennais":"رين",
 "Strasbourg":"ستراسبورج","Toulouse":"تولوز","Troyes":"تروا",
 # هولندا
 "AZ":"أز ألكمار","Ajax":"أياكس","Cambuur":"كامبور","Den Haag":"دن هاج","Excelsior":"إكسلسيور",
 "Feyenoord":"فينورد","Go Ahead":"جو أهيد إيجلز","Groningen":"جرونينجن","Heerenveen":"هيرينفين","NEC":"نيميخن",
 "PSV":"بي إس في أيندهوفن","Sparta":"سبارتا روتردام","Telstar":"تلستار","Twente":"تفينتي","Utrecht":"أوتريخت",
 "Willem II":"فيلم الثاني","Zwolle":"زووله","Sittard":"فورتونا سيتارد",
 # البرتغال
 "Acad. Viseu":"أكاديميكا فيزيو","Alverca":"ألفيركا","Amadora":"أمادورا","Arouca":"أروكا","Braga":"براجا",
 "Casa Pia":"كازا بيا","CD Nacional":"ناسيونال","Estoril Praia":"إستوريل","Famalicão":"فاماليكاو",
 "Gil Vicente":"جيل فيسنتي","Marítimo":"ماريتيمو","Moreirense":"موريرينسي","Porto":"بورتو","Rio Ave":"ريو أفي",
 "SL Benfica":"بنفيكا","Santa Clara":"سانتا كلارا","Sporting CP":"سبورتنج لشبونة","Vitória SC":"فيتوريا جيماريش",
 "Vitória":"فيتوريا",
 # البرازيل
 "Bahia":"باهيا","Botafogo":"بوتافوجو","Bragantino":"براجانتينو","Clube do Remo":"نادي ريمو",
 "Corinthians":"كورينثيانز","Coritiba":"كوريتيبا","Cruzeiro":"كروزيرو","Flamengo":"فلامنجو",
 "Fluminense":"فلومينينسي","Grêmio":"جريميو","Internacional":"إنترناسيونال","Mineiro":"أتلتيكو مينيرو",
 "Mirassol":"ميراسول","Paranaense":"أتلتيكو بارانينسي","Santos":"سانتوس","São Paulo":"ساو باولو",
 "Vasco da Gama":"فاسكو دا جاما",
 # أوروبا
 "Bodø/Glimt":"بودو جليمت","Chapecoense":"شابيكوينسي","Club Brugge":"كلوب بروج","Fenerbahçe":"فنربخشة",
 "Galatasaray":"جالطة سراي","LASK":"لاسك","PAE AEK":"أيك أثينا","Palmeiras":"بالميراس","Sabah FK":"صاباح",
 "Shaktar":"شاختار","Sl. Bratislava":"سلوفان براتيسلافا","Slavia Praha":"سلافيا براغ","Viking":"فيكينج",
}


TEAM_CITY = {
 "Arsenal":"London","Aston Villa":"Birmingham","Bournemouth":"Bournemouth","Brentford":"London","Brighton Hove":"Brighton",
 "Burnley":"Burnley","Chelsea":"London","Crystal Palace":"London","Everton":"Liverpool","Fulham":"London","Leeds United":"Leeds",
 "Liverpool":"Liverpool","Man City":"Manchester","Man United":"Manchester","Newcastle":"Newcastle upon Tyne","Nottingham":"Nottingham",
 "Sunderland":"Sunderland","Tottenham":"London","West Ham":"London","Wolverhampton":"Wolverhampton","Birmingham":"Birmingham",
 "Blackburn":"Blackburn","Bolton":"Bolton","Bristol City":"Bristol","Cardiff":"Cardiff","Charlton":"London","Coventry City":"Coventry",
 "Derby County":"Derby","Hull City":"Kingston upon Hull","Ipswich Town":"Ipswich","Lincoln City":"Lincoln","Middlesbrough":"Middlesbrough",
 "Millwall":"London","Norwich":"Norwich","Portsmouth":"Portsmouth","Preston NE":"Preston","QPR":"London","Sheffield Utd":"Sheffield",
 "Southampton":"Southampton","Stoke":"Stoke-on-Trent","Swansea":"Swansea","Watford":"Watford","West Brom":"West Bromwich","Wrexham":"Wrexham",
 "Alavés":"Vitoria-Gasteiz","Athletic":"Bilbao","Atleti":"Madrid","Barça":"Barcelona","Celta":"Vigo","Deportivo":"A Coruna","Elche":"Elche",
 "Espanyol":"Barcelona","Getafe":"Getafe","Levante":"Valencia","Málaga":"Malaga","Osasuna":"Pamplona","Rayo Vallecano":"Madrid",
 "Real Betis":"Seville","Real Madrid":"Madrid","Real Sociedad":"San Sebastian","Santander":"Santander","Sevilla FC":"Seville",
 "Valencia":"Valencia","Villarreal":"Villarreal",
 "Atalanta":"Bergamo","Bologna":"Bologna","Cagliari":"Cagliari","Como 1907":"Como","Fiorentina":"Florence","Frosinone":"Frosinone",
 "Genoa":"Genoa","Inter":"Milan","Juventus":"Turin","Lazio":"Rome","Lecce":"Lecce","Milan":"Milan","Monza":"Monza","Napoli":"Naples",
 "Parma":"Parma","Roma":"Rome","Sassuolo":"Sassuolo","Torino":"Turin","Udinese":"Udine","Venezia FC":"Venice",
 "1. FC Köln":"Cologne","Augsburg":"Augsburg","Bayern":"Munich","Bremen":"Bremen","Dortmund":"Dortmund","Elversberg":"Elversberg",
 "Frankfurt":"Frankfurt","Freiburg":"Freiburg im Breisgau","HSV":"Hamburg","Hoffenheim":"Sinsheim","Leverkusen":"Leverkusen",
 "M'gladbach":"Monchengladbach","Mainz":"Mainz","RB Leipzig":"Leipzig","SC Paderborn":"Paderborn","Schalke":"Gelsenkirchen",
 "Stuttgart":"Stuttgart","Union Berlin":"Berlin",
 "Angers SCO":"Angers","Auxerre":"Auxerre","Brest":"Brest","Le Havre":"Le Havre","Le Mans":"Le Mans","Lille":"Lille","Lorient":"Lorient",
 "Marseille":"Marseille","Monaco":"Monaco","Nice":"Nice","Olympique Lyon":"Lyon","PSG":"Paris","Paris FC":"Paris","RC Lens":"Lens",
 "Stade Rennais":"Rennes","Strasbourg":"Strasbourg","Toulouse":"Toulouse","Troyes":"Troyes",
 "AZ":"Alkmaar","Ajax":"Amsterdam","Cambuur":"Leeuwarden","Den Haag":"The Hague","Excelsior":"Rotterdam","Feyenoord":"Rotterdam",
 "Go Ahead":"Deventer","Groningen":"Groningen","Heerenveen":"Heerenveen","NEC":"Nijmegen","PSV":"Eindhoven","Sparta":"Rotterdam",
 "Telstar":"Velsen","Twente":"Enschede","Utrecht":"Utrecht","Willem II":"Tilburg","Zwolle":"Zwolle","Sittard":"Sittard",
 "Acad. Viseu":"Viseu","Alverca":"Alverca do Ribatejo","Amadora":"Amadora","Arouca":"Arouca","Braga":"Braga","Casa Pia":"Lisbon",
 "CD Nacional":"Funchal","Estoril Praia":"Estoril","Famalicão":"Famalicao","Gil Vicente":"Barcelos","Marítimo":"Funchal",
 "Moreirense":"Moreira de Conegos","Porto":"Porto","Rio Ave":"Vila do Conde","SL Benfica":"Lisbon","Santa Clara":"Ponta Delgada",
 "Sporting CP":"Lisbon","Vitória SC":"Guimaraes","Vitória":"Setubal",
 "Bahia":"Salvador","Botafogo":"Rio de Janeiro","Bragantino":"Braganca Paulista","Clube do Remo":"Belem","Corinthians":"Sao Paulo",
 "Coritiba":"Curitiba","Cruzeiro":"Belo Horizonte","Flamengo":"Rio de Janeiro","Fluminense":"Rio de Janeiro","Grêmio":"Porto Alegre",
 "Internacional":"Porto Alegre","Mineiro":"Belo Horizonte","Mirassol":"Mirassol","Paranaense":"Curitiba","Santos":"Santos",
 "São Paulo":"Sao Paulo","Vasco da Gama":"Rio de Janeiro",
 "Bodø/Glimt":"Bodo","Chapecoense":"Chapeco","Club Brugge":"Bruges","Fenerbahçe":"Istanbul","Galatasaray":"Istanbul",
 "LASK":"Linz","PAE AEK":"Athens","Palmeiras":"Sao Paulo","Sabah FK":"Baku","Shaktar":"Kyiv",
 "Sl. Bratislava":"Bratislava","Slavia Praha":"Prague","Viking":"Stavanger",
}

MISSING = set()
AI_CACHE = {}
AI_BUDGET = [6]          # max AI calls per run; everything else is served from the cache or written from the numbers

def ar(team):
    """Arabic display name for a team. Falls back to the English name and records it."""
    if not team:
        return "؟"
    n = TEAM_AR.get(team)
    if n:
        return n
    MISSING.add(team)
    return team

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

def poisson(k, lam):
    return math.exp(-lam) * (lam ** k) / math.factorial(k)

def predict(hrow, arow, rest=None, weather=None):
    """Estimate from league goals + form + rest + weather. No injuries, no lineups, no corners."""
    ph = max(1, hrow.get("p") or 1); pa = max(1, arow.get("p") or 1)
    att_h = (hrow.get("gf") or 0) / ph; def_h = (hrow.get("ga") or 0) / ph
    att_a = (arow.get("gf") or 0) / pa; def_a = (arow.get("ga") or 0) / pa
    xh = max(0.25, min(4.0, ((att_h + def_a) / 2.0) * 1.10))
    xa = max(0.25, min(4.0, ((att_a + def_h) / 2.0) * 0.92))
    # form: last-5 points (0..15) shifts each side by up to +-12%
    fh = form_points((hrow.get("form") or "")) / 15.0
    fa = form_points((arow.get("form") or "")) / 15.0
    xh *= (0.88 + 0.24 * fh)
    xa *= (0.88 + 0.24 * fa)
    # rest: short rest costs, long rest helps a little
    def rest_adj(r):
        if r is None: return 1.0
        if r < 3: return 0.92
        if r >= 6: return 1.04
        return 1.0
    xh *= rest_adj((rest or {}).get("home"))
    xa *= rest_adj((rest or {}).get("away"))
    # weather: rain or strong wind trims the total a bit
    w = weather or {}
    rain = w.get("rain_mm") or 0
    wind = w.get("wind") or 0
    if rain >= 1 or wind >= 25:
        xh *= 0.93; xa *= 0.93
    xh = max(0.2, min(4.5, xh)); xa = max(0.2, min(4.5, xa))
    pH = pD = pA = 0.0
    for i in range(0, 9):
        for j in range(0, 9):
            p = poisson(i, xh) * poisson(j, xa)
            if i > j: pH += p
            elif i == j: pD += p
            else: pA += p
    tot = pH + pD + pA or 1.0
    return {"xgHome": round(xh, 2), "xgAway": round(xa, 2),
            "pH": round(100 * pH / tot), "pD": round(100 * pD / tot), "pA": round(100 * pA / tot),
            "corners": None}

def geocode_city(city):
    if not city: return None
    q = urllib.parse.quote(city)
    d = plain("https://geocoding-api.open-meteo.com/v1/search?name=%s&count=8&language=en&format=json" % q)
    res = (d or {}).get("results") or []
    if not res: return None
    best = max(res, key=lambda r: r.get("population") or 0)
    return {"lat": best["latitude"], "lon": best["longitude"]}

def city_from_address(addr):
    """football-data addresses look like 'Goodison Park Liverpool L4 4EL'. Try the whole thing, then the tail."""
    import re
    a = (addr or "").strip()
    if not a: return []
    a = re.sub(r"\b[A-Z]{1,2}\d[A-Z\d]?\s*\d[A-Z]{2}\b", " ", a)   # UK postcode
    a = re.sub(r"\s+", " ", a).strip()
    parts = [p.strip() for p in a.split() if p.strip()]
    cands = [a]
    for n in (3, 2, 1):
        if len(parts) > n:
            cands.append(" ".join(parts[-n:]))
    return cands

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
    pr = pre.get("pred")
    if pr:
        parts.append("تقدير من الأرقام: أهداف متوقعة %s لـ%s و%s لـ%s، والاحتمالات %s%% فوز %s، %s%% تعادل، %s%% فوز %s." % (
            pr["xgHome"], m["home"], pr["xgAway"], m["away"],
            pr["pH"], m["home"], pr["pD"], pr["pA"], m["away"]))
    if not pr and m.get("status") in ("SCHEDULED", "TIMED") and pre.get("predAtCairo"):
        parts.append("التوقعات تنزل قبل الماتش بـ6 ساعات، يعني الساعة %s." % pre["predAtCairo"])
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
    if m.get("pending"):
        parts.append("الماتش بدأ من فترة والنتيجة لسه مش متأكدة من المصدر.")
    if m.get("status") == "FINISHED" and m.get("score"):
        post = m.get("post") or {}
        s = "بعد الماتش: النتيجة %s %s-%s %s" % (m["home"], m["score"][0], m["score"][1], m["away"])
        if post.get("scorers"):
            s += ". الأهداف: " + "، ".join(post["scorers"])
        parts.append(s + ".")
    return "\n".join(parts)

def facts_for(m):
    f = {"home": m["home"], "away": m["away"], "competition": m.get("compAr"),
         "kickoff_cairo": m.get("cairo"), "table": (m.get("pre") or {}).get("table"),
         "form": (m.get("pre") or {}).get("form"), "rest_days": (m.get("pre") or {}).get("rest"),
         "weather": (m.get("pre") or {}).get("weather"),
         "scorers": (m.get("post") or {}).get("scorers"),
         "estimate": (m.get("pre") or {}).get("pred")}
    if m.get("score"):
        f["score_line"] = "%s %d - %d %s" % (m["home"], m["score"][0], m["score"][1], m["away"])
    return f

def ai_text(m):
    """AI wording for the reading, cached per match and only when the numbers changed."""
    if not GROQ: return None
    import re
    facts = facts_for(m)
    h = hashlib.sha1(json.dumps(facts, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    cached = AI_CACHE.get(str(m["id"]))
    if cached and cached.get("h") == h:
        return cached.get("t")
    if AI_BUDGET[0] <= 0:
        return None
    payload = {
        "model": "openai/gpt-oss-120b",
        "temperature": 0.2,
        "max_tokens": 900,
        "messages": [
            {"role": "system", "content": "اكتب تحليل ماتش قصير بالمصري (4-6 سطور) اعتمادًا على البيانات المرفقة فقط. ممنوع تضيف أي رقم أو لاعب أو إصابة أو معلومة مش موجودة في البيانات. لو حاجة ناقصة اكتب (غير متوفر). ممنوع تتوقع نتيجة نهائية بشكل قاطع، استخدم صياغة قراءة. ممنوع أي كلام عن المراهنات. اكتب أسماء الفرق زي ما هي في البيانات. متكتبش الساعة ولا التاريخ."},
            {"role": "user", "content": json.dumps(facts, ensure_ascii=False)},
        ],
    }
    req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions",
                                 data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer " + GROQ,
                                          "User-Agent": "matchday-app/1.0 (+https://storysaqr-cmd.github.io/matchday/)"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            out = json.loads(r.read().decode("utf-8"))
        text = (out["choices"][0]["message"].get("content") or "").strip()
        if not text:
            log("groq empty content"); return None
    except Exception as e:
        log("groq err", e); return None
    AI_BUDGET[0] -= 1
    # every number in the text must exist in the facts (clock times are not numbers to check)
    allowed = set(re.findall(r"\d+", json.dumps(facts, ensure_ascii=False)))
    probe = re.sub(r"\d{1,2}:\d{2}", " ", text)
    for n in re.findall(r"\d+", probe):
        if n not in allowed:
            log("ai rejected: number not in data:", n); return None
    if "إصاب" in text or "غياب" in text:
        log("ai rejected: injury talk"); return None
    AI_CACHE[str(m["id"])] = {"h": h, "t": text}
    return text

def main():
    today = datetime.datetime.now(CAIRO).date()
    now_ts = time.time()
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    windows = [(today - datetime.timedelta(days=9), today - datetime.timedelta(days=2)),
               (today - datetime.timedelta(days=1), today + datetime.timedelta(days=7)),
               (today + datetime.timedelta(days=8), today + datetime.timedelta(days=17))]
    all_matches, seen = [], set()
    for w0, w1 in windows:
        feed = api("/matches?dateFrom=%s&dateTo=%s" % (w0.isoformat(), w1.isoformat()))
        for m in feed.get("matches") or []:
            if m["id"] not in seen:
                seen.add(m["id"]); all_matches.append(m)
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

    AI_CACHE.update(load_json("ai.json", {}))
    teams = load_json("teams.json", {})
    out = []
    for m in all_matches:
        dtu = parse(m["utcDate"])
        cai = dtu.astimezone(CAIRO)
        delta = (cai.date() - today).days
        if delta < -2 or delta > 17:
            continue
        code = m["competition"]["code"]
        if code not in COMP_AR:
            continue
        home, away = m["homeTeam"], m["awayTeam"]
        home_ar, away_ar = ar(home.get("shortName") or home.get("name")), ar(away.get("shortName") or away.get("name"))
        row = {
            "id": m["id"], "comp": code, "compAr": COMP_AR[code],
            "compEmblem": (m.get("competition") or {}).get("emblem"),
            "utc": m["utcDate"], "cairo": cairo_str(dtu), "dateLabel": date_label(dtu, today),
            "day": cai.date().isoformat(),
            "home": home_ar, "away": away_ar,
            "homeCrest": home.get("crest"), "awayCrest": away.get("crest"),
            "status": m["status"], "matchday": m.get("matchday"),
        }
        sc = ((m.get("score") or {}).get("fullTime") or {})
        if sc.get("home") is not None and m["status"] in ("FINISHED", "IN_PLAY", "PAUSED", "AWARDED"):
            row["score"] = [sc["home"], sc["away"]]
        if m["status"] in ("SCHEDULED", "TIMED") and now_utc > dtu + datetime.timedelta(hours=2):
            row["pending"] = True
        goals = m.get("goals") or []
        if goals:
            names = {home["id"]: home_ar, away["id"]: away_ar}
            row["post"] = {"scorers": ["%s (%s)" % (g.get("minute"), names.get(g["team"]["id"], "")) for g in goals]}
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
            name = home.get("shortName") or home.get("name")
            city = TEAM_CITY.get(name)
            if city:
                geo = teams.get(city)
                if not geo:
                    coords = geocode_city(city) or {}
                    geo = {"lat": coords.get("lat"), "lon": coords.get("lon")}
                    teams[city] = geo
                if geo.get("lat") is not None:
                    pre["weather"] = weather_for(geo["lat"], geo["lon"], dtu)
        pred_from = dtu - datetime.timedelta(hours=6)
        pre["predAtCairo"] = cairo_str(pred_from)
        if hrow and arow and m["status"] in ("SCHEDULED", "TIMED", "IN_PLAY", "PAUSED"):
            if now_utc >= pred_from and (m["status"] in ("IN_PLAY", "PAUSED") or now_utc < dtu):
                pre["pred"] = predict(hrow, arow, pre.get("rest"), pre.get("weather"))
                pre["predNote"] = "التوقعات محسوبة من الترتيب والفورمة والراحة والجو."
        row["pre"] = pre
        near = -1 <= delta <= 1 and m["status"] in ("SCHEDULED", "TIMED", "IN_PLAY", "PAUSED")
        row["text"] = (ai_text(row) if near else None) or build_text(row)
        out.append(row)

    try:
        sys.path.insert(0, HERE)
        import extra
        out.extend(extra.run(DATA, today))
    except Exception as e:
        log("extra failed", e)
    out.sort(key=lambda x: x["utc"])
    payload = {"updated": datetime.datetime.now(CAIRO).strftime("%Y-%m-%d %H:%M"), "matches": out}
    with open(os.path.join(ROOT, "data.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
    save_json("teams.json", teams)
    save_json("ai.json", AI_CACHE)
    if MISSING:
        log("MISSING ARABIC NAMES:", sorted(MISSING))
    log("wrote", len(out), "matches")

if __name__ == "__main__":
    main()
