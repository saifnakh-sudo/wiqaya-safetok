# Copyright (c) 2026 Ahmed Saifeddine Nakhli / LUMIVYN LTD
# All Rights Reserved. Proprietary and Confidential.
# Unauthorized use, copying, or distribution is strictly prohibited.


import os
import json
import sqlite3
import hashlib
import re
import time
from collections import defaultdict, deque
from threading import Lock
from contextlib import closing
from itsdangerous import URLSafeTimedSerializer, BadSignature
from flask import Flask, request, jsonify, send_from_directory, abort
from pathlib import Path

app = Flask(__name__)
app.config.update(SECRET_KEY=os.environ.get("WIQAYA_SECRET_KEY") or os.urandom(32), MAX_CONTENT_LENGTH=16384)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WIQAYA_CONTENT = json.loads((Path(BASE_DIR) / "wiqaya-content.json").read_text(encoding="utf-8"))
WIQAYA_FILES = {video["filename"] for video in WIQAYA_CONTENT["videos"]}
app.config["WIQAYA_MEDIA_DIR"] = os.environ.get("WIQAYA_MEDIA_DIR", os.path.join(BASE_DIR, "private_media", "safetok"))
limits = defaultdict(deque)
limit_lock = Lock()

@app.before_request
def protect_api():
    if not request.path.startswith("/api/"):
        return
    if request.method == "POST" and not request.is_json:
        return jsonify(error="JSON requis"), 415
    now = time.monotonic()
    key = (request.remote_addr or "local", request.path)
    limit = 8 if request.path in ("/api/protection-plan", "/api/phishing-simulator") else 60
    with limit_lock:
        for old in list(limits):
            if not limits[old] or now - limits[old][-1] >= 60:
                del limits[old]
        if len(limits) >= 10000 and key not in limits:
            return jsonify(error="Service temporairement occupé"), 429
        queue = limits[key]
        while queue and now - queue[0] >= 60:
            queue.popleft()
        if len(queue) >= limit:
            return jsonify(error="Trop de requêtes; réessayez dans une minute"), 429
        queue.append(now)

@app.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; media-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
    if request.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response

@app.errorhandler(413)
def too_large(_):
    return jsonify(error="Requête trop volumineuse"), 413

@app.errorhandler(sqlite3.Error)
def database_error(_):
    return jsonify(error="Base de démonstration indisponible. Lancez seed_database.py."), 503

def read_payload():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}

def signer():
    return URLSafeTimedSerializer(app.config["SECRET_KEY"], salt="wiqaya-demo-profile-v1")

def trusted_profile(data):
    token = data.get("profile_token")
    if not isinstance(token, str):
        return None
    try:
        return signer().loads(token, max_age=900)
    except BadSignature:
        return None

DB_PATH = os.path.join(os.path.dirname(__file__), "wiqaya.db")

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "").strip()
def parse_ai_call_limit(value):
    """An explicit zero disables AI; unlimited removes the total application cap."""
    value = value.strip().lower()
    return None if value == "unlimited" else max(0, int(value))


AI_CALL_LIMIT = parse_ai_call_limit(os.environ.get("WIQAYA_AI_CALL_LIMIT", "unlimited"))
ai_calls = 0
ai_lock = Lock()

def reserve_ai_call():
    global ai_calls
    with ai_lock:
        if not OPENAI_API_KEY or (AI_CALL_LIMIT is not None and ai_calls >= AI_CALL_LIMIT):
            return False
        ai_calls += 1
        return True

def get_openai_client():
    from openai import OpenAI
    return OpenAI(api_key=OPENAI_API_KEY, timeout=20.0, max_retries=0)


def ai_blocked_reason():
    if not OPENAI_API_KEY:
        return "missing_key"
    if AI_CALL_LIMIT == 0:
        return "disabled"
    return "call_limit"


def ai_failure_reason(error):
    """Return only fixed codes; provider error text may contain credentials."""
    if isinstance(error, ModuleNotFoundError) and error.name == "openai":
        return "sdk_missing"
    if type(error).__name__ == "APITimeoutError" or isinstance(error, TimeoutError):
        return "timeout"
    if type(error).__name__ == "APIConnectionError":
        return "connection"
    status = getattr(error, "status_code", None)
    if status == 401:
        return "authentication"
    if status == 403:
        return "access_denied"
    if status == 404:
        return "model_unavailable"
    if status == 429:
        code = getattr(error, "code", None)
        if code in ("insufficient_quota", "credit_balance_exhausted", "organization_usage_limit_exceeded", "organization_spend_limit_exceeded", "project_spend_limit_exceeded", "api_key_spend_limit_exceeded"):
            return "quota"
        return "rate_limit"
    if status == 400:
        return "invalid_request"
    if isinstance(status, int) and status >= 500:
        return "provider_unavailable"
    if isinstance(error, (ValueError, TypeError, IndexError)):
        return "invalid_response"
    return "provider_error"


def get_db():
    conn = sqlite3.connect(__import__("pathlib").Path(DB_PATH).resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def hash_identifier(value):
    return hashlib.sha256(value.encode()).hexdigest()[:16]


RISK_LEVELS = {
    "CRITICAL": {"min": 75, "color": "#E24B4A", "label_fr": "Critique", "label_ar": "حرج"},
    "HIGH":     {"min": 50, "color": "#EF9F27", "label_fr": "Eleve",   "label_ar": "مرتفع"},
    "MEDIUM":   {"min": 30, "color": "#639922", "label_fr": "Moyen",   "label_ar": "متوسط"},
    "LOW":      {"min": 0,  "color": "#1D9E75", "label_fr": "Faible",  "label_ar": "منخفض"},
}

CATEGORY_LABELS = {
    "cin":             {"fr": "Numero CIN",           "ar": "رقم البطاقة الوطنية", "icon": "id-card", "severity": "high"},
    "full_name":       {"fr": "Nom complet",          "ar": "الاسم الكامل",       "icon": "user",    "severity": "medium"},
    "email":           {"fr": "Adresse email",        "ar": "البريد الإلكتروني",   "icon": "mail",    "severity": "medium"},
    "phone":           {"fr": "Numero de telephone",  "ar": "رقم الهاتف",         "icon": "phone",   "severity": "medium"},
    "employer":        {"fr": "Employeur",            "ar": "جهة العمل",          "icon": "building", "severity": "low"},
    "salary":          {"fr": "Informations salariales","ar": "معلومات الراتب",    "icon": "currency-dollar", "severity": "high"},
    "bank_account":    {"fr": "Compte bancaire (RIB)","ar": "الحساب البنكي",      "icon": "credit-card", "severity": "critical"},
    "bank_name":       {"fr": "Nom de la banque",     "ar": "اسم البنك",          "icon": "building", "severity": "medium"},
    "birth_date":      {"fr": "Date de naissance",    "ar": "تاريخ الازدياد",      "icon": "calendar", "severity": "medium"},
    "filiere":         {"fr": "Filiere de formation",  "ar": "شعبة التكوين",       "icon": "school",  "severity": "low"},
    "center":          {"fr": "Centre de formation",   "ar": "مركز التكوين",       "icon": "map-pin", "severity": "low"},
    "diploma_level":   {"fr": "Niveau de diplome",     "ar": "مستوى الشهادة",      "icon": "certificate", "severity": "low"},
    "enrollment_year": {"fr": "Annee d'inscription",   "ar": "سنة التسجيل",        "icon": "calendar", "severity": "low"},
}


def classify_risk(score):
    for level, info in RISK_LEVELS.items():
        if score >= info["min"]:
            return {"level": level, **info}
    return {"level": "LOW", **RISK_LEVELS["LOW"]}


def build_exposure_report(records):
    breaches = []
    all_categories = set()
    max_risk = 0

    for record in records:
        categories = record["exposed_categories"].split(",")
        all_categories.update(categories)
        max_risk = max(max_risk, record["risk_score"])

        breach_info = {
            "source": record["breach_source"],
            "categories": categories,
            "category_details": [
                {**CATEGORY_LABELS.get(cat, {}), "key": cat}
                for cat in categories if cat in CATEGORY_LABELS
            ],
            "risk_score": record["risk_score"],
        }

        if record["breach_source"] == "CNSS":
            breach_info["context_fr"] = "Scénario fictif CNSS"
            breach_info["context_ar"] = "سيناريو افتراضي CNSS"
        elif record["breach_source"] == "OFPPT":
            breach_info["context_fr"] = "Scénario fictif OFPPT"
            breach_info["context_ar"] = "سيناريو افتراضي OFPPT"

        breaches.append(breach_info)

    risk = classify_risk(max_risk)

    return {
        "found": True,
        "total_breaches": len(breaches),
        "breaches": breaches,
        "all_exposed_categories": sorted(all_categories),
        "category_details": [
            {**CATEGORY_LABELS.get(cat, {}), "key": cat}
            for cat in sorted(all_categories) if cat in CATEGORY_LABELS
        ],
        "risk_score": max_risk,
        "risk": risk,
    }


PROTECTION_PLAN_SYSTEM_PROMPT = """Tu es WIQAYA, un assistant expert en cybersecurite et protection des donnees personnelles au Maroc. Tu generes des plans de protection personnalises pour les citoyens marocains dont les donnees ont ete exposees lors des cyberattaques contre la CNSS et l'OFPPT.

CONTEXTE JURIDIQUE MAROCAIN:
- Loi 09-08 relative a la protection des personnes physiques a l'egard du traitement des donnees a caractere personnel
- Loi 05-20 relative a la cybersecurite (promulguee en 2020)
- La CNDP (Commission Nationale de controle de la protection des Donnees a caractere Personnel) est l'autorite de regulation
- La DGSSI (Direction Generale de la Securite des Systemes d'Information) est l'autorite nationale de cybersecurite
- Le maCERT est le centre de veille, detection et reponse aux attaques informatiques

RESSOURCES: Oriente vers les sites officiels CNDP et DGSSI. Ne donne pas de coordonnées non vérifiées, de conseil juridique définitif ou de garantie de sécurité. Le profil représente uniquement une simulation; ne prétends jamais confirmer un incident réel.

INSTRUCTIONS:
1. Analyse le profil de risque fourni (categories de donnees exposees, source de la fuite, score de risque)
2. Genere un plan de protection en 5-8 etapes concretes, priorisees par urgence
3. Chaque etape doit inclure: l'action precise, pourquoi c'est important, comment le faire au Maroc
4. Utilise un langage clair et accessible, pas de jargon technique excessif
5. Adapte les recommandations aux donnees specifiquement exposees
6. IMPORTANT: Reponds en francais par defaut. Si le contexte indique l'arabe, reponds en arabe.

FORMAT DE REPONSE: JSON avec la structure suivante:
{
  "summary": "Resume de la situation en 2-3 phrases",
  "urgency": "immediate|high|medium|low",
  "steps": [
    {
      "priority": 1,
      "title": "Titre de l'action",
      "description": "Description detaillee",
      "why": "Pourquoi c'est important",
      "how": "Comment faire concretement au Maroc",
      "timeline": "Dans les 24h / Cette semaine / Ce mois"
    }
  ],
  "legal_rights": "Rappel des droits du citoyen sous la loi 09-08",
  "resources": [
    {"name": "Nom de la ressource", "url": "URL", "description": "Description"}
  ]
}"""

PHISHING_SIMULATOR_SYSTEM_PROMPT = """Create a defensive awareness quiz in French or Arabic. Use fictional, abstract descriptions of suspicious situations, not realistic impersonation messages, contact information, links, requests for secrets or actionable fraud scripts. Include both suspicious and benign examples. Return JSON with scenarios (each: type sms/email/call/whatsapp, type_label, sender, subject, content, is_scam boolean, red_flags list of objects with flag and explanation, technique, correct_action) and general_tips (list of strings). Never use real identities. Explain that legitimacy in an example does not establish trust in a real message."""


@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")

@app.route("/static/css/style.css")
def stylesheet():
    return send_from_directory(BASE_DIR, "style.css")

@app.route("/static/js/app.js")
def javascript():
    return send_from_directory(BASE_DIR, "app.js")


@app.route("/static/js/academy.js")
def academy_script():
    return send_from_directory(BASE_DIR, "academy.js")


@app.get("/static/js/wiqaya-academy.js")
def wiqaya_script():
    return send_from_directory(BASE_DIR, "wiqaya-academy.js")


@app.get("/static/css/wiqaya-academy.css")
def wiqaya_style():
    return send_from_directory(BASE_DIR, "wiqaya-academy.css")


@app.get("/static/data/wiqaya-content.json")
def wiqaya_content():
    return jsonify(WIQAYA_CONTENT)


@app.get("/api/wiqaya/media")
def wiqaya_media_status():
    folder = Path(app.config["WIQAYA_MEDIA_DIR"])
    return jsonify(videos={name: (folder / name).is_file() and not (folder / name).is_symlink() for name in sorted(WIQAYA_FILES)})


@app.get("/media/wiqaya/<filename>")
def wiqaya_media(filename):
    # No general file-serving endpoint: only the eleven inventoried MP4 files.
    file = Path(app.config["WIQAYA_MEDIA_DIR"]) / filename
    if filename not in WIQAYA_FILES or file.is_symlink() or not file.is_file():
        abort(404)
    response = send_from_directory(app.config["WIQAYA_MEDIA_DIR"], filename, conditional=True, mimetype="video/mp4")
    response.headers["Cache-Control"] = "private, max-age=3600"
    return response

@app.route("/api/scan", methods=["POST"])
def scan_breach():
    data = read_payload()
    raw = data.get("query")
    query_type = data.get("type", "cin")
    if not isinstance(raw, str) or not isinstance(query_type, str):
        return jsonify(error="Identifiant invalide"), 400
    query = raw.strip()
    valid = (query_type == "cin" and re.fullmatch(r"DEMO[0-9]{6}", query.upper())) or (query_type == "email" and re.fullmatch(r"[a-zA-Z0-9._+-]{1,80}@example\.invalid", query, re.I))
    if not valid:
        return jsonify(error="Utilisez uniquement un identifiant DEMO ou une adresse example.invalid"), 400

    if not query:
        return jsonify({"error": "Veuillez fournir un identifiant"}), 400

    with closing(get_db()) as db:
        if query_type == "cin":
            records = db.execute("SELECT * FROM breach_records WHERE cin = ?", (query.upper(),)).fetchall()
        else:
            records = db.execute("SELECT * FROM breach_records WHERE email = ?", (query.lower(),)).fetchall()

    if not records:
        return jsonify({
            "found": False,
            "message_fr": "Aucune exposition detectee pour cet identifiant dans nos bases.",
            "message_ar": "لم يتم اكتشاف أي تعرض لهذا المعرف في قواعد بياناتنا.",
            "note_fr": "Cela ne garantit pas que vos donnees n'ont pas ete compromises. La base contient uniquement des données fictives.",
            "note_ar": "هذا لا يضمن أن بياناتك لم تتعرض للاختراق. تحتوي قاعدة البيانات على بيانات اصطناعية فقط."
        })

    report = build_exposure_report([dict(r) for r in records])
    report["profile_token"] = signer().dumps({"risk_score": report["risk_score"], "risk": report["risk"], "breaches": [{"source": b["source"]} for b in report["breaches"]], "all_exposed_categories": report["all_exposed_categories"], "total_breaches": report["total_breaches"]})
    report["synthetic"] = True
    return jsonify(report)



def demo_plan(language, profile=None):
    ar = language == "ar"
    items = [
        ("Sécuriser les comptes", "Activer l’authentification multifacteur et utiliser des mots de passe uniques.", "تأمين الحسابات", "فعّل المصادقة متعددة العوامل واستعمل كلمات مرور فريدة."),
        ("Surveiller les opérations", "Vérifier les alertes bancaires et contacter la banque via son canal officiel.", "مراقبة المعاملات", "راجع التنبيهات البنكية وتواصل مع البنك عبر قنواته الرسمية."),
        ("Vérifier les messages", "Ne pas partager de codes ou ouvrir de liens reçus de sources non vérifiées.", "التحقق من الرسائل", "لا تشارك الرموز ولا تفتح روابط من مصادر غير موثوقة."),
        ("Conserver les preuves", "Garder les preuves d’une tentative de fraude sans diffuser de données personnelles.", "حفظ الأدلة", "احتفظ بأدلة محاولات الاحتيال دون نشر البيانات الشخصية."),
        ("Consulter les autorités", "Consulter les sites officiels pour connaître les démarches adaptées.", "استشارة الجهات المختصة", "راجع المواقع الرسمية لمعرفة الإجراءات المناسبة.")
    ]
    categories = set((profile or {}).get("all_exposed_categories", []))
    if not categories.intersection({"bank_account","salary","bank_name"}):
        items.pop(1)
    if categories.intersection({"cin","birth_date","full_name"}):
        items.insert(1, ("Surveiller les signes d’usurpation", "Vérifier les démarches inattendues auprès des organismes officiels.", "مراقبة انتحال الهوية", "تحقق من الإجراءات غير المتوقعة عبر الجهات الرسمية."))
    return {"summary": "خطة تدريبية عامة؛ لا تثبت وجود تسريب حقيقي." if ar else "Plan de démonstration général; aucun incident réel n’est confirmé.",
            "steps": [{"priority": i+1, "title": x[2] if ar else x[0], "description": x[3] if ar else x[1]} for i,x in enumerate(items)],
            "legal_rights": "راجع المصادر الرسمية لمعرفة حقوقك." if ar else "Consultez la CNDP pour les droits et démarches applicables.",
            "resources": [{"name":"CNDP","url":"https://www.cndp.ma/"},{"name":"DGSSI","url":"https://www.dgssi.gov.ma/"}]}

def demo_scenarios(language):
    ar = language == "ar"
    examples = [
        ("sms", "Message inattendu créant un sentiment d’urgence.", "رسالة غير متوقعة تخلق شعوراً بالإلحاح."),
        ("email", "Message prétendant provenir d’un service inconnu.", "رسالة تدعي أنها من خدمة غير معروفة."),
        ("call", "Appel non sollicité qui tente d’obtenir des informations confidentielles.", "مكالمة غير مطلوبة تحاول الحصول على معلومات سرية.")
    ]
    scenarios = [{"type": t, "is_scam": True, "type_label": t.upper(), "sender": "Fictif / وهمي", "content": a if ar else f,
            "red_flags": [{"flag": "مصدر غير موثوق" if ar else "Source non vérifiée", "explanation": "تحقق من المصدر" if ar else "Vérifier par un canal officiel"}],
            "technique": "الهندسة الاجتماعية" if ar else "Ingénierie sociale",
            "correct_action": "لا تشارك معلوماتك" if ar else "Ne partagez aucune information; vérifiez indépendamment."} for t,f,a in examples]
    scenarios.append({"type":"email","type_label":"EMAIL","is_scam":False,"sender":"Fictif / وهمي","content":"إشعار متوقع في تطبيق رسمي فتحته بنفسك دون طلب معلومات." if ar else "Notification attendue dans une application officielle ouverte par vous-même, sans demande de données.","red_flags":[],"technique":"","correct_action":"تحقق من المصدر دائماً." if ar else "Vérifiez toujours la source indépendamment."})
    return {"scenarios": scenarios, "general_tips": ["لا تشارك رموز التحقق." if ar else "Ne partagez jamais vos codes de vérification."]}

@app.route("/api/protection-plan", methods=["POST"])
def generate_protection_plan():
    data = read_payload()
    risk_profile = trusted_profile(data)
    language = "ar" if data.get("language") == "ar" else "fr"
    if risk_profile is None:
        return jsonify(error="Profil invalide ou expiré; relancez le scanner"), 400

    user_prompt = f"""Profil de risque du citoyen:
- Score de risque: {risk_profile.get('risk_score', 'N/A')}/100
- Niveau: {risk_profile.get('risk', {}).get('level', 'N/A')}
- Sources des fuites: {', '.join(b.get('source', '') for b in risk_profile.get('breaches', []))}
- Categories de donnees exposees: {', '.join(risk_profile.get('all_exposed_categories', []))}
- Nombre de fuites: {risk_profile.get('total_breaches', 0)}

{"Reponds en arabe." if language == "ar" else "Reponds en francais."}

Genere un plan de protection personnalise pour ce citoyen."""

    if not reserve_ai_call():
        return jsonify(success=True, plan=demo_plan(language, risk_profile), mode="demo", mode_reason=ai_blocked_reason())
    try:
        client = get_openai_client()
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": PROTECTION_PLAN_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=2000,
            response_format={"type": "json_object"}
        )

        plan = json.loads(response.choices[0].message.content)
        if not isinstance(plan, dict) or not isinstance(plan.get("steps"), list) or not plan["steps"]:
            raise ValueError("Invalid plan")
        if any(not isinstance(step, dict) or any(not isinstance(step.get(k, ""), str) for k in ("title","description","how","timeline")) for step in plan["steps"]):
            raise ValueError("Invalid plan step")
        plan["resources"] = demo_plan(language)["resources"]
        return jsonify({"success": True, "plan": plan, "mode": "ai"})

    except Exception as error:
        return jsonify(success=True, plan=demo_plan(language, risk_profile), mode="demo", mode_reason=ai_failure_reason(error))


@app.route("/api/phishing-simulator", methods=["POST"])
def generate_phishing_scenarios():
    data = read_payload()
    risk_profile = trusted_profile(data)
    language = "ar" if data.get("language") == "ar" else "fr"
    if risk_profile is None:
        return jsonify(error="Profil invalide ou expiré; relancez le scanner"), 400

    breaches = risk_profile.get("breaches", [])
    exposed_cats = risk_profile.get("all_exposed_categories", [])

    context_parts = []
    for breach in breaches:
        if breach.get("employer"):
            context_parts.append(f"Employeur: {breach['employer']}")
        if breach.get("source") == "CNSS":
            context_parts.append("Scénario fictif CNSS")
        if breach.get("source") == "OFPPT":
            context_parts.append(f"Scénario fictif OFPPT")

    user_prompt = f"""Contexte fictif de sensibilisation:
- Donnees exposees: {', '.join(exposed_cats)}
- {chr(10).join(context_parts)}
- Score de risque: {risk_profile.get('risk_score', 'N/A')}/100

{"Reponds en arabe." if language == "ar" else "Reponds en francais."}

Genere trois exemples fictifs de sensibilisation, dont au moins un légitime et un suspect, sans liens actifs, coordonnées, données personnelles, demandes détaillées de secrets ni instructions de fraude."""

    if not reserve_ai_call():
        return jsonify(success=True, scenarios=demo_scenarios(language), mode="demo", mode_reason=ai_blocked_reason())
    try:
        client = get_openai_client()
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": PHISHING_SIMULATOR_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.8,
            max_tokens=2500,
            response_format={"type": "json_object"}
        )

        scenarios = json.loads(response.choices[0].message.content)
        if not isinstance(scenarios, dict) or not isinstance(scenarios.get("scenarios"), list) or not scenarios["scenarios"]:
            raise ValueError("Invalid scenarios")
        entries = scenarios["scenarios"]
        if any(not isinstance(s, dict) or s.get("type") not in ("sms","email","call","whatsapp") or type(s.get("is_scam")) is not bool or not isinstance(s.get("red_flags"), list) or any(not isinstance(flag, dict) for flag in s["red_flags"]) for s in entries) or {s["is_scam"] for s in entries} != {True, False} or not isinstance(scenarios.get("general_tips"), list):
            raise ValueError("Invalid quiz structure")
        return jsonify({"success": True, "scenarios": scenarios, "mode": "ai"})

    except Exception as error:
        return jsonify(success=True, scenarios=demo_scenarios(language), mode="demo", mode_reason=ai_failure_reason(error))


@app.route("/api/stats", methods=["GET"])
def get_stats():
    db = get_db()
    stats = {
        "total_records": db.execute("SELECT COUNT(*) FROM breach_records").fetchone()[0],
        "cnss_records": db.execute("SELECT COUNT(*) FROM breach_records WHERE breach_source='CNSS'").fetchone()[0],
        "ofppt_records": db.execute("SELECT COUNT(*) FROM breach_records WHERE breach_source='OFPPT'").fetchone()[0],
        "avg_risk": round(db.execute("SELECT AVG(risk_score) FROM breach_records").fetchone()[0] or 0, 1),
        "high_risk_count": db.execute("SELECT COUNT(*) FROM breach_records WHERE risk_score >= 50").fetchone()[0],
        "critical_count": db.execute("SELECT COUNT(*) FROM breach_records WHERE risk_score >= 75").fetchone()[0],
    }
    db.close()
    return jsonify(stats)


@app.route("/api/demo-cin", methods=["GET"])
def get_demo_cin():
    db = get_db()
    record = db.execute(
        "SELECT cin, breach_source FROM breach_records WHERE risk_score >= 60 ORDER BY RANDOM() LIMIT 1"
    ).fetchone()
    db.close()
    if record:
        return jsonify({"cin": record["cin"], "source": record["breach_source"]})
    return jsonify({"error": "No records found"}), 404


if __name__ == "__main__":
    if not OPENAI_API_KEY:
        print("WARNING: OPENAI_API_KEY not set. Demo mode will be used.")
        print("   Set it with: export OPENAI_API_KEY='your-key-here'")
        print()

    print("WIQAYA -- Starting server...")
    print("   http://127.0.0.1:" + os.environ.get("WIQAYA_PORT", "5000"))
    print("   AI total request allowance: " + ("unlimited" if AI_CALL_LIMIT is None else str(AI_CALL_LIMIT)))
    print()
    app.run(debug=False, host="127.0.0.1", port=int(os.environ.get("WIQAYA_PORT", "5000")))
