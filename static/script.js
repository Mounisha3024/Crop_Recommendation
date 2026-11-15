
// ==========================================
// AGRISMART - CROP RECOMMENDATION FRONTEND
// ==========================================

const languageSelect = document.getElementById("languageSelect");
const cropForm = document.getElementById("cropForm");
const predictionText = document.getElementById("predictionText");
const predictionCards = document.getElementById("predictionCards");
const speakButton = document.getElementById("speakButton");

// Text displayed in each supported language
const translations = {
    en: {
        heading: "Find the Right Crop for Your Land",
        description: "Enter your soil nutrients and weather conditions to get recommendations.",
        predict: "🌾 Predict Suitable Crops",
        resultHeading: "Your Crop Recommendations",
        initial: "Your recommended crops will appear here.",
        speak: "🔊 Speak Result",
        confidence: "Prediction probability",
        warning: "⚠️ Warning: These input values appear unusual. Please verify your soil and weather details.",
        success: "Prediction completed successfully.",
        error: "Something went wrong. Please try again.",
        loading: "Analyzing your soil and weather details...",
        fields: [
            "Nitrogen (N)", "Phosphorus (P)", "Potassium (K)",
            "Temperature (°C)", "Humidity (%)", "Soil pH", "Rainfall (mm)"
        ]
    },

    te: {
        heading: "మీ భూమికి సరైన పంటను కనుగొనండి",
        description: "పంట సిఫార్సుల కోసం నేల పోషకాలు మరియు వాతావరణ వివరాలను నమోదు చేయండి.",
        predict: "🌾 సరైన పంటలను సూచించండి",
        resultHeading: "మీ పంట సిఫార్సులు",
        initial: "మీకు సిఫార్సు చేసిన పంటలు ఇక్కడ కనిపిస్తాయి.",
        speak: "🔊 ఫలితాన్ని వినండి",
        confidence: "అంచనా సంభావ్యత",
        warning: "⚠️ హెచ్చరిక: ఈ విలువలు అసాధారణంగా కనిపిస్తున్నాయి. దయచేసి వివరాలను తనిఖీ చేయండి.",
        success: "పంట అంచనా విజయవంతంగా పూర్తయింది.",
        error: "ఏదో సమస్య వచ్చింది. మళ్లీ ప్రయత్నించండి.",
        loading: "మీ నేల మరియు వాతావరణ వివరాలను విశ్లేషిస్తున్నాము...",
        fields: [
            "నత్రజని (N)", "భాస్వరం (P)", "పొటాషియం (K)",
            "ఉష్ణోగ్రత (°C)", "తేమ (%)", "నేల pH", "వర్షపాతం (mm)"
        ]
    },

    hi: {
        heading: "अपनी भूमि के लिए सही फसल चुनें",
        description: "फसल सुझाव पाने के लिए मिट्टी और मौसम की जानकारी दर्ज करें।",
        predict: "🌾 उपयुक्त फसल सुझाएं",
        resultHeading: "आपकी फसल की सिफारिशें",
        initial: "आपकी सुझाई गई फसलें यहां दिखाई देंगी।",
        speak: "🔊 परिणाम सुनें",
        confidence: "अनुमान की संभावना",
        warning: "⚠️ चेतावनी: ये मान असामान्य लगते हैं। कृपया विवरण जांचें।",
        success: "फसल का अनुमान सफलतापूर्वक पूरा हुआ।",
        error: "कुछ गलत हुआ। कृपया दोबारा प्रयास करें।",
        loading: "मिट्टी और मौसम की जानकारी का विश्लेषण हो रहा है...",
        fields: [
            "नाइट्रोजन (N)", "फास्फोरस (P)", "पोटैशियम (K)",
            "तापमान (°C)", "आर्द्रता (%)", "मिट्टी का pH", "वर्षा (mm)"
        ]
    }
};

// Translations for crop names
const cropTranslations = {
    rice: { te: "వరి", hi: "चावल" },
    maize: { te: "మొక్కజొన్న", hi: "मक्का" },
    chickpea: { te: "శనగలు", hi: "चना" },
    kidneybeans: { te: "రాజ్మా", hi: "राजमा" },
    pigeonpeas: { te: "కందులు", hi: "अरहर" },
    mothbeans: { te: "మోత్ బీన్స్", hi: "मोठ बीन्स" },
    mungbean: { te: "పెసలు", hi: "मूंग" },
    blackgram: { te: "మినుములు", hi: "उड़द" },
    lentil: { te: "మసూర్ పప్పు", hi: "मसूर" },
    pomegranate: { te: "దానిమ్మ", hi: "अनार" },
    banana: { te: "అరటి", hi: "केला" },
    mango: { te: "మామిడి", hi: "आम" },
    grapes: { te: "ద్రాక్ష", hi: "अंगूर" },
    watermelon: { te: "పుచ్చకాయ", hi: "तरबूज" },
    muskmelon: { te: "ఖర్బూజ", hi: "खरबूजा" },
    apple: { te: "ఆపిల్", hi: "सेब" },
    orange: { te: "నారింజ", hi: "संतरा" },
    papaya: { te: "బొప్పాయి", hi: "पपीता" },
    coconut: { te: "కొబ్బరి", hi: "नारियल" },
    cotton: { te: "పత్తి", hi: "कपास" },
    jute: { te: "జనపనార", hi: "जूट" },
    coffee: { te: "కాఫీ", hi: "कॉफी" }
};

// Crop images will be stored in static/images/crops/
const cropImages = {
    rice: "rice.jpg",
    maize: "maize.jpg",
    chickpea: "chickpea.jpg",
    kidneybeans: "kidneybeans.jpg",
    pigeonpeas: "pigeonpeas.jpg",
    mothbeans: "mothbeans.jpg",
    mungbean: "mungbean.jpg",
    blackgram: "blackgram.jpg",
    lentil: "lentil.jpg",
    pomegranate: "pomegranate.jpg",
    banana: "banana.jpg",
    mango: "mango.jpg",
    grapes: "grapes.jpg",
    watermelon: "watermelon.jpg",
    muskmelon: "muskmelon.jpg",
    apple: "apple.jpg",
    orange: "orange.jpg",
    papaya: "papaya.jpg",
    coconut: "coconut.jpg",
    cotton: "cotton.jpg",
    jute: "jute.jpg",
    coffee: "coffee.jpg"
};

const cropEmojis = {
    rice: "🌾",
    maize: "🌽",
    chickpea: "🫘",
    kidneybeans: "🫘",
    pigeonpeas: "🫘",
    mothbeans: "🫘",
    mungbean: "🫘",
    blackgram: "🫘",
    lentil: "🫘",
    pomegranate: "🍎",
    banana: "🍌",
    mango: "🥭",
    grapes: "🍇",
    watermelon: "🍉",
    muskmelon: "🍈",
    apple: "🍎",
    orange: "🍊",
    papaya: "🍈",
    coconut: "🥥",
    cotton: "🌱",
    jute: "🌿",
    coffee: "☕"
};

let currentLanguage = "en";
let lastSpokenResult = "";

// Change a crop name according to the selected language
function getCropName(crop) {
    const key = crop.toLowerCase();

    if (currentLanguage === "en") {
        return key.charAt(0).toUpperCase() + key.slice(1);
    }

    return cropTranslations[key]?.[currentLanguage] || key;
}

// Update the website language
function changeLanguage() {
    currentLanguage = languageSelect.value;

    const t = translations[currentLanguage];

    document.querySelector("#recommend .section-heading h2").textContent = t.heading;
    document.querySelector("#recommend .section-heading > p:last-child").textContent = t.description;
    document.querySelector("#result h2").textContent = t.resultHeading;

    document.querySelector(".predict-button").textContent = t.predict;
    speakButton.textContent = t.speak;

    const fieldIds = [
        "N", "P", "K", "temperature", "humidity", "ph", "rainfall"
    ];

    fieldIds.forEach((id, index) => {
        document.querySelector(`label[for="${id}"]`).textContent = t.fields[index];
    });

    if (!lastSpokenResult) {
        predictionText.textContent = t.initial;
    } else {
        displayPredictions(lastTopThree, lastAnomalyWarning);
    }
}

let lastTopThree = [];
let lastAnomalyWarning = false;

// Display prediction cards

// Display prediction cards
function displayPredictions(topThree, anomalyWarning = false) {
    const t = translations[currentLanguage];

    const marketButtonLabels = {
        en: "📊 View Market Analysis",
        te: "📊 మార్కెట్ విశ్లేషణ చూడండి",
        hi: "📊 बाजार विश्लेषण देखें"
    };

    predictionCards.innerHTML = "";

    topThree.forEach((item, index) => {
        const cropKey = item.crop.toLowerCase();

        const card = document.createElement("article");
        card.className = "crop-card";

        const image = document.createElement("img");
        image.src = `/static/images/crops/${cropImages[cropKey] || "default.jpg"}`;
        image.alt = `${getCropName(item.crop)} crop`;
        image.loading = "lazy";

        // Show an emoji if the crop image has not been added yet
        image.onerror = function () {
            const fallback = document.createElement("div");
            fallback.className = "crop-image-fallback";
            fallback.textContent = cropEmojis[cropKey] || "🌱";
            fallback.style.cssText =
                "height:180px;display:flex;align-items:center;justify-content:center;font-size:65px;background:#e8f2e2;";
            image.replaceWith(fallback);
        };

        const content = document.createElement("div");
        content.className = "crop-card-content";

        const title = document.createElement("h3");
        title.textContent = `${index + 1}. ${getCropName(item.crop)}`;

        const probability = document.createElement("p");
        probability.className = "confidence";
        probability.textContent = `${t.confidence}: ${item.probability}%`;

        // Create Market Analysis button
        const marketButton = document.createElement("button");
        marketButton.type = "button";
        marketButton.className = "market-button";
        marketButton.textContent = marketButtonLabels[currentLanguage];

        marketButton.addEventListener("click", function () {
            loadMarketAnalysis(cropKey);
        });

        content.append(title, probability, marketButton);
        card.append(image, content);
        predictionCards.appendChild(card);
    });

    predictionText.textContent = anomalyWarning
        ? t.warning
        : t.success;

    if (anomalyWarning) {
        predictionText.style.color = "#a15b16";
    } else {
        predictionText.style.color = "#536455";
    }

    lastSpokenResult = topThree.map((item, index) =>
        `${index + 1}. ${getCropName(item.crop)}: ${item.probability}%`
    ).join(". ");
}


// Submit the form and call FastAPI
cropForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const t = translations[currentLanguage];

    const inputIds = [
        "N", "P", "K", "temperature", "humidity", "ph", "rainfall"
    ];

    const inputData = {};

    for (const id of inputIds) {
        const value = document.getElementById(id).value.trim();

        if (value === "" || !Number.isFinite(Number(value))) {
            predictionText.textContent = t.error;
            return;
        }

        inputData[id] = Number(value);
    }

    predictionText.textContent = t.loading;
    predictionCards.innerHTML = "";

    try {
        const response = await fetch("/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(inputData)
        });

        const result = await response.json();

        if (!response.ok) {
            predictionText.textContent =
                result.detail || t.error;
            return;
        }

        lastTopThree = result.top_three || [];
        lastAnomalyWarning = result.anomaly_warning || false;

        displayPredictions(lastTopThree, lastAnomalyWarning);

    } catch (error) {
        console.error("Prediction error:", error);
        predictionText.textContent = t.error;
    }
});

// Voice output
speakButton.addEventListener("click", function () {
    if (!lastSpokenResult) {
        alert(translations[currentLanguage].initial);
        return;
    }

    if (!("speechSynthesis" in window)) {
        alert("Voice output is not supported by this browser.");
        return;
    }

    window.speechSynthesis.cancel();

    const speech = new SpeechSynthesisUtterance(lastSpokenResult);

    const voiceLanguages = {
        en: "en-IN",
        te: "te-IN",
        hi: "hi-IN"
    };

    speech.lang = voiceLanguages[currentLanguage];
    speech.rate = 0.9;

    window.speechSynthesis.speak(speech);
});


// ==========================================
// MARKET ANALYSIS
// ==========================================

async function loadMarketAnalysis(cropKey) {

    const marketData = document.getElementById("marketData");

    const messages = {
        en: {
            loading: "Loading historical market data...",
            unavailable: "Historical market data is currently available only for Maize, Cotton and Turmeric. Data for this crop is not available yet.",
            error: "Unable to load market information. Please try again.",
            title: "Historical Market Analysis",
            year: "Historical data for",
            price: "Monthly Wholesale Price",
            arrivals: "Monthly Market Arrivals",
            source: "Source: AGMARKNET",
            note: "Historical information only. These values do not guarantee future market prices.",
            months: ["January", "February", "March", "April", "May", "June",
                     "July", "August", "September", "October", "November", "December"]
        },
        te: {
            loading: "చారిత్రక మార్కెట్ డేటా లోడ్ అవుతోంది...",
            unavailable: "చారిత్రక మార్కెట్ సమాచారం ప్రస్తుతం మొక్కజొన్న, పత్తి మరియు పసుపు పంటలకు మాత్రమే అందుబాటులో ఉంది. ఈ పంటకు డేటా ఇంకా అందుబాటులో లేదు.",
            error: "మార్కెట్ సమాచారం లోడ్ కాలేదు. మళ్లీ ప్రయత్నించండి.",
            title: "చారిత్రక మార్కెట్ విశ్లేషణ",
            year: "చారిత్రక డేటా",
            price: "నెలవారీ టోకు ధర",
            arrivals: "నెలవారీ మార్కెట్ రాకపోకలు",
            source: "మూలం: AGMARKNET",
            note: "ఇది గత సమాచారం మాత్రమే. భవిష్యత్ మార్కెట్ ధరలకు హామీ కాదు.",
            months: ["జనవరి", "ఫిబ్రవరి", "మార్చి", "ఏప్రిల్", "మే", "జూన్",
                     "జూలై", "ఆగస్టు", "సెప్టెంబర్", "అక్టోబర్", "నవంబర్", "డిసెంబర్"]
        },
        hi: {
            loading: "ऐतिहासिक बाजार डेटा लोड हो रहा है...",
            unavailable: "ऐतिहासिक बाजार डेटा फिलहाल केवल मक्का, कपास और हल्दी के लिए उपलब्ध है। इस फसल का डेटा अभी उपलब्ध नहीं है।",
            error: "बाजार की जानकारी लोड नहीं हो सकी। पुनः प्रयास करें।",
            title: "ऐतिहासिक बाजार विश्लेषण",
            year: "ऐतिहासिक डेटा",
            price: "मासिक थोक मूल्य",
            arrivals: "मासिक बाजार आवक",
            source: "स्रोत: AGMARKNET",
            note: "यह केवल ऐतिहासिक जानकारी है। भविष्य की कीमतों की गारंटी नहीं है।",
            months: ["जनवरी", "फरवरी", "मार्च", "अप्रैल", "मई", "जून",
                     "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]
        }
    };

    const m = messages[currentLanguage];

    marketData.innerHTML = `<p>${m.loading}</p>`;

    try {
        const response = await fetch(
            `/market-analysis/${encodeURIComponent(cropKey)}`
        );

        if (!response.ok) {
            throw new Error("Market API request failed");
        }

        const result = await response.json();

        if (!result.available) {
            marketData.innerHTML = `<p>${m.unavailable}</p>`;
            return;
        }

        const createChart = (chartUrl, title, alt) => {
            const image = document.createElement("img");
            image.src = chartUrl;
            image.alt = alt;
            image.loading = "lazy";
            image.style.cssText = "width:100%;max-width:750px;border-radius:12px;margin:15px auto;display:block;";
            return image;
        };

        marketData.innerHTML = "";

        const heading = document.createElement("h3");
        heading.textContent = `${m.title} – ${result.crop}`;

        const year = document.createElement("p");
        year.textContent = `${m.year}: ${result.year}, Telangana`;

        const priceHeading = document.createElement("h4");
        priceHeading.textContent = m.price;

        const priceChart = createChart(
            result.charts.price,
            m.price,
            `${result.crop} wholesale prices in ${result.year}`
        );

        const arrivalsHeading = document.createElement("h4");
        arrivalsHeading.textContent = m.arrivals;

        const arrivalsChart = createChart(
            result.charts.arrivals,
            m.arrivals,
            `${result.crop} market arrivals in ${result.year}`
        );

        const source = document.createElement("p");
        source.textContent = m.source;

        const note = document.createElement("p");
        note.textContent = m.note;

        marketData.append(
            heading,
            year,
            priceHeading,
            priceChart,
            arrivalsHeading,
            arrivalsChart,
            source,
            note
        );

        document.getElementById("market").scrollIntoView({
            behavior: "smooth"
        });

    } catch (error) {
        console.error("Market analysis error:", error);
        marketData.innerHTML = `<p>${m.error}</p>`;
    }
}


// Listen for language changes
languageSelect.addEventListener("change", changeLanguage);
