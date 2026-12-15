const API_URL = "http://127.0.0.1:8000/api/log";

const todayISO = new Date().toISOString().split('T')[0];
document.getElementById("currentDateBadge").textContent = `📅 ${todayISO}`;
document.getElementById("reportIssueDate").textContent = `Tarih: ${todayISO}`;

const themeToggle = document.getElementById("themeToggle");
themeToggle.addEventListener("click", () => {
    const htmlEl = document.documentElement;
    const isDark = htmlEl.getAttribute("data-theme") === "dark";
    htmlEl.setAttribute("data-theme", isDark ? "light" : "dark");
    themeToggle.textContent = isDark ? "🌙" : "☀️";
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

const profileModal = document.getElementById("profileModal");
document.getElementById("openProfileModalBtn").addEventListener("click", () => profileModal.classList.add("open"));
document.getElementById("closeProfileModal").addEventListener("click", () => profileModal.classList.remove("open"));

function calculateBMI(heightCm, weightKg) {
    if (!heightCm || !weightKg) return "Hesaplanmadı";
    const hMeter = heightCm / 100;
    const bmi = (weightKg / (hMeter * hMeter)).toFixed(1);
    let status = "Normal";
    if (bmi < 18.5) status = "Zayıf";
    else if (bmi >= 25 && bmi < 30) status = "Fazla Kilolu";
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

document.getElementById("userHeight").addEventListener("input", updateBMIDisplay);
document.getElementById("userWeight").addEventListener("input", updateBMIDisplay);

document.getElementById("saveProfileBtn").addEventListener("click", () => {
    const name = document.getElementById("modalNameInput").value.trim();
    const h = document.getElementById("modalHeightInput").value;
    const w = document.getElementById("modalWeightInput").value;

    if (name) {
        document.getElementById("username").value = name;
        document.getElementById("navUserName").textContent = name;
        document.getElementById("repPatientName").textContent = name;
    }
    if (h) document.getElementById("userHeight").value = h;
    if (w) document.getElementById("userWeight").value = w;
    updateBMIDisplay();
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
    const waterInput = document.getElementById("literOfWater");

    if (!nameInput.checkValidity()) { nameInput.reportValidity(); return; }
    if (!calInput.checkValidity()) { calInput.reportValidity(); return; }
    if (!waterInput.checkValidity()) { waterInput.reportValidity(); return; }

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
    updateRings();
});

waterInput.addEventListener("input", () => {
    const val = Number(waterInput.value) || 0;
    waterSlider.value = Math.min(val, 5);
    waterLiveBadge.textContent = `${val} L = ${Math.round(val * 1000)} ml`;
    updateRings();
});

const sleepInput = document.getElementById("sleepingtime");
const sleepSlider = document.getElementById("sleepSlider");
const sleepLiveBadge = document.getElementById("sleepLiveBadge");

sleepSlider.addEventListener("input", () => {
    sleepInput.value = sleepSlider.value;
    sleepLiveBadge.textContent = `${sleepSlider.value} saat`;
    updateRings();
});

sleepInput.addEventListener("input", () => {
    const val = Number(sleepInput.value) || 0;
    sleepSlider.value = Math.min(val, 14);
    sleepLiveBadge.textContent = `${val} saat`;
    updateRings();
});

document.getElementById("exercisetime").addEventListener("input", updateRings);

function setRingProgress(circleId, percent) {
    const circle = document.getElementById(circleId);
    const circumference = 138.2;
    const clamped = Math.min(Math.max(percent, 0), 100);
    circle.style.strokeDashoffset = circumference - (clamped / 100) * circumference;
}

function updateRings() {
    const waterMl = (Number(waterInput.value) || 0) * 1000;
    const sleepHrs = Number(sleepInput.value) || 0;
    const exMin = Number(document.getElementById("exercisetime").value) || 0;

    document.getElementById("waterGoalText").textContent = `${Math.round(waterMl)} / 2000 ml`;
    document.getElementById("sleepGoalText").textContent = `${sleepHrs} / 7.0 saat`;
    document.getElementById("activeGoalText").textContent = `${exMin} / 30 dk`;

    setRingProgress("waterRing", (waterMl / 2000) * 100);
    setRingProgress("sleepRing", (sleepHrs / 7.0) * 100);
    setRingProgress("activeRing", (exMin / 30) * 100);
}

const activityCards = document.querySelectorAll(".activity-card");
const exerciseSelect = document.getElementById("exercisetype");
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
        exerciseSelect.value = card.getAttribute("data-value");
    });
});

let savedLogs = JSON.parse(localStorage.getItem("vitalPulseLogs")) || [
    { entry_date: "2026-12-10", calories: 2100, water_ml: 2000, sleep_hours: 7.5, exercise_minutes: 30, type: "Yürüyüş" },
    { entry_date: "2026-12-11", calories: 1950, water_ml: 2200, sleep_hours: 8.0, exercise_minutes: 45, type: "Pilates" },
    { entry_date: "2026-12-12", calories: 2250, water_ml: 1800, sleep_hours: 6.5, exercise_minutes: 25, type: "Koşu" },
    { entry_date: "2026-12-13", calories: 2000, water_ml: 2400, sleep_hours: 7.5, exercise_minutes: 50, type: "Fitness" },
    { entry_date: "2026-12-14", calories: 1900, water_ml: 2100, sleep_hours: 7.0, exercise_minutes: 40, type: "Yürüyüş" }
];

function renderHistoryTable() {
    const tbody = document.getElementById("historyTableBody");
    tbody.innerHTML = "";
    savedLogs.slice(-6).reverse().forEach(item => {
        const row = `<tr>
            <td><strong>${item.entry_date}</strong></td>
            <td>${item.calories} kcal</td>
            <td>${item.water_ml} ml</td>
            <td>${item.sleep_hours} sa</td>
            <td>${item.exercise_minutes} dk (${item.type || "Aktivite"})</td>
        </tr>`;
        tbody.innerHTML += row;
    });
}
renderHistoryTable();

document.getElementById("clearHistoryBtn").addEventListener("click", () => {
    localStorage.removeItem("vitalPulseLogs");
    savedLogs = [];
    renderHistoryTable();
});

const ctx = document.getElementById("healthChart").getContext("2d");
let currentChartMode = "hydration";

const healthChart = new Chart(ctx, {
    type: "bar",
    data: {
        labels: savedLogs.map(l => l.entry_date),
        datasets: [
            { label: "Su Tüketimi (ml)", data: savedLogs.map(l => l.water_ml), backgroundColor: "rgba(2, 132, 199, 0.8)", borderRadius: 6 },
            { label: "Egzersiz (dk)", data: savedLogs.map(l => l.exercise_minutes), type: "line", borderColor: "#0d9488", backgroundColor: "#0d9488", tension: 0.35 }
        ]
    },
    options: { responsive: true, maintainAspectRatio: false }
});

function updateChart() {
    const last7 = savedLogs.slice(-7);
    healthChart.data.labels = last7.map(l => l.entry_date);
    if (currentChartMode === "hydration") {
        healthChart.data.datasets = [
            { label: "Su Tüketimi (ml)", data: last7.map(l => l.water_ml), backgroundColor: "rgba(2, 132, 199, 0.8)", borderRadius: 6 },
            { label: "Egzersiz (dk)", data: last7.map(l => l.exercise_minutes), type: "line", borderColor: "#0d9488", backgroundColor: "#0d9488", tension: 0.35 }
        ];
    } else {
        healthChart.data.datasets = [
            { label: "Kalori (kcal)", data: last7.map(l => l.calories), backgroundColor: "rgba(139, 92, 246, 0.8)", borderRadius: 6 },
            { label: "Uyku (saat)", data: last7.map(l => l.sleep_hours), type: "line", borderColor: "#f59e0b", backgroundColor: "#f59e0b", tension: 0.35 }
        ];
    }
    healthChart.update();
}

document.querySelectorAll(".tab-btn[data-chart]").forEach(tab => {
    tab.addEventListener("click", () => {
        document.querySelectorAll(".tab-btn[data-chart]").forEach(t => t.classList.remove("active"));
        tab.classList.add("active");
        currentChartMode = tab.getAttribute("data-chart");
        updateChart();
    });
});

document.getElementById("healthform").addEventListener("submit", async function(event) {
    event.preventDefault();

    const userName = document.getElementById("username").value;
    const calories = Number(document.getElementById("dailyCalory").value);
    const waterLiter = Number(document.getElementById("literOfWater").value);
    const sleepHours = Number(document.getElementById("sleepingtime").value);
    const exerciseMinutes = Number(document.getElementById("exercisetime").value);
    const exerciseRaw = exerciseSelect.value;
    const exerciseTR = activityLabelsTR[exerciseRaw] || exerciseRaw;

    const waterMl = Math.round(waterLiter * 1000);
    const today = new Date().toISOString().split('T')[0];

    const dailydata = {
        entry_date: today,
        water_ml: waterMl,
        calories: calories,
        sleep_hours: sleepHours,
        exercise_minutes: exerciseMinutes
    };

    savedLogs.push({ ...dailydata, type: exerciseTR });
    localStorage.setItem("vitalPulseLogs", JSON.stringify(savedLogs));
    renderHistoryTable();
    updateChart();
    updateRings();

    document.getElementById("navUserName").textContent = userName;
    document.getElementById("repPatientName").textContent = userName;
    document.getElementById("repActivityType").textContent = exerciseTR;
    document.getElementById("repCalory").textContent = `${calories} kcal`;
    document.getElementById("repWater").textContent = `${waterMl} ml`;
    document.getElementById("repSleep").textContent = `${sleepHours} Saat`;
    document.getElementById("repExercise").textContent = `${exerciseMinutes} Dakika`;
    document.getElementById("reportSerialCode").textContent = `VP-${Math.floor(100000 + Math.random() * 900000)}`;

    const aiBox = document.getElementById("aiResponseBox");
    const aiStatus = document.getElementById("aiStatus");
    aiStatus.textContent = "Analiz Ediliyor...";

    try {
        const response = await fetch(API_URL, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(dailydata)
        });

        if (response.ok) {
            const result = await response.json();
            aiStatus.textContent = "Veritabanı & Gemini Eşitlendi";
            aiBox.innerHTML = `<p><strong>Merhaba ${userName}!</strong> Verileriniz veritabanına kaydedildi.</p><div class="advice-cards"><div class="advice-item">${result.advice}</div></div>`;
            document.getElementById("repAiSummary").innerHTML = `<p>${result.advice}</p>`;
            document.getElementById("aiActionButtons").style.display = "block";
            return;
        }
    } catch (err) {
        console.log("Sunucu henüz aktif değil, yerel önizleme modu çalışıyor.");
    }

    aiStatus.textContent = "Analiz Tamamlandı";
    const tipWater = waterMl < 2000
        ? `💧 <strong>Su Tüketimi Uyarısı:</strong> Bugün ${waterMl} ml su tükettiniz. Metabolizma hızınızı korumak için yarın en az 2000 ml hedefine ulaşmaya çalışın.`
        : `💧 <strong>Mükemmel Hidrasyon:</strong> ${waterMl} ml su tüketimi ile günlük sıvı ihtiyacınızı başarıyla karşıladınız.`;

    const tipSleep = sleepHours < 7
        ? `😴 <strong>Uyku Düzeni:</strong> ${sleepHours} saat uyku ideal 7-9 saat aralığının biraz altında. Bu akşam 30 dakika daha erken dinlenmeye geçin.`
        : `😴 <strong>Kaliteli Dinlenme:</strong> ${sleepHours} saat uyku kas onarımı ve zihinsel odaklanma için ideal seviyede.`;

    const tipMove = exerciseMinutes < 30
        ? `🏃 <strong>Aktivite Önerisi (${exerciseTR}):</strong> Bugün ${exerciseMinutes} dk hareket ettiniz. Yarın en az 30 dakikalık tempolu bir seans planlayın.`
        : `🏃 <strong>Aktif Yaşam Başarısı (${exerciseTR}):</strong> ${exerciseMinutes} dakikalık egzersiz ile günlük aktivite hedefinizi aştınız!`;

    const adviceHTML = `
        <div class="advice-cards">
            <div class="advice-item">${tipWater}</div>
            <div class="advice-item">${tipSleep}</div>
            <div class="advice-item">${tipMove}</div>
        </div>
    `;

    aiBox.innerHTML = `<p><strong>Merhaba ${userName}!</strong> <strong>${today}</strong> tarihli kişisel sağlık özetiniz:</p>${adviceHTML}`;
    document.getElementById("repAiSummary").innerHTML = adviceHTML;
    document.getElementById("aiActionButtons").style.display = "block";
});
