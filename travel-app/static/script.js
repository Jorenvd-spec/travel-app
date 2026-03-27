let currentRate = null;
let currentCurrency = null;

// 🌍 Zoek land
async function searchCountry() {
    const country = document.getElementById("countryInput").value;
    const resultDiv = document.getElementById("result");

    resultDiv.innerHTML = "Loading...";

    const res = await fetch(`/travel?country=${country}`);
    const data = await res.json();

    if (data.error) {
        resultDiv.innerHTML = data.error;
        return;
    }

    currentRate = data.exchange_rate;
    currentCurrency = data.currency;

    resultDiv.innerHTML = `
        <h2>${data.country}</h2>
        <img src="https://flagcdn.com/w320/${data.country_code}.png">

        <p>🕒 Lokale tijd: <strong>${data.local_time}</strong></p>
        <p>🏙️ Hoofdstad: ${data.capital}</p>
        <p>👥 Bevolking: ${data.population.toLocaleString()}</p>
        <p>🗣️ Talen: ${data.languages.join(", ")}</p>

        <p>💱 Wisselkoers: 1 EUR = ${data.exchange_rate} ${data.currency}</p>

        <p>🌦️ Weer: ${data.weather} (${data.temperature}°C)</p>
        <p>💡 ${data.advice}</p>

        <hr>
        <p>${data.extra_tip}</p>

        <a target="_blank" href="https://www.google.com/maps/search/${data.capital}">
            📍 Bekijk op kaart
        </a>
    `;

    updateConversion();
}

// 💱 Converter
function syncInput(val) {
    document.getElementById("euroInput").value = val;
    updateConversion();
}

function syncSlider(val) {
    document.getElementById("euroSlider").value = val;
    updateConversion();
}

function updateConversion() {
    const euro = document.getElementById("euroInput").value;

    if (!currentRate) return;

    const result = euro * currentRate;

    document.getElementById("conversionResult").innerHTML =
        `${euro} EUR = ${result.toFixed(2)} ${currentCurrency}`;
}

// 🌙 Dark mode
function toggleDark() {
    document.body.classList.toggle("dark");
}

// 🤖 Autocomplete
fetch("https://restcountries.com/v3.1/all")
.then(res => res.json())
.then(data => {
    const list = document.getElementById("countries");
    data.forEach(c => {
        const option = document.createElement("option");
        option.value = c.name.common;
        list.appendChild(option);
    });
});