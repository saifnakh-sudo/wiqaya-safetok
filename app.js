function esc(value) {
    return String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c]));
}
function safeLink(value) {
    try { const u = new URL(value); return u.protocol === "https:" && ["www.cndp.ma","www.dgssi.gov.ma"].includes(u.hostname) ? esc(u.href) : "#"; }
    catch (_) { return "#"; }
}
const STATIC_AR = {"Accueil":"الرئيسية","Scanner":"الفحص","Protection":"الحماية","Simulateur":"المحاكي","Prototype de cybersécurité — Démonstration":"نموذج للأمن السيبراني — عرض تجريبي","Bouclier d'Identite Post-Fuite":"درع حماية الهوية بعد التسريب","Alimente par l'Intelligence Artificielle":"مدعوم بالذكاء الاصطناعي","Inspiré des risques de fuite de données au Maroc, WIQAYA illustre comment comprendre une exposition simulée et mieux se protéger.":"وقاية نموذج مستوحى من مخاطر تسريب البيانات في المغرب لفهم التعرض الافتراضي وحماية الهوية.","Enregistrements":"سجلات اصطناعية","Cas critiques":"حالات حرجة","Sources simulées":"مصادر افتراضية","Verifier mon exposition":"فحص التعرض الافتراضي","CNSS Breach":"تسريب CNSS افتراضي","OFPPT Breach":"تسريب OFPPT افتراضي","Cas simulé":"حالة افتراضية","Comment ca marche":"كيف يعمل","Trois modules de protection":"ثلاث وحدات للحماية","Scanner d'Exposition":"فحص التعرض","Testez un identifiant fictif dans une base de démonstration. Score de risque instantane avec detail des donnees exposees.":"اختبر معرفاً افتراضياً للحصول على مؤشر المخاطر وأنواع البيانات المعرضة.","Plan de Protection IA":"خطة الحماية بالذكاء الاصطناعي","Plan d’action personnalisé (IA ou démonstration), aligne sur les lois marocaines 09-08 et 05-20.":"خطة توعوية شخصية بالذكاء الاصطناعي أو في الوضع التجريبي تستند إلى الإطار القانوني المغربي.","Simulateur de Phishing":"محاكي التصيد","Exercices interactifs avec scenarios d'arnaque realistes ciblant vos donnees exposees.":"تمارين توعوية تفاعلية حول مخاطر التصيد.","Cadre juridique":"الإطار القانوني","Loi 09-08 -- Loi 05-20 -- CNDP -- DGSSI":"القانون 09-08 والقانون 05-20 وCNDP وDGSSI","Alimente par l'IA":"مدعوم بالذكاء الاصطناعي","GPT-4o si configuré ; mode démo sinon":"GPT-4o عند الإعداد، وإلا فالوضع التجريبي","100% synthetique":"بيانات اصطناعية بالكامل","Aucune donnee reelle utilisee":"لا تستخدم بيانات شخصية حقيقية","Verifiez votre exposition":"افحص التعرض الافتراضي","Démonstration uniquement : ne saisissez aucune donnée réelle. Utilisez un identifiant DEMO ou une adresse example.invalid.":"عرض تجريبي فقط: لا تدخل بيانات حقيقية. استخدم معرف DEMO أو بريداً من example.invalid.","Numero CIN":"معرف افتراضي","Adresse Email":"بريد افتراضي","Analyser":"تحليل","Charger un CIN de demo":"تحميل معرف تجريبي","Données synthétiques uniquement":"بيانات اصطناعية فقط","Votre plan personnalise":"خطتك الشخصية","L'IA genere un plan d'action adapte a votre profil, base sur le cadre juridique marocain.":"خطة توعوية تتكيف مع ملف المخاطر الافتراضي، مع مراعاة الإطار المغربي.","Aucun profil de risque":"لا يوجد ملف مخاطر","Effectuez d'abord un scan pour obtenir votre profil de risque.":"أجرِ فحصاً أولاً للحصول على ملف المخاطر.","Aller au Scanner":"الانتقال إلى الفحص","Detectez les arnaques":"تعرف على الاحتيال","Scenarios de phishing realistes bases sur vos donnees exposees. Testez vos reflexes!":"اختبر مهاراتك من خلال سيناريوهات توعوية افتراضية."};
Object.assign(STATIC_AR, {"Académie":"الأكاديمية","Académie WIQAYA":"أكاديمية وقاية","Apprendre. Prévenir.":"تعلم. الوقاية.","Se protéger. Se rétablir.":"الحماية. التعافي.","Une plateforme citoyenne pour apprendre les bons réflexes, comprendre une exposition simulée et agir en toute confiance.":"منصة لتعلم السلوك الآمن وفهم التعرض الافتراضي والتصرف بثقة.","Un parcours de cybersécurité":"مسار الأمن السيبراني","Apprenez les bons réflexes avec des histoires interactives, des défis et des badges.":"تعلم السلوك الآمن عبر قصص وتحديات وشارات تفاعلية."});
Object.assign(STATIC_AR, {"SAFETOK · Académie WIQAYA":"SAFETOK · أكاديمية وقاية","Les vidéos et quiz du véritable SAFETOK, ses conseils, badges et défis, dans votre parcours WIQAYA.":"فيديوهات سيفتوك الأصلية واختباراته ونصائحه وشاراته وتحدياته ضمن مسار وقاية."});
const translatedNodes = new WeakMap();
function localizeStatic() {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) {
        if (node.parentElement?.closest("script,style,#scanResults,#planContent,#phishingContent,#academyRoot")) continue;
        const raw = translatedNodes.get(node) || node.nodeValue;
        const key = raw.trim();
        if (!Object.prototype.hasOwnProperty.call(STATIC_AR,key)) continue;
        translatedNodes.set(node,raw);
        node.nodeValue = currentLanguage === "ar" ? raw.replace(key,STATIC_AR[key]) : raw;
    }
}
var currentLanguage = "fr";
var currentScanType = "cin";
var currentScreen = "landing";
var lastScanResult = null;
var phishingScore = { correct: 0, total: 0 };
var quizAnswers = [];

var T = {
    fr: {
        scanPlaceholderCin: "Identifiant fictif (ex: DEMO000001)",
        scanPlaceholderEmail: "Ex. demo000001@example.invalid",
        emptyTitle:"Aucun profil de risque", emptyText:"Effectuez d’abord un scan pour obtenir votre profil de risque.", goScan:"Aller au scanner", planTitle:"Plan de protection", how:"Comment", scenario:"Scénario", retry:"Réessayer",
        scanBtn: "Analyser",
        scanning: "Analyse en cours...",
        riskCritical: "Risque Critique",
        riskHigh: "Risque Eleve",
        riskMedium: "Risque Moyen",
        riskLow: "Risque Faible",
        score: "Score",
        breachesFound: "fuite(s) detectee(s)",
        exposedData: "Donnees exposees",
        breachSources: "Sources des fuites",
        generatePlan: "Generer mon plan de protection",
        runSimulator: "Lancer le simulateur de phishing",
        planGenerating: "L'IA analyse votre profil de risque et genere un plan personnalise...",
        phishingGenerating: "L'IA genere des scenarios de phishing personnalises...",
        notFoundTitle: "Aucune exposition detectee",
        notFoundText: "Aucune fuite n'a ete trouvee pour cet identifiant dans notre base.",
        notFoundNote: "Cela ne garantit pas que vos donnees n'ont pas ete compromises. La base est uniquement synthétique.",
        isThisScam: "Ce message est-il une arnaque ?",
        btnScam: "C'est une arnaque !",
        btnLegit: "Ca semble legitime",
        correctScam: "Correct ! C'est bien une arnaque.",
        incorrectLegit: "Attention ! C'etait une arnaque.",
        quizScore: "Score de detection",
        generalTips: "Conseils generaux de protection",
        redFlags: "Signaux d'alerte",
        technique: "Technique utilisee",
        correctAction: "Bonne reaction",
        yourRights: "Vos droits",
        resources: "Ressources utiles",
        errorTitle: "Erreur",
        errorApiKey: "Cle API OpenAI non configuree. Configurez la variable OPENAI_API_KEY.",
    },
    ar: {
        scanPlaceholderCin: "معرف افتراضي (مثال: DEMO000001)",
        scanPlaceholderEmail: "بريد افتراضي (demo000001@example.invalid)",
        emptyTitle:"لا يوجد ملف مخاطر", emptyText:"أجر فحصاً أولاً للحصول على ملف المخاطر.", goScan:"الانتقال إلى الفحص", planTitle:"خطة الحماية", how:"كيف", scenario:"سيناريو", retry:"أعد المحاولة",
        scanBtn: "تحليل",
        scanning: "جار التحليل...",
        riskCritical: "خطر حرج",
        riskHigh: "خطر مرتفع",
        riskMedium: "خطر متوسط",
        riskLow: "خطر منخفض",
        score: "النتيجة",
        breachesFound: "تسريب(ات) مكتشفة",
        exposedData: "البيانات المكشوفة",
        breachSources: "مصادر التسريب",
        generatePlan: "انشاء خطة الحماية الخاصة بي",
        runSimulator: "تشغيل محاكي التصيد",
        planGenerating: "يقوم الذكاء الاصطناعي بتحليل ملف المخاطر الخاص بك وانشاء خطة مخصصة...",
        phishingGenerating: "يقوم الذكاء الاصطناعي بانشاء سيناريوهات تصيد مخصصة...",
        notFoundTitle: "لم يتم اكتشاف اي تعرض",
        notFoundText: "لم يتم العثور على اي تسريب لهذا المعرف في قاعدة بياناتنا.",
        notFoundNote: "هذا لا يضمن ان بياناتك لم تتعرض للاختراق.",
        isThisScam: "هل هذه الرسالة احتيالية؟",
        btnScam: "هذا احتيال!",
        btnLegit: "تبدو حقيقية",
        correctScam: "صحيح! هذا فعلا احتيال.",
        incorrectLegit: "انتبه! كانت هذه رسالة احتيالية.",
        quizScore: "نتيجة الكشف",
        generalTips: "نصائح عامة للحماية",
        redFlags: "علامات التحذير",
        technique: "التقنية المستخدمة",
        correctAction: "الاجراء الصحيح",
        yourRights: "حقوقك",
        resources: "موارد مفيدة",
        errorTitle: "خطا",
        errorApiKey: "مفتاح OpenAI API غير مكون.",
    }
};

function t(key) {
    return T[currentLanguage]?.[key] || T["fr"][key] || key;
}

function showScreen(screen) {
    if (screen !== "academy") document.querySelectorAll("#academyRoot video").forEach(video => video.pause());
    currentScreen = screen;
    document.querySelectorAll(".screen").forEach(function(s) { s.classList.remove("active"); });
    var target = document.getElementById("screen-" + screen);
    if (target) target.classList.add("active");
    document.querySelectorAll(".nav-link").forEach(function(link) {
        link.classList.toggle("active", link.dataset.screen === screen);
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
    if (screen === "academy" && typeof renderAcademy === "function") renderAcademy();

    if (screen === "plan" && lastScanResult && lastScanResult.found) {
        var planContent = document.getElementById("planContent");
        if (planContent.querySelector(".empty-state, .error-state")) {
            generateProtectionPlan();
        }
    }
    if (screen === "phishing" && lastScanResult && lastScanResult.found) {
        var phishContent = document.getElementById("phishingContent");
        if (phishContent.querySelector(".empty-state, .error-state")) {
            generatePhishingScenarios();
        }
    }
}

function setLanguage(lang) {
    if (!["fr","ar"].includes(lang) || currentLanguage === lang) return;
    currentLanguage = lang;
    localizeStatic();
    document.documentElement.lang = lang === "ar" ? "ar" : "fr";
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
    document.body.dir = lang === "ar" ? "rtl" : "ltr";

    document.querySelectorAll(".lang-btn").forEach(function(btn) {
        btn.classList.toggle("active",
            (lang === "fr" && btn.textContent.trim() === "FR") ||
            (lang === "ar" && btn.textContent.trim() === "عربي")
        );
    });

    var scanInput = document.getElementById("scanInput");
    if (scanInput) {
        scanInput.placeholder = currentScanType === "cin" ? t("scanPlaceholderCin") : t("scanPlaceholderEmail");
        scanInput.setAttribute("aria-label", scanInput.placeholder);
    }
    const results = document.getElementById("scanResults");
    if (lastScanResult?.found) {
        const checked = Array.from(results.querySelectorAll(".recovery-task input"), c=>c.checked);
        renderScanResults(lastScanResult,results);
        renderRoadmap(lastScanResult,results);
        results.querySelectorAll(".recovery-task input").forEach((cb,i)=>{cb.checked=!!checked[i];cb.dispatchEvent(new Event("change"));});
    } else if (lastScanResult) renderNotFound(lastScanResult,results);
    resetModule("planContent");
    resetModule("phishingContent");
    showScreen(currentScreen);
}

function setScanType(type) {
    currentScanType = type;
    document.getElementById("tabCin").classList.toggle("active", type === "cin");
    document.getElementById("tabEmail").classList.toggle("active", type === "email");
    var input = document.getElementById("scanInput");
    input.placeholder = type === "cin" ? t("scanPlaceholderCin") : t("scanPlaceholderEmail");
    input.value = "";
    input.focus();
}

async function loadDemoCIN() {
    try {
        var res = await fetch("/api/demo-cin");
        var data = await res.json();
        if (data.cin) {
            currentScanType = "cin";
            document.getElementById("tabCin").classList.add("active");
            document.getElementById("tabEmail").classList.remove("active");
            document.getElementById("scanInput").value = data.cin;
            document.getElementById("scanInput").placeholder = t("scanPlaceholderCin");
        }
    } catch (err) {
        console.error("Failed to load demo CIN:", err);
    }
}

async function performScan() {
    var query = document.getElementById("scanInput").value.trim();
    if (!query) {
        document.getElementById("scanInput").focus();
        return;
    }

    var btn = document.getElementById("scanBtn");
    var resultsDiv = document.getElementById("scanResults");

    if (btn.disabled) return;
    lastScanResult = null;
    resetModule("planContent");
    resetModule("phishingContent");
    btn.disabled = true;
    btn.innerHTML = '<div class="spinner" style="width:18px;height:18px;border-width:2px;margin:0;display:inline-block;vertical-align:middle"></div> ' + t("scanning");

    try {
        var res = await fetch("/api/scan", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query: query, type: currentScanType })
        });

        var data = await res.json();
        if (!res.ok) throw new Error(data.error || "Scan indisponible");
        lastScanResult = data;

        resetModule("planContent");
        resetModule("phishingContent");

        resultsDiv.classList.remove("hidden");

        if (data.found) {
            renderScanResults(data, resultsDiv);
            renderRoadmap(data, resultsDiv);
        } else {
            renderNotFound(data, resultsDiv);
        }
    } catch (err) {
        resultsDiv.classList.remove("hidden");
        resultsDiv.innerHTML = renderError(err.message);
    }

    btn.disabled = false;
    btn.innerHTML = t("scanBtn") + ' <i class="ti ti-arrow-right"></i>';
}

function resetModule(containerId) {
    var container = document.getElementById(containerId);
    container.innerHTML = '<div class="empty-state glass-card">' +
        '<div class="empty-ic"><i class="ti ti-shield-off"></i></div>' +
        '<h3>' + t('emptyTitle') + '</h3>' +
        '<p>' + t('emptyText') + '</p>' +
        '<button class="btn-primary" data-action="screen" data-target="scanner">' +
        '<i class="ti ti-radar-2"></i> ' + t('goScan') + '</button></div>';
}

function renderScanResults(data, container) {
    var risk = data.risk;
    var levelClass = risk.level.toLowerCase();
    var riskLabel = t("risk" + capitalize(levelClass));

    var html = '<p class="scan-note">' + (currentLanguage === "ar" ? "مؤشر افتراضي للتوعية وليس احتمالاً حقيقياً للتسريب." : "Score illustratif de sensibilisation, pas une probabilité réelle de compromission.") + '</p>';

    html += '<div class="risk-header ' + levelClass + '">' +
        '<div class="risk-circle" style="border-color:' + risk.color + ';color:' + risk.color + '">' +
        '<div class="risk-num">' + data.risk_score + '</div>' +
        '<div class="risk-of">/100</div></div>' +
        '<div class="risk-level" style="color:' + risk.color + '">' + riskLabel + '</div>' +
        '<div class="risk-count">' + data.total_breaches + ' ' + t("breachesFound") + '</div></div>';

    html += '<div class="exposed-card"><h3><i class="ti ti-alert-triangle"></i> ' + t("exposedData") + '</h3>' +
        '<div class="exposed-grid">';
    data.category_details.forEach(function(cat) {
        var sev = cat.severity || "medium";
        var label = currentLanguage === "ar" ? (cat.ar || cat.fr) : cat.fr;
        html += '<div class="exp-item sev-' + sev + '">' +
            '<i class="ti ti-' + (cat.icon || 'file') + '"></i>' +
            '<span>' + label + '</span></div>';
    });
    html += '</div></div>';

    html += '<div class="exposed-card"><h3><i class="ti ti-database"></i> ' + t("breachSources") + '</h3>';
    data.breaches.forEach(function(breach) {
        var srcClass = breach.source === "CNSS" ? "cnss" : "ofppt";
        var context = currentLanguage === "ar" ? breach.context_ar : breach.context_fr;
        html += '<div class="breach-src">' +
            '<span class="bsrc-badge ' + srcClass + '">' + breach.source + '</span>' +
            '<div><div class="bsrc-info">' + context + '</div>';
        if (breach.employer) html += '<div class="bsrc-info">Employeur: ' + breach.employer + '</div>';
        if (breach.filiere) html += '<div class="bsrc-info">Filiere: ' + breach.filiere + '</div>';
        html += '</div></div>';
    });
    html += '</div>';

    html += '<div class="scan-actions">' +
        '<button class="btn-primary" data-action="screen" data-target="plan">' +
        '<i class="ti ti-shield-check"></i> ' + t("generatePlan") + '</button>' +
        '<button class="btn-secondary" data-action="screen" data-target="phishing">' +
        '<i class="ti ti-fish-hook"></i> ' + t("runSimulator") + '</button></div>';

    html += '<button class="btn-secondary" data-action="screen" data-target="academy">' + (currentLanguage === "ar" ? "تعلم مع سيفتوك" : "Apprendre avec SAFETOK") + '</button>';
    container.innerHTML = html;
}

function renderNotFound(data, container) {
    var titleKey = currentLanguage === "ar" ? "message_ar" : "message_fr";
    var noteKey = currentLanguage === "ar" ? "note_ar" : "note_fr";
    container.innerHTML = '<div class="not-found">' +
        '<i class="ti ti-shield-check"></i>' +
        '<h3>' + t("notFoundTitle") + '</h3>' +
        '<p>' + (data[titleKey] || t("notFoundText")) + '</p>' +
        '<div class="nf-note">' + (data[noteKey] || t("notFoundNote")) + '</div></div>';
}

async function generateProtectionPlan() {
    var container = document.getElementById("planContent");
    if (!lastScanResult || !lastScanResult.found) return;
    const token = lastScanResult.profile_token, language = currentLanguage;

    container.innerHTML = '<div class="plan-loading">' +
        '<div class="spinner"></div>' +
        '<p class="loading-text">' + t("planGenerating") + '</p></div>';

    try {
        var res = await fetch("/api/protection-plan", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ profile_token: token, language: language })
        });
        var data = await res.json();

        if (token !== lastScanResult?.profile_token || language !== currentLanguage) return;
        if (data.error) {
            container.innerHTML = renderError(data.error.includes("API") ? t("errorApiKey") : data.error);
            return;
        }
        if (token !== lastScanResult?.profile_token || language !== currentLanguage) return;
        renderProtectionPlan(data.plan, container);
        showMode(container, data.mode, data.mode_reason);
    } catch (err) {
        if (token !== lastScanResult?.profile_token || language !== currentLanguage) return;
        container.innerHTML = renderError(err.message);
    }
}

function renderProtectionPlan(plan, container) {
    var html = '<div class="plan-wrap">';

    html += '<div class="plan-header">' +
        '<h3><i class="ti ti-shield-check"></i> ' + t('planTitle') + '</h3>' +
        '<p>' + esc((plan.summary || "")) + '</p></div>';

    html += '<div class="plan-steps">';
    if (plan.steps && Array.isArray(plan.steps)) {
        plan.steps.forEach(function(step, i) {
            html += '<div class="plan-step">' +
                '<div class="step-num">' + (i + 1) + '</div>' +
                '<div class="step-body">' +
                '<h4>' + esc((step.title || "")) + '</h4>' +
                '<div class="step-desc">' + esc((step.description || "")) + '</div>';
            if (step.how) html += '<div class="step-desc"><strong>' + t('how') + ':</strong> ' + esc(step.how) + '</div>';
            html += '<div class="step-tags">';
            if (step.timeline) html += '<span class="step-tag' + (step.priority <= 2 ? ' urgent' : '') + '"><i class="ti ti-clock"></i> ' + esc(step.timeline) + '</span>';
            html += '</div></div></div>';
        });
    }
    html += '</div>';

    if (plan.resources && Array.isArray(plan.resources) && plan.resources.length > 0) {
        html += '<div class="plan-resources"><h3>' + t("resources") + '</h3>';
        plan.resources.forEach(function(r) {
            html += '<a href="' + safeLink(r.url) + '" class="res-link" target="_blank" rel="noopener">' +
                '<i class="ti ti-external-link"></i> ' +
                '<strong>' + esc((r.name || "")) + '</strong>' +
                (r.description ? ' -- ' + esc(r.description) : '') + '</a>';
        });
        html += '</div>';
    }

    if (plan.legal_rights) {
        html += '<div class="plan-legal"><i class="ti ti-gavel"></i>' +
            '<strong>' + t("yourRights") + ':</strong> ' + esc(plan.legal_rights) + '</div>';
    }

    html += '</div>';
    container.innerHTML = html;
}

async function generatePhishingScenarios() {
    var container = document.getElementById("phishingContent");
    if (!lastScanResult || !lastScanResult.found) return;
    const token = lastScanResult.profile_token, language = currentLanguage;

    phishingScore = { correct: 0, total: 0 };

    container.innerHTML = '<div class="phishing-loading">' +
        '<div class="spinner"></div>' +
        '<p class="loading-text">' + t("phishingGenerating") + '</p></div>';

    try {
        var res = await fetch("/api/phishing-simulator", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ profile_token: token, language: language })
        });
        var data = await res.json();

        if (token !== lastScanResult?.profile_token || language !== currentLanguage) return;
        if (data.error) {
            container.innerHTML = renderError(data.error.includes("API") ? t("errorApiKey") : data.error);
            return;
        }
        if (token !== lastScanResult?.profile_token || language !== currentLanguage) return;
        renderPhishingScenarios(data.scenarios, container);
        showMode(container, data.mode, data.mode_reason);
    } catch (err) {
        if (token !== lastScanResult?.profile_token || language !== currentLanguage) return;
        container.innerHTML = renderError(err.message);
    }
}

function renderPhishingScenarios(data, container) {
    var scenarios = data.scenarios || [];
    var tips = data.general_tips || [];
    quizAnswers = scenarios.map(s => s.is_scam !== false);

    var html = '<div class="phish-score" id="phishScoreCard">' +
        '<div class="ps-val" id="phishScoreVal">0/' + scenarios.length + '</div>' +
        '<div class="ps-lbl">' + t("quizScore") + '</div></div>';

    var typeIcons = { sms: "message-2", email: "mail", call: "phone", whatsapp: "brand-whatsapp" };

    scenarios.forEach(function(scenario, idx) {
        var icon = typeIcons[scenario.type] || "message";
        html += '<div class="scenario" id="scenario-' + idx + '">' +
            '<div class="scenario-head">' +
            '<div class="sc-type ' + esc(scenario.type) + '"><i class="ti ti-' + esc(icon) + '"></i> ' +
            esc(scenario.type_label || String(scenario.type).toUpperCase()) + '</div>' +
            '<span class="sc-badge">' + t('scenario') + ' ' + (idx + 1) + '</span></div>';

        html += '<div class="sc-message">' +
            '<div class="msg-from">' + esc((scenario.sender || "Inconnu")) + '</div>';
        if (scenario.subject) html += '<div class="msg-subj">' + esc(scenario.subject) + '</div>';
        html += esc(scenario.content || "") + '</div>';

        html += '<div class="quiz-bar" id="quiz-' + idx + '">' +
            '<span class="quiz-q">' + t("isThisScam") + '</span>' +
            '<div class="quiz-btns">' +
            '<button class="qbtn qbtn-scam" data-action="quiz" data-index="' + idx + '" data-answer="true">' + t("btnScam") + '</button>' +
            '<button class="qbtn qbtn-legit" data-action="quiz" data-index="' + idx + '" data-answer="false">' + t("btnLegit") + '</button>' +
            '</div></div>';

        html += '<div class="sc-flags" id="flags-' + idx + '" style="display:none">' +
            '<h4><i class="ti ti-alert-triangle"></i> ' + t("redFlags") + '</h4>';
        (scenario.red_flags || []).forEach(function(flag, fi) {
            html += '<div class="flag"><div class="flag-n">' + (fi + 1) + '</div>' +
                '<div class="flag-body"><strong>' + esc((flag.flag || "")) + '</strong>' +
                '<span>' + esc((flag.explanation || "")) + '</span></div></div>';
        });
        html += '</div>';

        if (scenario.technique) {
            html += '<div class="sc-technique" id="tech-' + idx + '" style="display:none">' +
                '<strong><i class="ti ti-bulb"></i> ' + t("technique") + ':</strong> ' + esc(scenario.technique) + '</div>';
        }
        if (scenario.correct_action) {
            html += '<div class="sc-action" id="act-' + idx + '" style="display:none">' +
                '<strong><i class="ti ti-check"></i> ' + t("correctAction") + ':</strong> ' + esc(scenario.correct_action) + '</div>';
        }

        html += '</div>';
    });

    if (tips.length > 0) {
        html += '<div class="gen-tips"><h3><i class="ti ti-bulb"></i> ' + t("generalTips") + '</h3>';
        tips.forEach(function(tip) {
            html += '<div class="tip-row"><i class="ti ti-check"></i><span>' + esc(tip) + '</span></div>';
        });
        html += '</div>';
    }

    container.innerHTML = html;
}

function answerQuiz(idx, saidScam) {
    var target = document.getElementById("quiz-" + idx);
    if (!target || target.dataset.answered) return;
    target.dataset.answered = "true";
    phishingScore.total++;
    var isCorrect = saidScam === quizAnswers[idx];
    if (isCorrect) phishingScore.correct++;

    var quiz = document.getElementById("quiz-" + idx);
    var flags = document.getElementById("flags-" + idx);
    var tech = document.getElementById("tech-" + idx);
    var act = document.getElementById("act-" + idx);

    if (quiz) {
        quiz.style.background = isCorrect ? "rgba(34,197,94,.15)" : "rgba(239,68,68,.15)";
        quiz.style.borderColor = isCorrect ? "rgba(34,197,94,.3)" : "rgba(239,68,68,.3)";
        quiz.innerHTML = '<span class="quiz-q" style="color:' + (isCorrect ? "#22C55E" : "#EF4444") + '">' +
            '<i class="ti ti-' + (isCorrect ? 'check' : 'x') + '"></i> ' +
            (quizAnswers[idx] ? (isCorrect ? t("correctScam") : t("incorrectLegit")) : (currentLanguage === "ar" ? (isCorrect ? "صحيح، هذه رسالة سليمة في المثال." : "هذه رسالة سليمة في المثال.") : (isCorrect ? "Correct ! Ce message est légitime dans cet exemple." : "Ce message est légitime dans cet exemple."))) + '</span>';
    }
    if (flags) flags.style.display = "block";
    if (tech) tech.style.display = "block";
    if (act) act.style.display = "block";

    var scoreEl = document.getElementById("phishScoreVal");
    if (scoreEl) {
        scoreEl.textContent = phishingScore.correct + "/" + quizAnswers.length;
        scoreEl.style.color = phishingScore.correct === phishingScore.total ? "#22C55E" : "#EF4444";
    }
}

async function loadStats() {
    try {
        var res = await fetch("/api/stats");
        var stats = await res.json();
        if (!res.ok) throw new Error("Stats unavailable");
        var totalEl = document.getElementById("statTotal");
        var criticalEl = document.getElementById("statCritical");
        if (totalEl) animateNumber(totalEl, stats.total_records);
        if (criticalEl) animateNumber(criticalEl, stats.critical_count);
    } catch (err) {
        console.error("Stats load failed:", err);
    }
}

function animateNumber(el, target) {
    var duration = 1200;
    var startTime = performance.now();
    function update(now) {
        var progress = Math.min((now - startTime) / duration, 1);
        var eased = 1 - Math.pow(1 - progress, 3);
        el.textContent = Math.round(target * eased).toLocaleString();
        if (progress < 1) requestAnimationFrame(update);
    }
    requestAnimationFrame(update);
}

function capitalize(str) {
    return str.charAt(0).toUpperCase() + str.slice(1).toLowerCase();
}

const AI_MODE_REASONS = {
    missing_key: ["Aucune clé API n’était configurée au démarrage. Configurez-la dans ce terminal, puis redémarrez WIQAYA.", "لم يكن مفتاح API مضبوطاً عند التشغيل. اضبطه في هذه الطرفية ثم أعد تشغيل وقاية."],
    disabled: ["L’IA est désactivée : WIQAYA_AI_CALL_LIMIT vaut 0. Définissez une limite positive avant de redémarrer.", "الذكاء الاصطناعي معطل لأن WIQAYA_AI_CALL_LIMIT يساوي 0. اضبط حداً موجباً قبل إعادة التشغيل."],
    call_limit: ["Le nombre maximal de tentatives IA de cette session est atteint, y compris les tentatives échouées. Vérifiez la configuration avant de redémarrer.", "بلغت هذه الجلسة حد محاولات الذكاء الاصطناعي بما فيها المحاولات الفاشلة. تحقق من الإعدادات قبل إعادة التشغيل."],
    sdk_missing: ["Le module OpenAI manque dans le Python utilisé par le serveur. Arrêtez le serveur puis lancez RUN_WIQAYA.cmd depuis le dossier du projet.", "مكتبة OpenAI غير مثبتة في بيئة Python المستخدمة. أوقف الخادم ثم شغل RUN_WIQAYA.cmd من مجلد المشروع."],
    authentication: ["OpenAI a refusé l’authentification. Vérifiez votre clé API et redémarrez le serveur après correction.", "رفضت OpenAI المصادقة. تحقق من مفتاح API وأعد تشغيل الخادم بعد التصحيح."],
    quota: ["OpenAI signale un crédit épuisé ou une limite de dépenses atteinte. Vérifiez la facturation et les limites du projet avant de réessayer.", "أبلغت OpenAI عن نفاد الرصيد أو بلوغ حد الإنفاق. تحقق من الفوترة وحدود المشروع قبل المحاولة مجدداً."],
    rate_limit: ["OpenAI limite temporairement les requêtes. Attendez avant de réessayer.", "تحد OpenAI من الطلبات مؤقتاً. انتظر قبل إعادة المحاولة."],
    access_denied: ["OpenAI refuse l’accès avec cette configuration. Vérifiez les autorisations et restrictions de votre projet.", "ترفض OpenAI الوصول بهذا الإعداد. تحقق من صلاحيات المشروع وقيوده."],
    model_unavailable: ["Le modèle demandé n’est pas accessible à votre projet OpenAI. Vérifiez son accès dans les paramètres du projet.", "النموذج المطلوب غير متاح لمشروع OpenAI. تحقق من إتاحته في إعدادات المشروع."],
    invalid_request: ["OpenAI a refusé les paramètres de la requête. La configuration du modèle doit être vérifiée.", "رفضت OpenAI إعدادات الطلب. يجب التحقق من إعداد النموذج."],
    connection: ["Connexion à OpenAI impossible. Vérifiez la connexion réseau, le proxy ou le pare-feu.", "تعذر الاتصال بـ OpenAI. تحقق من الشبكة أو الوكيل أو جدار الحماية."],
    timeout: ["OpenAI n’a pas répondu à temps. Réessayez plus tard.", "لم تستجب OpenAI في الوقت المحدد. حاول لاحقاً."],
    invalid_response: ["La réponse IA n’a pas passé la validation. Le contenu de démonstration reste disponible.", "لم تجتز استجابة الذكاء الاصطناعي التحقق. يبقى المحتوى التجريبي متاحاً."],
    provider_unavailable: ["OpenAI est temporairement indisponible. Réessayez plus tard.", "خدمة OpenAI غير متاحة مؤقتاً. حاول لاحقاً."],
    provider_error: ["Une erreur empêche l’activation de l’IA. Vérifiez l’environnement Python et la configuration du service.", "يمنع خطأ تشغيل الذكاء الاصطناعي. تحقق من بيئة Python وإعدادات الخدمة."]
};

function showMode(container, mode, reason) {
    var note = document.createElement("p");
    note.className = "scan-note ai-status " + (mode === "ai" ? "ai-active" : "ai-demo");
    note.setAttribute("role", "status");
    note.textContent = mode === "ai" ? (currentLanguage === "ar" ? "محتوى مولد بالذكاء الاصطناعي" : "Contenu généré par IA") : (currentLanguage === "ar" ? "وضع تجريبي بدون الذكاء الاصطناعي" : "Mode démonstration — contenu prédéfini, sans IA");
    if (mode !== "ai" && Object.prototype.hasOwnProperty.call(AI_MODE_REASONS, reason)) {
        note.dataset.reason = reason;
        const detail = document.createElement("span");
        detail.textContent = AI_MODE_REASONS[reason][currentLanguage === "ar" ? 1 : 0];
        note.append(detail);
    }
    container.prepend(note);
}

function renderError(message) {
    return '<div class="error-state">' +
        '<i class="ti ti-alert-circle"></i>' +
        '<h3>' + t("errorTitle") + '</h3>' +
        '<p>' + esc(message) + '</p></div>';
}

document.addEventListener("DOMContentLoaded", function() {
    loadStats();
    var scanInput = document.getElementById("scanInput");
    if (scanInput) {
        scanInput.addEventListener("keydown", function(e) {
            if (e.key === "Enter") performScan();
        });
    }
});

function renderRoadmap(profile, container) {
    const ar = currentLanguage === "ar";
    const cats = new Set(profile.all_exposed_categories || []);
    const tasks = [
        [ar ? "تأمين الحسابات بكلمات مرور فريدة والمصادقة الثنائية" : "Sécuriser les comptes avec des mots de passe uniques et la double authentification", ar ? "اليوم" : "Aujourd’hui"],
        [ar ? "التحقق من أي طلب غير متوقع عبر قناة رسمية" : "Vérifier toute demande inattendue par un canal officiel", ar ? "اليوم" : "Aujourd’hui"]
    ];
    if (cats.has("bank_account") || cats.has("salary")) tasks.push([ar ? "مراجعة التنبيهات البنكية والتواصل مع البنك عند الاشتباه" : "Vérifier les alertes bancaires et contacter sa banque en cas de doute", ar ? "اليوم" : "Aujourd’hui"]);
    if (cats.has("cin") || cats.has("birth_date")) tasks.push([ar ? "مراقبة محاولات انتحال الهوية وحفظ الأدلة" : "Surveiller les tentatives d’usurpation d’identité et conserver les preuves", ar ? "هذا الأسبوع" : "Cette semaine"]);
    if (cats.has("email") || cats.has("phone")) tasks.push([ar ? "مراجعة إعدادات استرداد الحساب وتنبيهات الاتصال" : "Vérifier les options de récupération et les alertes de connexion", ar ? "هذا الأسبوع" : "Cette semaine"]);
    tasks.push([ar ? "مراجعة إرشادات الجهات الرسمية" : "Consulter les recommandations des autorités officielles", ar ? "هذا الأسبوع" : "Cette semaine"]);
    const panel = document.createElement("section");
    panel.className = "glass-card recovery-roadmap";
    const title = document.createElement("h3");
    title.textContent = ar ? "مسار التعافي الشخصي" : "Mon parcours de récupération";
    const desc = document.createElement("p");
    desc.textContent = ar ? "تمرين اصطناعي: الإنجاز لا يعني انخفاض الخطر الحقيقي." : "Exercice synthétique : la progression mesure les actions déclarées, pas une réduction réelle du risque.";
    const count = document.createElement("p");
    count.setAttribute("aria-live","polite");
    const progress = document.createElement("progress");
    progress.max = tasks.length; progress.value = 0;
    progress.setAttribute("aria-label",ar ? "التقدم" : "Progression des actions");
    panel.append(title,desc,count,progress);
    const checks = [];
    tasks.forEach(([task,when]) => {
        const label = document.createElement("label");
        label.className = "recovery-task";
        const cb = document.createElement("input"); cb.type = "checkbox";
        checks.push(cb);
        const span = document.createElement("span"); span.textContent = when + " — " + task;
        label.append(cb,span); panel.append(label);
        cb.addEventListener("change",update);
    });
    function update() {
        progress.value = checks.filter(c => c.checked).length;
        count.textContent = progress.value + " / " + tasks.length + (ar ? " إجراءات مكتملة" : " actions réalisées");
    }
    update();
    const download = document.createElement("button"); download.className = "btn-secondary";
    download.textContent = ar ? "تنزيل ملخص الاستجابة" : "Télécharger mon bilan de réponse";
    download.addEventListener("click", () => {
        const lines = ["WIQAYA — Simulation / Démonstration",new Date().toISOString(),"Score initial illustratif / illustrative score: "+profile.risk_score+"/100","Actions: "+progress.value+"/"+tasks.length,"",...tasks.map(([task,when],i)=>(checks[i].checked?"[x] ":"[ ] ")+when+" — "+task),"","No real breach verified. No personal identifiers included."];
        const url = URL.createObjectURL(new Blob([lines.join("\n")],{type:"text/plain;charset=utf-8"}));
        const link = document.createElement("a"); link.href=url; link.download="wiqaya-recovery-demo.txt"; link.click(); setTimeout(()=>URL.revokeObjectURL(url),1000);
    });
    panel.append(download); container.append(panel);
}

document.addEventListener("click",event=>{
    const el=event.target.closest("[data-action]");
    if (!el) return;
    const action=el.dataset.action, value=el.dataset.target;
    if (el.tagName==="A") event.preventDefault();
    if(action==="screen" && ["landing","scanner","plan","phishing","academy"].includes(value)) showScreen(value);
    else if(action==="language") setLanguage(value);
    else if(action==="scan-type" && ["cin","email"].includes(value)) setScanType(value);
    else if(action==="scan") performScan();
    else if(action==="demo") loadDemoCIN();
    else if(action==="quiz") answerQuiz(Number(el.dataset.index),el.dataset.answer==="true");
});
document.addEventListener("keydown",event=>{
    if ((event.key==="Enter" || event.key===" ") && event.target.matches('[role="button"][data-action]')) {
        event.preventDefault(); event.target.click();
    }
});
