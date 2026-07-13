// Initialize Icons
lucide.createIcons();

let currentLang = 'en';

// 📖 The Translation Dictionary
const translations = {
    en: {
        tagline: "Your farm's digital helper",
        heroQuestion: "What does your farm need today?",
        scanTitle: "Scan Crop",
        scanDesc: "Photograph a leaf to check for disease",
        voiceTitle: "Voice Help",
        voiceDesc: "Ask your question out loud",
        marketTitle: "Market & Weather",
        marketDesc: "Check today's mandi price & forecast",
        scanUploadBtn: "📷 Take or choose a photo",
        lblCrop: "Crop",
        lblCondition: "Condition",
        lblConfidence: "Confidence",
        lblSymptoms: "Symptoms",
        lblRecommendation: "Recommendation"
    },
    mr: {
        tagline: "तुमच्या शेतीचा डिजिटल मित्र",
        heroQuestion: "आज तुमच्या शेतीसाठी काय हवे आहे?",
        scanTitle: "पीक स्कॅन करा",
        scanDesc: "रोगाची तपासणी करण्यासाठी पानाचा फोटो काढा",
        voiceTitle: "आवाजाद्वारे मदत",
        voiceDesc: "तुमचा प्रश्न मोठ्याने विचारा",
        marketTitle: "बाजार आणि हवामान",
        marketDesc: "आजचे बाजारभाव आणि हवामान तपासा",
        scanUploadBtn: "📷 फोटो काढा किंवा निवडा",
        lblCrop: "पीक",
        lblCondition: "स्थिती",
        lblConfidence: "खात्री",
        lblSymptoms: "लक्षणे",
        lblRecommendation: "सल्ला"
    }
};

function updateUI() {
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (translations[currentLang] && translations[currentLang][key]) {
            el.innerText = translations[currentLang][key];
        }
    });
}

// 🌐 Listen for language changes in the dropdown
document.getElementById('languageSelect').addEventListener('change', (e) => {
    currentLang = e.target.value;
    updateUI(); // Instantly change the text on the screen!
});

// ==========================================
// 1. UI NAVIGATION 
// ==========================================
document.getElementById('cardScan').addEventListener('click', () => {
    document.getElementById('panelScan').hidden = false;
});

document.getElementById('cardVoice').addEventListener('click', () => {
    document.getElementById('panelVoice').hidden = false;
});

document.getElementById('cardMarket').addEventListener('click', () => {
    document.getElementById('panelMarket').hidden = false;
    fetchWeatherData(); 
});

document.querySelectorAll('[data-close-panel]').forEach(btn => {
    btn.addEventListener('click', (e) => {
        e.target.closest('.km-panel').hidden = true;
    });
});

document.getElementById('cropUploadBtn').addEventListener('click', () => {
    document.getElementById('cropImageInput').click();
});

document.getElementById('cropImageInput').addEventListener('change', handleImageUpload);

// ==========================================
// 2. AI CROP SCAN
// ==========================================
async function handleImageUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    document.getElementById('cropPreviewWrap').hidden = false;
    document.getElementById('cropPreviewImg').src = URL.createObjectURL(file);
    document.getElementById('scanLoading').hidden = false;
    document.getElementById('scanResultSlip').hidden = true;

    const formData = new FormData();
    formData.append('image', file);
    formData.append('language', currentLang);

    try {
        const response = await fetch('/api/scan-crop', {
            method: 'POST',
            body: formData
        });
        const data = await response.json();

        document.getElementById('resCrop').innerText = data.crop;
        document.getElementById('resCondition').innerText = data.condition;
        document.getElementById('resConfidence').innerText = data.confidence;
        document.getElementById('resSymptoms').innerText = data.symptoms;
        document.getElementById('resRecommendation').innerText = data.recommendation;
        document.getElementById('scanHealthStamp').innerText = data.is_healthy ? "✅" : "⚠️";

    } catch (error) {
        console.error("Scan Error:", error);
        document.getElementById('resCondition').innerText = "Server Error";
    } finally {
        document.getElementById('scanLoading').hidden = true;
        document.getElementById('scanResultSlip').hidden = false;
    }
}

// ==========================================
// 3. REAL WEATHER & MARKET 
// ==========================================
async function fetchWeatherData() {
    const tempEl = document.getElementById('weatherTemp');
    const conditionEl = document.getElementById('weatherCondition');
    const placeEl = document.getElementById('weatherPlace');
    const feelsEl = document.getElementById('weatherFeels');
    const humidityEl = document.getElementById('weatherHumidity');
    const windEl = document.getElementById('weatherWind');
    
    document.getElementById('weatherLoading').hidden = false;
    document.getElementById('weatherSlip').hidden = true;

    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(async (position) => {
            const lat = position.coords.latitude;
            const lon = position.coords.longitude;
            
            try {
                const res = await fetch(`/api/weather?lat=${lat}&lon=${lon}&lang=${currentLang}`);
                const data = await res.json();
                
                tempEl.innerText = `${Math.round(data.temperature_c)}°C`;
                feelsEl.innerText = `${Math.round(data.feels_like_c)}°C`;
                humidityEl.innerText = `${data.humidity_pct}%`;
                windEl.innerText = `${data.wind_speed_ms}m/s`;
                conditionEl.innerText = data.condition;
                placeEl.innerText = data.location;
                
                document.getElementById('weatherLoading').hidden = true;
                document.getElementById('weatherSlip').hidden = false;
            } catch (err) {
                console.error(err);
            }
        });
    }

    const marketTableBody = document.getElementById('marketTableBody');
    marketTableBody.innerHTML = ''; 
    document.getElementById('marketLoading').hidden = false;
    document.getElementById('marketSlip').hidden = true;
    
    try {
        const onionRes = await fetch('/api/market-prices?commodity=Onion&state=Maharashtra');
        const onionData = await onionRes.json();
        
        if (onionData.records && onionData.records.length > 0) {
            const record = onionData.records[0];
            marketTableBody.innerHTML += `
              <tr>
                <td>${record.market} (Onion)</td>
                <td>₹${record.min_price}</td>
                <td>₹${record.max_price}</td>
                <td><strong style="color: green;">₹${record.modal_price}</strong></td>
                <td>${record.arrival_date}</td>
              </tr>
            `;
        }
        
        document.getElementById('marketLoading').hidden = true;
        document.getElementById('marketSlip').hidden = false;
    } catch (err) {
        console.error("Market Error:", err);
    }
}

// ==========================================
// 4. VOICE HELP 
// ==========================================
let isRecording = false;
let mediaRecorder;
let audioChunks = [];

document.getElementById('micBtn').addEventListener('click', toggleRecording);

async function toggleRecording() {
    const micBtn = document.getElementById('micBtn');
    const micHint = document.getElementById('micHint');
    const resultSlip = document.getElementById('voiceResultSlip');

    if (!isRecording) {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            mediaRecorder = new MediaRecorder(stream);
            
            mediaRecorder.ondataavailable = event => {
                audioChunks.push(event.data);
            };

            mediaRecorder.onstop = () => {
                const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
                audioChunks = [];
                processVoiceToBackend(audioBlob);
            };

            mediaRecorder.start();
            isRecording = true;
            micHint.innerText = currentLang === 'mr' ? "ऐकत आहे... थांबवण्यासाठी टॅप करा." : "Listening... Tap to stop.";
            resultSlip.hidden = true;
            micBtn.style.backgroundColor = "red"; 

        } catch (err) {
            alert("Microphone access is required.");
        }
    } else {
        mediaRecorder.stop();
        isRecording = false;
        mediaRecorder.stream.getTracks().forEach(track => track.stop());
        
        micBtn.style.backgroundColor = ""; 
        micHint.innerText = currentLang === 'mr' ? "प्रक्रिया करत आहे..." : "Processing audio...";
    }
}

async function processVoiceToBackend(blob) {
    const resultSlip = document.getElementById('voiceResultSlip');
    const answerText = document.getElementById('voiceAnswer');
    const transcriptText = document.getElementById('voiceTranscript');
    const micHint = document.getElementById('micHint');
    
    const formData = new FormData();
    formData.append('audio', blob, 'audio.webm'); 
    formData.append('language', currentLang); 

    try {
        const response = await fetch('/api/voice', {
            method: 'POST',
            body: formData
        });
        const data = await response.json();
        
        micHint.innerText = currentLang === 'mr' ? "पुन्हा बोलण्यासाठी टॅप करा" : "Tap to speak again";
        resultSlip.hidden = false;
        
        transcriptText.innerText = data.transcript; 
        answerText.innerText = data.answer;

   const replayBtn = document.getElementById('replayAudioBtn');
        let currentAudio = null;
        
        replayBtn.onclick = () => {
            // Stop old audio if it's playing
            if (currentAudio) {
                currentAudio.pause();
                currentAudio.currentTime = 0;
            }
            
            
            if (data.audio_base64) {
                currentAudio = new Audio("data:audio/mp3;base64," + data.audio_base64);
                currentAudio.play();
            }
        };
        
        replayBtn.click();
    } catch (error) {
        console.error("Voice Error:", error);
        micHint.innerText = currentLang === 'mr' ? "आवाजावर प्रक्रिया करताना त्रुटी आली." : "Error processing voice.";
    }
}