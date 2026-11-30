const messageInput = document.getElementById("messageInput");
const analyzeBtn = document.getElementById("analyzeBtn");
const resultSection = document.getElementById("resultSection");
const riskBadge = document.getElementById("riskBadge");
const resultMessage = document.getElementById("resultMessage");
const indicators = document.getElementById("indicators");
const detectedUrls = document.getElementById("detectedUrls");
const urlWarnings = document.getElementById("urlWarnings");
const recommendationText = document.getElementById("recommendationText");
const voiceBtn = document.getElementById("voiceBtn");
const voiceStatus = document.getElementById("voiceStatus");
const speakResultBtn = document.getElementById("speakResultBtn");
const languageSelect = document.getElementById("languageSelect");
const autoAnalyzeToggle = document.getElementById("autoAnalyzeToggle");
let autoAnalyzeTimer;

messageInput.addEventListener("input", () => {
    if (!autoAnalyzeToggle || !autoAnalyzeToggle.checked) return;

    clearTimeout(autoAnalyzeTimer);
    autoAnalyzeTimer = setTimeout(() => {
        if (messageInput.value.trim() && !analyzeBtn.disabled) {
            analyzeBtn.click();
        }
    }, 1500);
});

analyzeBtn.addEventListener("click", async () => {
    const message = messageInput.value.trim();

    if (!message) {
        alert("Please enter a message first.");
        return;
    }

    analyzeBtn.disabled = true;
    analyzeBtn.textContent = "Analyzing...";

    try {
        const response = await fetch((window.location.port === "5500" ? "http://127.0.0.1:8000" : "") + "/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                message: message,
                language: languageSelect.value
            })
        });

        if (!response.ok) throw new Error("Backend error: " + response.status);

        const data = await response.json();

        riskBadge.textContent = data.risk_level;
        riskBadge.className = "risk-badge " + data.risk_level;
        resultMessage.textContent = data.message;
        recommendationText.textContent = data.recommendation;

        indicators.replaceChildren();

        if (data.matched_indicators.length === 0) {
            const item = document.createElement("span");
            item.className = "indicator";
            item.textContent = "No listed indicators found";
            indicators.appendChild(item);
        } else {
            data.matched_indicators.forEach(word => {
                const item = document.createElement("span");
                item.className = "indicator";
                item.textContent = word;
                indicators.appendChild(item);
            });
        }

        detectedUrls.replaceChildren();
        urlWarnings.textContent = "";

        if (data.detected_urls && data.detected_urls.length > 0) {
            data.detected_urls.forEach(url => {
                const item = document.createElement("p");
                item.textContent = url;
                detectedUrls.appendChild(item);
            });
        } else {
            detectedUrls.textContent = "No URLs detected.";
        }

        if (data.url_warnings && data.url_warnings.length > 0) {
            urlWarnings.textContent = "Warnings: " + data.url_warnings.join(" | ");
        } else if (data.detected_urls && data.detected_urls.length > 0) {
            urlWarnings.textContent = "No suspicious URL patterns detected. This does not guarantee safety.";
        }

        resultSection.hidden = false;
        resultSection.scrollIntoView({ behavior: "smooth" });

    } catch (error) {
        alert("Could not connect to CYBERBOB AI backend. Check the server.");
        console.error(error);
    } finally {
        analyzeBtn.disabled = false;
        analyzeBtn.textContent = "Analyze message";
    }
});

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

if (SpeechRecognition) {
    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    voiceBtn.addEventListener("click", () => {
        recognition.lang =
            languageSelect.value === "ta" ? "ta-IN" :
            languageSelect.value === "hi" ? "hi-IN" : "en-IN";

        try {
            recognition.start();
        } catch (error) {
            voiceStatus.textContent = "Microphone is busy. Try again.";
        }
    });

    recognition.onstart = () => {
        voiceBtn.disabled = true;
        voiceStatus.textContent = "Listening... Speak now.";
    };

    recognition.onresult = event => {
        messageInput.value = event.results[0][0].transcript;
        messageInput.dispatchEvent(new Event("input", { bubbles: true }));
        voiceStatus.textContent = "Voice captured. Click Analyze message.";
    };

    recognition.onerror = event => {
        voiceStatus.textContent = "Voice error: " + event.error;
    };

    recognition.onend = () => {
        voiceBtn.disabled = false;
    };
} else {
    voiceBtn.disabled = true;
    voiceStatus.textContent = "Voice input is not supported in this browser.";
}
speakResultBtn.addEventListener("click", () => {
    if (!("speechSynthesis" in window)) {
        alert("Speech output is not supported.");
        return;
    }

    const language = languageSelect.value;
    const text = [
        riskBadge.textContent,
        resultMessage.textContent,
        recommendationText.textContent
    ].join(". ");

    speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang =
        language === "ta" ? "ta-IN" :
        language === "hi" ? "hi-IN" : "en-IN";

    speechSynthesis.speak(utterance);
});




// Clear Message and Security Results
const clearBtn = document.getElementById("clearBtn");

clearBtn.addEventListener("click", () => {
    messageInput.value = "";
    resultSection.hidden = true;
    detectedUrls.replaceChildren();
    urlWarnings.textContent = "";
    indicators.replaceChildren();
    voiceStatus.textContent = "Voice input availability depends on your browser and language support.";
});





