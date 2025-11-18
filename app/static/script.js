async function predict() {
    const temp = parseFloat(document.getElementById("temp").value);
    const vib = parseFloat(document.getElementById("vib").value);
    const load = parseFloat(document.getElementById("load").value);

    const response = await fetch("http://localhost:8000/predict", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ instance: [temp, vib, load] })
    });

    const data = await response.json();

    const resultBox = document.getElementById("result");

    if (data.is_anomaly === true) {
        resultBox.innerHTML = "🔥 ANOMALY DETECTED!";
        resultBox.style.color = "red";
    } else {
        resultBox.innerHTML = "✔ Normal";
        resultBox.style.color = "green";
    }
}
