const DAILY_LOG_API = "/api/daily-log";
const LOGS_API = "/api/logs";
const WEEKLY_REPORT_API = "/api/weekly-report";

function refreshIcons() {
    if (window.lucide) {
        window.lucide.createIcons();
    }
}

function getLocalISODate() {
    const now = new Date();
    const year = now.getFullYear();
    const month = String(now.getMonth() + 1).padStart(2, "0");
    const day = String(now.getDate()).padStart(2, "0");
    return `${year}-${month}-${day}`;
}

function formatDisplayName(name) {
    if (!name) return "";
    return name
        .trim()
        .split(/\s+/)
        .map(word => word.charAt(0).toLocaleUpperCase("tr-TR") + word.slice(1).toLocaleLowerCase("tr-TR"))
        .join(" ");
}

function escapeHtml(text) {
    return String(text)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
}

function formatMarkdownText(rawText) {
    if (!rawText) return "";
    return escapeHtml(rawText)
        .replace(/^### (.*$)/gim, "<h4>$1</h4>")
        .replace(/^## (.*$)/gim, "<h3>$1</h3>")
        .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
}

function renderStructuredDailyAdvice(rawText) {
    if (!rawText) return `<div class="ai-summary-card"><p>Değerlendirme oluşturuldu.</p></div>`;
    const headingOnlyRegex = /^(?:#{1,4}\s*|\*\*)?(genel değerlendirme|somut tavsiyeler|kişisel tavsiyeler|günlük tavsiyeler|tavsiyeler|öneriler|sistem çevrimdışı\s*\/\s*kural tabanlı tavsiye)(?:\*\*)?:?$/;
    const lines = rawText.split(/\r?\n/).map(l => l.trim()).filter(Boolean);
    const numberedItems = [];
    const summaryLines = [];

    lines.forEach(line => {
        const normalized = line.toLocaleLowerCase("tr-TR");
        if (headingOnlyRegex.test(normalized)) return;

        const match = line.match(/^(\d+)[\.\)]\s*(.+)$/);
        if (match) {
            numberedItems.push({ num: match[1], text: match[2] });
        } else if (numberedItems.length > 0) {
            numberedItems[numberedItems.length - 1].text += " " + line;
        } else {
            summaryLines.push(line);
        }
    });

    if (numberedItems.length === 0) {
        return `<div class="formatted-ai-text">${formatMarkdownText(rawText)}</div>`;
    }

    const cleanedSummary = summaryLines
        .join(" ")
        .replace(/^genel değerlendirme\s*:\s*/i, "")
        .trim();

    const summaryHtml = cleanedSummary
        ? `<div class="ai-summary-card"><h4>Genel değerlendirme</h4><p>${formatMarkdownText(cleanedSummary)}</p></div>`
        : "";

    const cardsHtml = numberedItems
        .map(item => `<div class="advice-card-item"><span class="advice-num">${item.num}</span><div>${formatMarkdownText(item.text)}</div></div>`)
        .join("");

    return `${summaryHtml}<div class="advice-cards">${cardsHtml}</div>`;
}

function renderStructuredWeeklyReport(rawText) {
    if (!rawText) return `<div class="formatted-ai-text">Rapor verisi bulunamadı.</div>`;
    const dayRegex = /^(?:\*\*|-|\*|\d+[\.\)])?\s*(Pazartesi|Salı|Çarşamba|Perşembe|Cuma|Cumartesi|Pazar)(?=\s*[:\-–—]|\s|$)[:\s\-–—*]*(.+)$/i;
    const rawLines = rawText.split(/\r?\n/);
    const planRows = [];
    const otherLines = [];

    rawLines.forEach(rawLine => {
        const trimmed = rawLine.trim();
        if (!trimmed) {
            otherLines.push("");
            return;
        }
        const m = trimmed.match(dayRegex);
        if (m) {
            planRows.push({ day: m[1], task: m[2].replace(/\*\*/g, "").trim() });
        } else {
            otherLines.push(trimmed);
        }
    });

    const cleanedText = otherLines.join("\n").replace(/\n{3,}/g, "\n\n").trim();
    const textHtml = cleanedText
        ? `<div class="formatted-ai-text">${formatMarkdownText(cleanedText)}</div>`
        : "";

    if (planRows.length === 0) {
        return textHtml;
    }

    const rowsHtml = planRows
        .map(row => `<tr><th>${escapeHtml(row.day)}</th><td>${escapeHtml(row.task)}</td></tr>`)
        .join("");

    const tableHtml = `<div class="plan-table-wrap"><table class="plan-table"><thead><tr><th>Gün</th><th>Önerilen hareket planı</th></tr></thead><tbody>${rowsHtml}</tbody></table></div>`;
    return `${textHtml}${tableHtml}`;
}

const todayISO = getLocalISODate();
document.getElementById("navDateText").textContent = todayISO;
document.getElementById("reportIssueDate").textContent = `Tarih: ${todayISO}`;
document.getElementById("reportGeneratedAt").textContent = `Oluşturulma: ${todayISO}`;

const entryDateInput = document.getElementById("entryDateInput");
flatpickr(entryDateInput, {
    locale: "tr",
    dateFormat: "Y-m-d",
    defaultDate: todayISO,
    maxDate: todayISO,
    disableMobile: true
});

function getChartThemeColors() {
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    return {
        text: isDark ? "#e2e8f0" : "#334155",
        grid: isDark ? "rgba(148, 163, 184, 0.16)" : "rgba(15, 23, 42, 0.08)"
    };
}

const themeToggle = document.getElementById("themeToggle");
themeToggle.addEventListener("click", () => {
    const htmlEl = document.documentElement;
    const isDark = htmlEl.getAttribute("data-theme") === "dark";
    htmlEl.setAttribute("data-theme", isDark ? "light" : "dark");
    themeToggle.innerHTML = `<i data-lucide="${isDark ? "moon" : "sun"}"></i>`;
    refreshIcons();
    applyChartTheme();
});

document.querySelectorAll(".nav-link").forEach(btn => {
    btn.addEventListener("click", () => {
        document.querySelectorAll(".nav-link").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".view-section").forEach(sec => sec.classList.remove("active"));
        btn.classList.add("active");
        const targetView = btn.getAttribute("data-view");
        document.getElementById(targetView).classList.add("active");
    });
});

document.getElementById("goToReportBtn").addEventListener("click", () => {
    document.querySelector('.nav-link[data-view="reportView"]').click();
});

document.getElementById("goToReportFromAnalyticsBtn").addEventListener("click", () => {
    document.querySelector('.nav-link[data-view="reportView"]').click();
});

const profileModal = document.getElementById("profileModal");
document.getElementById("openProfileModalBtn").addEventListener("click", () => {
    document.getElementById("modalNameInput").value = document.getElementById("username").value;
    document.getElementById("modalHeightInput").value = document.getElementById("userHeight").value;
    document.getElementById("modalWeightInput").value = document.getElementById("userWeight").value;
    profileModal.classList.add("open");
});
document.getElementById("closeProfileModal").addEventListener("click", () => profileModal.classList.remove("open"));

function calculateBMI(heightCm, weightKg) {
    if (!heightCm || !weightKg) return "Hesaplanmadı";
    const hMeter = heightCm / 100;
    const bmi = (weightKg / (hMeter * hMeter)).toFixed(1);
    let status = "Normal";
    if (bmi < 18.5) status = "Zayıf";
    else if (bmi >= 25 && bmi < 30) status = "Fazla kilolu";
    else if (bmi >= 30) status = "Obez";
    return `${bmi} (${status})`;
}

function updateBMIDisplay() {
    const h = Number(document.getElementById("userHeight").value);
    const w = Number(document.getElementById("userWeight").value);
    const res = calculateBMI(h, w);
    document.getElementById("bmiResultText").textContent = res;
    document.getElementById("repPatientBmi").textContent = res;
}

function syncProfileFields(name, height, weight) {
    const formattedName = formatDisplayName(name);
    if (formattedName) {
        document.getElementById("username").value = formattedName;
        document.getElementById("modalNameInput").value = formattedName;
        document.getElementById("navUserName").textContent = formattedName;
        document.getElementById("repPatientName").textContent = formattedName;
    }
    if (height !== undefined && height !== "") {
        document.getElementById("userHeight").value = height;
        document.getElementById("modalHeightInput").value = height;
    }
    if (weight !== undefined && weight !== "") {
        document.getElementById("userWeight").value = weight;
        document.getElementById("modalWeightInput").value = weight;
    }
    updateBMIDisplay();
}

function persistProfile(name, height, weight) {
    localStorage.setItem("vitalPulseProfile", JSON.stringify({
        name: formatDisplayName(name),
        height: height || "",
        weight: weight || ""
    }));
}

function loadSavedProfile() {
    const savedProfile = JSON.parse(localStorage.getItem("vitalPulseProfile") || "null");
    if (!savedProfile) return;
    syncProfileFields(savedProfile.name, savedProfile.height, savedProfile.weight);
}

loadSavedProfile();

document.getElementById("userHeight").addEventListener("input", () => {
    document.getElementById("modalHeightInput").value = document.getElementById("userHeight").value;
    updateBMIDisplay();
});
document.getElementById("userWeight").addEventListener("input", () => {
    document.getElementById("modalWeightInput").value = document.getElementById("userWeight").value;
    updateBMIDisplay();
});

document.getElementById("saveProfileBtn").addEventListener("click", () => {
    const name = document.getElementById("modalNameInput").value.trim();
    const h = document.getElementById("modalHeightInput").value;
    const w = document.getElementById("modalWeightInput").value;
    syncProfileFields(name, h, w);
    persistProfile(name, h, w);
    profileModal.classList.remove("open");
});

const step1 = document.getElementById("step1");
const step2 = document.getElementById("step2");
const progressFill = document.getElementById("formProgressFill");
const stepLine1 = document.getElementById("stepLine1");
const stepIndicators = document.querySelectorAll(".step");

document.getElementById("toStep2Btn").addEventListener("click", () => {
    const nameInput = document.getElementById("username");
    const calInput = document.getElementById("dailyCalory");
    const waterInputEl = document.getElementById("literOfWater");

    if (!nameInput.checkValidity()) { nameInput.reportValidity(); return; }
    if (!entryDateInput.value) { entryDateInput.focus(); return; }
    if (!calInput.checkValidity()) { calInput.reportValidity(); return; }
    if (!waterInputEl.checkValidity()) { waterInputEl.reportValidity(); return; }

    step1.classList.remove("active");
    step2.classList.add("active");
    progressFill.style.width = "100%";
    stepLine1.classList.add("completed");
    stepIndicators[1].classList.add("active");
});

document.getElementById("backToStep1Btn").addEventListener("click", () => {
    step2.classList.remove("active");
    step1.classList.add("active");
    progressFill.style.width = "50%";
    stepLine1.classList.remove("completed");
    stepIndicators[1].classList.remove("active");
});

document.querySelectorAll(".pill-btn").forEach(btn => {
    btn.addEventListener("click", () => {
        const inputEl = document.getElementById(btn.getAttribute("data-target"));
        inputEl.value = btn.getAttribute("data-val");
        inputEl.dispatchEvent(new Event("input"));
    });
});

const waterInput = document.getElementById("literOfWater");
const waterSlider = document.getElementById("waterSlider");
const waterLiveBadge = document.getElementById("waterLiveBadge");

waterSlider.addEventListener("input", () => {
    waterInput.value = waterSlider.value;
    waterLiveBadge.textContent = `${waterSlider.value} L = ${Math.round(waterSlider.value * 1000)} ml`;
});

waterInput.addEventListener("input", () => {
    const val = Number(waterInput.value) || 0;
    waterSlider.value = Math.min(val, 5);
    waterLiveBadge.textContent = `${val} L = ${Math.round(val * 1000)} ml`;
});

const sleepInput = document.getElementById("sleepingtime");
const sleepSlider = document.getElementById("sleepSlider");
const sleepLiveBadge = document.getElementById("sleepLiveBadge");

sleepSlider.addEventListener("input", () => {
    sleepInput.value = sleepSlider.value;
    sleepLiveBadge.textContent = `${sleepSlider.value} saat`;
});

sleepInput.addEventListener("input", () => {
    const val = Number(sleepInput.value) || 0;
    sleepSlider.value = Math.min(val, 14);
    sleepLiveBadge.textContent = `${val} saat`;
});

const activityCards = document.querySelectorAll(".activity-card");
const exerciseSelect = document.getElementById("exercisetype");
const exerciseTimeInput = document.getElementById("exercisetime");
const activityLabelsTR = {
    "walking": "Yürüyüş",
    "running": "Koşu",
    "fitness": "Fitness / Salon",
    "pilates": "Pilates / Yoga",
    "swimming": "Yüzme",
    "resting/nothing": "Dinlenme"
};

activityCards.forEach(card => {
    card.addEventListener("click", () => {
        activityCards.forEach(c => c.classList.remove("selected"));
        card.classList.add("selected");
        const val = card.getAttribute("data-value");
        exerciseSelect.value = val;
        if (val === "resting/nothing") {
            exerciseTimeInput.value = 0;
        }
    });
});

let savedLogs = [];

function updateSummaryCardsFromLogs() {
    if (!savedLogs.length) {
        document.getElementById("lastWaterText").textContent = "Kayıt yok";
        document.getElementById("lastSleepText").textContent = "Kayıt yok";
        document.getElementById("lastActiveText").textContent = "Kayıt yok";
        document.getElementById("repWeeklyStats").innerHTML = `<span>Henüz haftalık kayıt özeti bulunmuyor.</span>`;
        return;
    }
    const lastLog = savedLogs[savedLogs.length - 1];
    document.getElementById("lastWaterText").textContent = `${lastLog.water_ml} ml`;
    document.getElementById("lastSleepText").textContent = `${lastLog.sleep_hours} saat`;
    document.getElementById("lastActiveText").textContent = `${lastLog.exercise_minutes} dk`;

    const last7 = savedLogs.slice(-7);
    const avgWater = Math.round(last7.reduce((a, b) => a + Number(b.water_ml || 0), 0) / last7.length);
    const avgCal = Math.round(last7.reduce((a, b) => a + Number(b.calories || 0), 0) / last7.length);
    const avgSleep = (last7.reduce((a, b) => a + Number(b.sleep_hours || 0), 0) / last7.length).toFixed(1);
    const totalEx = last7.reduce((a, b) => a + Number(b.exercise_minutes || 0), 0);

    document.getElementById("repWeeklyStats").innerHTML = `
        <span>Kayıt sayısı: ${last7.length} gün</span>
        <span>Ort. su: ${avgWater} ml</span>
        <span>Ort. kalori: ${avgCal} kcal</span>
        <span>Ort. uyku: ${avgSleep} saat</span>
        <span>Toplam egzersiz: ${totalEx} dk</span>
    `;
}

function renderHistoryTable() {
    const tbody = document.getElementById("historyTableBody");
    tbody.innerHTML = "";
    if (!savedLogs.length) {
        tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--text-muted);">Henüz kayıt bulunmuyor.</td></tr>`;
        return;
    }
    savedLogs.slice(-7).reverse().forEach(item => {
        const actLabel = activityLabelsTR[item.exercise_type] || item.exercise_type || item.type || "Aktivite";
        tbody.innerHTML += `<tr>
            <td><strong>${item.entry_date}</strong></td>
            <td>${item.calories} kcal</td>
            <td>${item.water_ml} ml</td>
            <td>${item.sleep_hours} sa</td>
            <td>${item.exercise_minutes} dk (${actLabel})</td>
            <td><button type="button" class="btn-delete-row" onclick="deleteLog(${item.id})" aria-label="Kaydı sil">Sil</button></td>
        </tr>`;
    });
}

async function deleteLog(id) {
    if (!confirm("Bu kaydı silmek istediğinize emin misiniz?")) return;

    try {
        const res = await fetch(`${LOGS_API}/${id}`, {
            method: "DELETE"
        });

        if (!res.ok) {
            alert(`Kayıt silinemedi (Sunucu Hatası: ${res.status})`);
            return;
        }

        await fetchDatabaseLogs();
    } catch (err) {
        alert("Sunucuya bağlanılamadığı için kayıt silinemedi.");
    }
}
const ctx = document.getElementById("healthChart").getContext("2d");
let currentChartMode = "hydration";

const initialColors = getChartThemeColors();
const healthChart = new Chart(ctx, {
    type: "bar",
    data: {
        labels: [],
        datasets: [
            { label: "Su (ml)", data: [], backgroundColor: "rgba(2, 132, 199, 0.82)", borderRadius: 6, maxBarThickness: 44, yAxisID: "y" },
            { label: "Egzersiz (dk)", data: [], type: "line", borderColor: "#0d9488", backgroundColor: "#0d9488", borderWidth: 2.5, pointRadius: 4, tension: 0.3, yAxisID: "y1" }
        ]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: "index", intersect: false },
        plugins: {
            legend: { labels: { color: initialColors.text, font: { family: "Plus Jakarta Sans", weight: "600" } } }
        },
        scales: {
            x: { ticks: { color: initialColors.text }, grid: { color: initialColors.grid } },
            y: {
                type: "linear",
                position: "left",
                beginAtZero: true,
                title: { display: true, text: "Su (ml)", color: initialColors.text },
                ticks: { color: initialColors.text },
                grid: { color: initialColors.grid }
            },
            y1: {
                type: "linear",
                position: "right",
                beginAtZero: true,
                title: { display: true, text: "Egzersiz (dk)", color: initialColors.text },
                ticks: { color: initialColors.text },
                grid: { drawOnChartArea: false }
            }
        }
    }
});

function applyChartTheme() {
    const colors = getChartThemeColors();
    healthChart.options.plugins.legend.labels.color = colors.text;
    healthChart.options.scales.x.ticks.color = colors.text;
    healthChart.options.scales.x.grid.color = colors.grid;
    healthChart.options.scales.y.ticks.color = colors.text;
    healthChart.options.scales.y.grid.color = colors.grid;
    healthChart.options.scales.y.title.color = colors.text;
    healthChart.options.scales.y1.ticks.color = colors.text;
    healthChart.options.scales.y1.title.color = colors.text;
    healthChart.update();
}

function updateChart() {
    const last7 = savedLogs.slice(-7);
    healthChart.data.labels = last7.map(l => l.entry_date);
    if (currentChartMode === "hydration") {
        healthChart.data.datasets = [
            { label: "Su (ml)", data: last7.map(l => l.water_ml), backgroundColor: "rgba(2, 132, 199, 0.82)", borderRadius: 6, maxBarThickness: 44, yAxisID: "y" },
            { label: "Egzersiz (dk)", data: last7.map(l => l.exercise_minutes), type: "line", borderColor: "#0d9488", backgroundColor: "#0d9488", borderWidth: 2.5, pointRadius: 4, tension: 0.3, yAxisID: "y1" }
        ];
        healthChart.options.scales.y.title.text = "Su (ml)";
        healthChart.options.scales.y1.title.text = "Egzersiz (dk)";
    } else {
        healthChart.data.datasets = [
            { label: "Kalori (kcal)", data: last7.map(l => l.calories), backgroundColor: "rgba(139, 92, 246, 0.82)", borderRadius: 6, maxBarThickness: 44, yAxisID: "y" },
            { label: "Uyku (saat)", data: last7.map(l => l.sleep_hours), type: "line", borderColor: "#f59e0b", backgroundColor: "#f59e0b", borderWidth: 2.5, pointRadius: 4, tension: 0.3, yAxisID: "y1" }
        ];
        healthChart.options.scales.y.title.text = "Kalori (kcal)";
        healthChart.options.scales.y1.title.text = "Uyku (saat)";
    }
    applyChartTheme();
}

async function fetchDatabaseLogs() {
    try {
        const res = await fetch(LOGS_API);
        if (!res.ok) throw new Error(`Sunucu hatası: ${res.status}`);
        const data = await res.json();
        savedLogs = Array.isArray(data) ? data : (data.logs || []);
    } catch (err) {
        savedLogs = [];
    }
    renderHistoryTable();
    updateSummaryCardsFromLogs();
    updateChart();
}

fetchDatabaseLogs();

document.getElementById("clearHistoryBtn").addEventListener("click", async () => {
    if (!confirm("Tüm geçmiş kayıtları silmek istediğinize emin misiniz?")) return;
    try {
        const res = await fetch(LOGS_API, { method: "DELETE" });
        if (!res.ok) {
            alert(`Kayıtlar silinemedi (Sunucu Hatası: ${res.status})`);
            return;
        }
        savedLogs = [];
        renderHistoryTable();
        updateSummaryCardsFromLogs();
        updateChart();
    } catch (err) {
        alert("Sunucuya bağlanılamadığı için kayıtlar silinemedi.");
    }
});

document.querySelectorAll(".tab-btn[data-chart]").forEach(tab => {
    tab.addEventListener("click", () => {
        document.querySelectorAll(".tab-btn[data-chart]").forEach(t => t.classList.remove("active"));
        tab.classList.add("active");
        currentChartMode = tab.getAttribute("data-chart");
        updateChart();
    });
});

document.getElementById("generateWeeklyAiBtn").addEventListener("click", async () => {
    const weeklyBtn = document.getElementById("generateWeeklyAiBtn");
    const resultBox = document.getElementById("weeklyAiResultBox");

    weeklyBtn.disabled = true;
    weeklyBtn.innerHTML = `<i data-lucide="loader"></i><span>Rapor hazırlanıyor...</span>`;
    refreshIcons();
    resultBox.innerHTML = `<p class="muted-center">Son 7 günlük verileriniz analiz ediliyor, lütfen bekleyin...</p>`;

    try {
        const res = await fetch(WEEKLY_REPORT_API);
        if (!res.ok) {
            const errText = await res.text();
            throw new Error(`HTTP ${res.status}: ${errText || "Haftalık rapor alınamadı."}`);
        }
        const data = await res.json();
        const reportContent = data.report || data.advice || data.weekly_report || JSON.stringify(data);
        const formattedHtml = renderStructuredWeeklyReport(reportContent);
        resultBox.innerHTML = formattedHtml;
        document.getElementById("repWeeklyAiSummary").innerHTML = formattedHtml;
    } catch (err) {
        resultBox.innerHTML = `<div class="error-banner">Haftalık rapor alınamadı: ${err.message}</div>`;
    } finally {
        weeklyBtn.disabled = false;
        weeklyBtn.innerHTML = `<i data-lucide="sparkles"></i><span>Haftalık AI raporu oluştur</span>`;
        refreshIcons();
    }
});

document.getElementById("healthform").addEventListener("submit", async function(event) {
    event.preventDefault();

    const submitBtn = document.getElementById("submitDailyBtn");
    const rawName = document.getElementById("username").value.trim();
    const userName = formatDisplayName(rawName);
    const selectedDate = entryDateInput.value || getLocalISODate();
    const heightVal = document.getElementById("userHeight").value;
    const weightVal = document.getElementById("userWeight").value;
    const calories = Math.round(Number(document.getElementById("dailyCalory").value));
    const waterLiter = Number(document.getElementById("literOfWater").value);
    const sleepHours = Number(document.getElementById("sleepingtime").value);
    const exerciseMinutes = Math.round(Number(exerciseTimeInput.value));
    const exerciseRaw = exerciseSelect.value;
    const exerciseTR = activityLabelsTR[exerciseRaw] || exerciseRaw;

    const waterMl = Math.round(waterLiter * 1000);

    syncProfileFields(userName, heightVal, weightVal);
    persistProfile(userName, heightVal, weightVal);

    const dailydata = {
        entry_date: selectedDate,
        water_ml: waterMl,
        calories: calories,
        sleep_hours: sleepHours,
        exercise_minutes: exerciseMinutes,
        exercise_type: exerciseRaw
    };

    document.getElementById("repActivityType").textContent = exerciseTR;
    document.getElementById("repCalory").textContent = `${calories} kcal`;
    document.getElementById("repWater").textContent = `${waterMl} ml`;
    document.getElementById("repSleep").textContent = `${sleepHours} saat`;
    document.getElementById("repExercise").textContent = `${exerciseMinutes} dakika`;
    document.getElementById("reportSerialCode").textContent = `VP-${Math.floor(100000 + Math.random() * 900000)}`;
    document.getElementById("reportIssueDate").textContent = `Tarih: ${selectedDate}`;

    const aiBox = document.getElementById("aiResponseBox");
    const aiStatus = document.getElementById("aiStatus");

    submitBtn.disabled = true;
    submitBtn.innerHTML = `<i data-lucide="loader"></i><span>Kaydediliyor ve analiz ediliyor...</span>`;
    refreshIcons();
    aiStatus.classList.remove("error", "offline");
    aiStatus.textContent = "Analiz ediliyor";
    aiBox.innerHTML = `<div class="placeholder-box"><h3>Verileriniz işleniyor</h3><p>Günlük kaydınız oluşturuluyor ve kişisel önerileriniz hazırlanıyor...</p></div>`;

    try {
        const response = await fetch(DAILY_LOG_API, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(dailydata)
        });

        if (!response.ok) {
            let detail = `Sunucu Hatası (HTTP ${response.status})`;
            try {
                const errJson = await response.json();
                if (errJson.detail) detail += `: ${JSON.stringify(errJson.detail)}`;
            } catch (_) {}
            throw new Error(detail);
        }

        const result = await response.json();
        const adviceRaw = result.advice || result.ai_advice || result.message || "Kayıt başarıyla tamamlandı.";
        const structuredHtml = renderStructuredDailyAdvice(adviceRaw);

        const isFallback =
            /çevrimdışı|yedek|fallback/i.test(result.source || "") ||
            result.offline === true ||
            /çevrimdışı|kural tabanlı/i.test(adviceRaw);

        if (isFallback) {
            aiStatus.classList.add("offline");
            aiStatus.textContent = "Çevrimdışı özet";
        } else {
            aiStatus.textContent = "Kayıt tamamlandı";
        }

        aiBox.innerHTML = `<p style="margin-bottom:10px;"><strong>Merhaba ${userName}!</strong> (${selectedDate}) gününe ait özetiniz hazır:</p>${structuredHtml}`;
        document.getElementById("repAiSummary").innerHTML = structuredHtml;
        document.getElementById("aiActionButtons").style.display = "block";

        await fetchDatabaseLogs();
    } catch (err) {
        aiStatus.classList.add("error");
        aiStatus.textContent = "Bağlantı hatası";
        aiBox.innerHTML = `<div class="error-banner">Kayıt tamamlanamadı: ${err.message}</div>`;
    } finally {
        submitBtn.disabled = false;
        submitBtn.innerHTML = `<i data-lucide="sparkles"></i><span>Günü kaydet ve analiz et</span>`;
        refreshIcons();
    }
});

refreshIcons();