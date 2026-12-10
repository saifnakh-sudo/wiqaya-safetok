"use strict";
// Genuine SAFETOK content inside WIQAYA. No analytics or paid API.
(() => {
    const key = "wiqaya-safetok-v1";
    let data, media = {}, activeTab = "shorts", originalEnglish = false;
    let selectedVideo = "short1", requestVersion = 0, contentPromise;
    let solved = new Set(), watched = new Set(), storageAvailable = true;
    const text = (fr, ar, en = fr) => originalEnglish ? en : currentLanguage === "ar" ? ar : fr;
    const content = value => value[originalEnglish ? "en" : currentLanguage] || value.en;
    const el = acEl;
    const button = (label, action, cls = "btn-secondary") => acButton(label, action, cls);
    const questions = () => data.groups.flatMap(group => group.questions);
    const duration = video => `${Math.floor(video.duration_seconds / 60)}:${String(Math.floor(video.duration_seconds % 60)).padStart(2, "0")}`;

    function loadProgress() {
        try {
            const raw = JSON.parse(localStorage.getItem(key) || "{}");
            solved = new Set((Array.isArray(raw?.solved) ? raw.solved : []).filter(id => questions().some(q => q.id === id)));
            watched = new Set((Array.isArray(raw?.watched) ? raw.watched : []).filter(id => data.videos.some(v => v.id === id)));
        } catch (_) { solved = new Set(); watched = new Set(); }
    }
    function saveProgress() {
        try { localStorage.setItem(key, JSON.stringify({ solved: [...solved], watched: [...watched] })); }
        catch (_) { storageAvailable = false; }
    }
    async function loadContent() {
        if (!contentPromise) contentPromise = Promise.all([
            fetch("/static/data/safetok-content.json").then(r => { if (!r.ok) throw Error("content"); return r.json(); }),
            fetch("/api/safetok/media").then(r => { if (!r.ok) throw Error("media"); return r.json(); })
        ]).then(([source, status]) => { data = source; media = status.videos; loadProgress(); })
          .catch(error => { contentPromise = undefined; throw error; });
        return contentPromise;
    }
    function updateMetrics() {
        const metric = document.getElementById("st-quiz-metric");
        if (!metric) return;
        metric.textContent = `${solved.size}/${questions().length}`;
        document.getElementById("st-watch-metric").textContent = `${watched.size}/${data.videos.length}`;
        document.getElementById("st-points-metric").textContent = String(solved.size * 100 + watched.size * 25);
        document.getElementById("st-progress").value = solved.size;
    }
    function chooseTab(id) { activeTab = id; renderAcademy(); }

    window.renderAcademy = async function () {
        const version = ++requestVersion;
        const root = document.getElementById("academyRoot");
        if (!data) {
            root.replaceChildren(el("p", "ac-muted", text("Chargement de SAFETOK…", "جار تحميل سيفتوك…", "Loading SAFETOK…")));
            try { await loadContent(); }
            catch (_) {
                if (version !== requestVersion) return;
                root.replaceChildren(el("p", "ac-feedback", text("SAFETOK est indisponible. Réessayez.", "سيفتوك غير متاح. حاول مجدداً.", "SAFETOK is unavailable. Please retry.")), button(text("Réessayer", "إعادة المحاولة", "Retry"), renderAcademy));
                return;
            }
        }
        if (version !== requestVersion) return;
        root.querySelectorAll("video").forEach(video => video.pause());
        root.replaceChildren();
        root.dir = originalEnglish ? "ltr" : currentLanguage === "ar" ? "rtl" : "ltr";
        root.lang = originalEnglish ? "en" : currentLanguage;
        const head = el("div", "st-head"), identity = el("div");
        identity.append(el("p", "ac-kicker", "WIQAYA / SAFETOK"), el("h1", "st-title", text("Un réflexe. Une longueur d’avance.", "خطوة واعية. حماية أفضل.", "Stream the Future, Secure Your World")), el("p", "ac-muted", text("Les shorts, quiz et défis du véritable SAFETOK. Apprenez, puis passez à l’action avec WIQAYA.", "فيديوهات واختبارات وتحديات سيفتوك الأصلية. تعلم ثم اتخذ خطوات الحماية مع وقاية.", "The genuine SAFETOK shorts, quizzes, tips, achievements and ranking — connected to WIQAYA.")));
        const language = button(originalEnglish ? "FR / عربي" : "Original · EN", () => { originalEnglish = !originalEnglish; renderAcademy(); });
        language.setAttribute("aria-pressed", String(originalEnglish));
        head.append(identity, language); root.append(head);
        const metrics = el("div", "ac-metrics st-metrics");
        for (const [id, value, label] of [
            ["st-quiz-metric", `${solved.size}/${questions().length}`, text("Quiz réussis", "اختبارات ناجحة", "Quizzes solved")],
            ["st-watch-metric", `${watched.size}/${data.videos.length}`, text("Vidéos terminées", "فيديوهات مكتملة", "Videos completed")],
            ["st-points-metric", solved.size * 100 + watched.size * 25, text("Points sur cet appareil", "نقاط على هذا الجهاز", "Points on this device")]
        ]) { const box = el("div", "ac-metric"), number = el("strong", "", String(value)); number.id = id; box.append(number, el("small", "ac-muted", label)); metrics.append(box); }
        const progress = el("progress", "ac-progress"); progress.id = "st-progress"; progress.max = questions().length; progress.value = solved.size; progress.setAttribute("aria-label", text("Progression des quiz", "تقدم الاختبارات", "Quiz progress"));
        root.append(metrics, progress);
        if (!storageAvailable) root.append(el("p", "st-notice", text("Stockage indisponible : votre progression dure uniquement cette session.", "التخزين غير متاح: يستمر التقدم في هذه الجلسة فقط.", "Storage is unavailable; progress lasts only for this session.")));
        const nav = el("nav", "st-nav"); nav.setAttribute("aria-label", text("Rubriques SAFETOK", "أقسام سيفتوك", "SAFETOK sections"));
        const tabs = [
            ["shorts", "01", text("Shorts", "فيديوهات", "Shorts")], ["quizzes", "02", text("Quiz", "اختبارات", "Quizzes")],
            ["tips", "03", text("Conseils", "نصائح", "Tips")], ["badges", "04", text("Badges", "شارات", "Achievements")],
            ["ranking", "05", text("Classement", "الترتيب", "Ranking")], ["stories", "+", text("Parcours WIQAYA", "مسار وقاية", "WIQAYA stories")]
        ];
        for (const [id, number, label] of tabs) {
            const tab = button(`${number}  ${label}`, () => chooseTab(id), "st-tab");
            tab.dataset.tab = id; tab.classList.toggle("selected", id === activeTab); tab.setAttribute("aria-pressed", String(id === activeTab)); tab.setAttribute("aria-controls", "st-panel"); nav.append(tab);
        }
        const panel = el("div", "st-panel"); panel.id = "st-panel";
        root.append(nav, panel);
        if (activeTab === "shorts") renderShorts(panel);
        else if (activeTab === "quizzes") renderQuizzes(panel);
        else if (activeTab === "tips") renderTips(panel);
        else if (activeTab === "badges") renderBadges(panel);
        else if (activeTab === "ranking") renderRanking(panel);
        else { const stories = el("div"); stories.id = "storiesRoot"; panel.append(stories); renderStories(); }
        const actions = el("div", "st-actions");
        actions.append(el("p", "ac-muted", text("Sans compte. Progression locale, sans identifiant personnel ni envoi à une IA.", "دون حساب. تقدم محلي دون معرف شخصي أو إرسال إلى الذكاء الاصطناعي.", "No account. Local progress; no personal identifiers or AI requests.")), button(text("Essayer le scanner WIQAYA →", "جرب فحص وقاية ←", "Try the WIQAYA scanner →"), () => showScreen("scanner"), "btn-primary"), button(text("Exporter ma progression", "تصدير تقدمي", "Export progress"), exportProgress), button(text("Effacer ma progression", "حذف تقدمي", "Reset progress"), () => {
            if (!confirm(text("Effacer les quiz, vidéos et leçons enregistrés sur ce navigateur ?", "حذف الاختبارات والفيديوهات والدروس المحفوظة في هذا المتصفح؟", "Clear quizzes, videos and stories saved in this browser?"))) return;
            solved.clear(); watched.clear(); completed.clear(); activeLesson = null; saveProgress(); saveAcademy(); renderAcademy();
        })); root.append(actions);
    };

    function renderShorts(panel) {
        const video = data.videos.find(v => v.id === selectedVideo) || data.videos[0];
        const feature = el("div", "st-feature"), player = el("div", "st-player");
        if (media[video.filename]) {
            const film = el("video"); film.controls = true; film.playsInline = true; film.preload = "metadata"; film.src = "/media/safetok/" + video.filename;
            film.setAttribute("aria-label", content(video.title));
            const status = el("p", "ac-muted"); status.setAttribute("role", "status");
            film.addEventListener("ended", () => { watched.add(video.id); saveProgress(); updateMetrics(); status.textContent = text("Vidéo terminée · +25 points une seule fois", "اكتمل الفيديو · 25 نقطة مرة واحدة", "Video completed · 25 points awarded once"); });
            film.addEventListener("error", () => { status.textContent = text("Lecture impossible. Vérifiez le fichier local ou essayez un autre navigateur.", "تعذرت القراءة. تحقق من الملف المحلي أو جرب متصفحاً آخر.", "Playback failed. Check the local file or try another browser."); });
            player.append(film, status);
        } else {
            player.append(el("span", "st-play-symbol", "▷"), el("h3", "", text("Vidéo locale non installée", "الفيديو المحلي غير مثبت", "Local video not installed")), el("p", "ac-muted", text("Les vidéos originales restent locales en attendant la vérification des droits. Consultez le guide d’installation du projet.", "تبقى الفيديوهات الأصلية محلية إلى حين التحقق من الحقوق. راجع دليل تثبيت المشروع.", "Original videos stay local pending rights verification. See the project setup guide.")));
        }
        const about = el("div", "st-feature-copy");
        about.append(el("p", "ac-kicker", `SAFETOK / ${String(data.videos.indexOf(video) + 1).padStart(2, "0")} · 11`), el("h2", "", content(video.title)), el("p", "ac-muted", text("Une courte vidéo pour découvrir les risques numériques. Testez ensuite vos réflexes dans les quiz.", "فيديو قصير لفهم المخاطر الرقمية. اختبر مهاراتك بعده في الاختبارات.", "Discover digital risks in a short video. Then test your reflexes in the quizzes.")), button(text("Passer aux quiz →", "انتقل للاختبارات ←", "Try the quizzes →"), () => chooseTab("quizzes"), "btn-primary"), el("p", "st-small ac-muted", text("Médias originaux, langues et son d’origine. Aucune transcription n’était fournie dans l’archive.", "وسائط أصلية بلغاتها وأصواتها. لم يتضمن الأرشيف نصوصاً مفرغة.", "Original media, language and audio. No transcripts were supplied in the archive.")));
        feature.append(player, about); panel.append(feature);
        const toolbar = el("div", "st-toolbar"); toolbar.append(el("h2", "", text("La collection SAFETOK", "مجموعة سيفتوك", "SAFETOK collection")), button(text("Actualiser les médias", "تحديث الوسائط", "Refresh media"), async () => {
            try { const response = await fetch("/api/safetok/media"); if (!response.ok) throw Error(); media = (await response.json()).videos; renderAcademy(); }
            catch (_) { toolbar.append(el("p", "ac-feedback", text("Actualisation impossible. Réessayez.", "تعذر التحديث. حاول مجدداً.", "Refresh failed. Try again."))); }
        })); panel.append(toolbar);
        const grid = el("div", "st-video-grid");
        data.videos.forEach((v, index) => {
            const card = button("", () => { selectedVideo = v.id; renderAcademy(); }, "st-video-card"); card.dataset.video = v.id; card.setAttribute("aria-pressed", String(v.id === video.id));
            card.append(el("span", "st-video-number", String(index + 1).padStart(2, "0") + " / " + duration(v)), el("span", "st-video-title", content(v.title)), el("span", "st-small ac-muted", watched.has(v.id) ? text("Terminé ✓", "مكتمل ✓", "Completed ✓") : media[v.filename] ? text("Lire le short ↗", "شاهد الفيديو ↗", "Play short ↗") : text("À installer localement", "يثبت محلياً", "Local install required"))); grid.append(card);
        }); panel.append(grid);
        panel.append(el("p", "st-small ac-muted", text("11 vidéos présentes dans l’archive. Le douzième emplacement « Soon » n’avait aucun fichier.", "الأرشيف يتضمن 11 فيديو. خانة قريباً الثانية عشرة لم تتضمن ملفاً.", "The archive contains 11 videos. Its twelfth “Soon” slot had no file.")));
    }

    function renderQuizzes(panel) {
        panel.append(el("h2", "", text("Testez vos réflexes, thème par thème.", "اختبر مهاراتك حسب الموضوع.", "Test your cyber knowledge.")), el("p", "ac-muted", text("23 questions du SAFETOK original. Réessayez librement ; chaque réussite compte une seule fois.", "23 سؤالاً من سيفتوك الأصلي. حاول مجدداً بحرية؛ يحسب كل نجاح مرة واحدة.", "23 original SAFETOK questions. Retry freely; each solved question counts once.")));
        data.groups.forEach((group, index) => {
            const details = el("details", "st-quiz-group"); details.open = index === 0;
            details.append(el("summary", "", `${String(index + 1).padStart(2, "0")}  ${content(group.title)} · ${group.questions.length}`));
            for (const question of group.questions) {
                const card = el("article", "st-question"); card.dataset.question = question.id; card.append(el("h3", "", content(question.question)));
                const choices = el("div", "st-choices"), feedback = el("p", "st-feedback"); feedback.setAttribute("role", "status");
                if (solved.has(question.id)) feedback.textContent = text("Réussi. ", "نجحت. ", "Solved. ") + content(question.explanation);
                question.options.forEach((option, choiceIndex) => {
                    const optionButton = button(content(option), () => {
                        const correct = choiceIndex === question.answer;
                        feedback.textContent = (correct ? text("Bravo ! ", "أحسنت! ", "Correct! ") : text("Réessayez. ", "حاول مجدداً. ", "Try again. ")) + content(question.explanation);
                        feedback.classList.toggle("incorrect", !correct);
                        if (correct) { solved.add(question.id); saveProgress(); updateMetrics(); choices.querySelectorAll("button").forEach(b => b.disabled = true); optionButton.classList.add("correct"); }
                    }, "ac-option");
                    optionButton.disabled = solved.has(question.id);
                    if (solved.has(question.id) && choiceIndex === question.answer) optionButton.classList.add("correct");
                    choices.append(optionButton);
                }); card.append(choices, feedback); details.append(card);
            } panel.append(details);
        });
    }
    function renderTips(panel) {
        panel.append(el("h2", "", text("Les gestes à garder. Les pièges à éviter.", "عادات مفيدة ومخاطر يجب تجنبها.", "Tips, do’s & don’ts.")));
        const grid = el("div", "ac-grid");
        data.tips.forEach(tip => { const card = el("article", "ac-panel st-tip"); card.append(el("h3", "", content(tip.title)), el("p", "st-do", "✓ " + content(tip.do)), el("p", "ac-muted", "× " + content(tip.dont))); grid.append(card); }); panel.append(grid);
    }
    function renderBadges(panel) {
        panel.append(el("h2", "", text("Vos progrès deviennent des réflexes.", "تقدمك يبني عادات آمنة.", "Your cyber achievements.")));
        const phishing = data.groups.find(g => g.id === "phishing-section").questions;
        const badges = [["◈", text("Quiz conquis", "إتقان الاختبارات", "Quizzes Conquered"), solved.size, questions().length], ["◎", text("Maître du phishing", "إتقان كشف التصيد", "Phishing Master"), phishing.filter(q => solved.has(q.id)).length, phishing.length], ["✧", text("Cyber Hero", "بطل رقمي", "Cyber Hero"), solved.size + watched.size + completed.size, questions().length + data.videos.length + lessons.length]];
        const grid = el("div", "st-badges");
        for (const [symbol, name, score, total] of badges) {
            const card = el("article", "ac-panel st-badge"); card.classList.toggle("earned", score === total);
            const progress = el("progress", "ac-progress"); progress.max = total; progress.value = score; progress.setAttribute("aria-label", name);
            card.append(el("span", "st-badge-symbol", symbol), el("h3", "", name), el("p", "ac-muted", `${score}/${total} · ${Math.round(score / total * 100)}%`), progress, el("p", "ac-tag", score === total ? text("DÉBLOQUÉ", "مفتوحة", "UNLOCKED") : text("EN COURS", "قيد التقدم", "IN PROGRESS"))); grid.append(card);
        } panel.append(grid, el("p", "ac-muted", text("Badges de pratique locale, sans certification de sécurité.", "شارات تدريب محلية وليست شهادة أمنية.", "Local practice badges, not security certification.")));
    }
    function renderRanking(panel) {
        panel.append(el("h2", "", text("Votre place dans le défi SAFETOK", "مكانك في تحدي سيفتوك", "SAFETOK cyber ranking")), el("p", "st-notice", text("Classement illustratif : les trois profils sont fictifs. Votre progression vient de vos quiz, sans réseau mondial ni suivi d’autres personnes.", "ترتيب توضيحي: الملفات الثلاثة افتراضية. تقدمك من اختباراتك دون شبكة عالمية أو تتبع لأشخاص آخرين.", "Illustrative ranking: the three profiles are fictional. Your progress comes from solved quizzes; there is no global network or tracking of other people.")));
        const rows = [["GhostProtocol", 100], ["CyberPhantom", 95], ["NeonSamurai", 90], [text("Vous · cet appareil", "أنت · هذا الجهاز", "You · this device"), Math.round(solved.size / questions().length * 100)]]; rows.sort((a,b) => b[1] - a[1]);
        const list = el("ol", "st-ranking");
        rows.forEach(([name, score], index) => { const item = el("li"), progress = el("progress", "ac-progress"); progress.max = 100; progress.value = score; progress.setAttribute("aria-label", name); item.append(el("span", "st-rank-number", String(index + 1).padStart(2, "0")), el("strong", "", name), progress, el("span", "", `${score}%`)); list.append(item); }); panel.append(list);
    }
    function exportProgress() {
        const value = { project: "WIQAYA / SAFETOK", scope: "Local practice only; no certification", quizzesSolved: [...solved], videosCompleted: [...watched], wiqayaStories: [...completed], points: solved.size * 100 + watched.size * 25 };
        const url = URL.createObjectURL(new Blob([JSON.stringify(value, null, 2)], {type: "application/json"})), link = el("a"); link.href = url; link.download = "wiqaya-safetok-progress.json"; link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
    }
})();
