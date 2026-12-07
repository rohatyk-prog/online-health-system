document.getElementById("healthform").addEventListener("submit", function(event) {
    event.preventDefault();

    const calories = Number(document.getElementById("dailyCalory").value);
    const waterLiter = Number(document.getElementById("literOfWater").value);
    const sleepHours = Number(document.getElementById("sleepingtime").value);
    const exerciseMinutes = Number(document.getElementById("exercisetime").value);

    const waterMl = waterLiter * 1000;

    const today = new Date().toISOString().split('T')[0];

    const dailydata = {
        entry_date: today,
        water_ml: waterMl,
        calories: calories,
        sleep_hours: sleepHours,
        exercise_minutes: exerciseMinutes
    };

    console.log("Data to be recorded:", dailydata);

    alert("Your data has been successfully received and is ready to be recorded!");
});
