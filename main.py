
import re
import ipaddress
from urllib.parse import urlparse

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(
    title="CYBERBOB AI",
    description="Multilingual Cybersecurity Assistant",
    version="2.2.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class MessageRequest(BaseModel):
    message: str
    language: str = "en"

translations = {
    "en": {
        "high": "Strong scam warning signs detected. Do not follow the requested action.",
        "medium": "Some suspicious signs were found. Verify independently before acting.",
        "low": "No strong scam indicators were detected. The sender and link are not verified.",
        "unknown": "Not enough information to assess this message.",
        "advice": "Never share OTP, PIN, CVV or passwords. Verify through the official app or website."
    },
    "ta": {
        "high": "மோசடிக்கான வலுவான அறிகுறிகள் உள்ளன. கூறப்பட்ட செயல்களைச் செய்ய வேண்டாம்.",
        "medium": "சில சந்தேகத்திற்குரிய அறிகுறிகள் உள்ளன. செயல்படுவதற்கு முன் தனியாக சரிபார்க்கவும்.",
        "low": "வலுவான மோசடி அறிகுறிகள் கண்டறியப்படவில்லை. அனுப்புநர் அல்லது இணைப்பு உறுதிப்படுத்தப்படவில்லை.",
        "unknown": "இந்த செய்தியை மதிப்பிட போதுமான தகவல் இல்லை.",
        "advice": "OTP, PIN, CVV அல்லது கடவுச்சொல்லை பகிர வேண்டாம். அதிகாரப்பூர்வ செயலி அல்லது இணையதளத்தில் சரிபார்க்கவும்."
    },
    "hi": {
        "high": "धोखाधड़ी के मजबूत संकेत मिले हैं। बताए गए काम न करें।",
        "medium": "कुछ संदिग्ध संकेत मिले हैं। कार्रवाई से पहले स्वतंत्र रूप से पुष्टि करें।",
        "low": "धोखाधड़ी के मजबूत संकेत नहीं मिले। भेजने वाले या लिंक की पुष्टि नहीं हुई है।",
        "unknown": "इस संदेश का आकलन करने के लिए पर्याप्त जानकारी नहीं है।",
        "advice": "OTP, PIN, CVV या पासवर्ड साझा न करें। आधिकारिक ऐप या वेबसाइट से पुष्टि करें।"
    }
}

def scan_urls(message):
    pattern = (
        r'https?://[^\s<>"\']+'
        r'|www\.[^\s<>"\']+'
        r'|(?<![@\w])(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(?:/[^\s<>"\']*)?'
    )

    found_urls = re.findall(pattern, message, re.IGNORECASE)

    detected_urls = []
    warnings = []

    shorteners = [
        "bit.ly", "tinyurl.com", "t.co",
        "is.gd", "cutt.ly"
    ]

    for url in found_urls:
        url = url.rstrip(".,!?;:)")

        if url not in detected_urls:
            detected_urls.append(url)

        explicit_http = url.lower().startswith("http://")

        normalized = (
            url if url.startswith(("http://", "https://"))
            else "https://" + url
        )

        parsed = urlparse(normalized)
        hostname = (parsed.hostname or "").lower()

        if explicit_http:
            warnings.append("URL uses unencrypted HTTP")

        if "@" in parsed.netloc:
            warnings.append("URL contains an unusual @ symbol")

        if hostname.startswith("xn--") or ".xn--" in hostname:
            warnings.append("URL contains an internationalized domain")

        try:
            ipaddress.ip_address(hostname)
            warnings.append("URL uses an IP address instead of a domain")
        except ValueError:
            pass

        if hostname in shorteners:
            warnings.append("URL uses a shortened link")

    return detected_urls, list(dict.fromkeys(warnings))

@app.get("/")
def home():
    return {
        "project": "CYBERBOB AI",
        "status": "running",
        "version": "2.2.0"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/analyze")
def analyze_message(request: MessageRequest):

    language = (
        request.language
        if request.language in translations
        else "en"
    )

    message = request.message.lower()

    detected_urls, url_warnings = scan_urls(request.message)

    indicators = []

    high_risk = False
    medium_risk = False

    # --------------------------------
    # ENGLISH DETECTION
    # --------------------------------

    if language == "en":

        credential_words = [
            "otp", "one-time password",
            "pin", "cvv", "password", "passcode"
        ]

        credential_requests = [
            "share", "send", "provide",
            "tell", "reveal", "enter",
            "submit", "give"
        ]

        if (
            any(word in message for word in credential_words)
            and any(word in message for word in credential_requests)
        ):
            high_risk = True
            indicators.append("Request to share sensitive credentials")

        suspicious_payments = [
            "personal account", "unknown account",
            "collect money", "refund fee", "processing fee"
        ]

        payment_actions = ["send", "transfer", "pay"]

        if (
            any(word in message for word in payment_actions)
            and any(word in message for word in suspicious_payments)
        ):
            high_risk = True
            indicators.append("Suspicious payment instruction")

        threats = [
            "account will be blocked",
            "account will be suspended",
            "account is suspended",
            "account has been suspended",
            "account is blocked",
            "account has been blocked",
            "account will be closed",
            "bank account suspended",
            "bank account blocked",
            "sim will be blocked",
            "sim card blocked",
            "electricity will be disconnected",
            "connection will be disconnected",
            "legal action",
            "police will arrest",
            "warrant issued",
            "kyc will expire",
            "kyc suspended",
            "kyc is suspended"
        ]

        payment_words = [
            "pay now", "make payment",
            "send money", "transfer money",
            "pay immediately"
        ]

        threat_found = any(word in message for word in threats)
        payment_found = any(word in message for word in payment_words)

        if threat_found:
            indicators.append("Threat or service-disconnection pressure")

        if payment_found:
            indicators.append("Urgent payment demand")

        if threat_found and (payment_found or detected_urls):
            high_risk = True

        reward_words = [
            "won a prize", "you have won",
            "lottery winner", "claim your prize"
        ]

        if any(word in message for word in reward_words):
            medium_risk = True
            indicators.append("Unexpected prize or reward claim")

    # --------------------------------
    # TAMIL DETECTION
    # --------------------------------

    elif language == "ta":

        tamil_credentials = [
            "otp", "pin", "cvv",
            "கடவுச்சொல்", "ரகசிய எண்", "ஓடிபி"
        ]

        tamil_requests = [
            "பகிரவும்", "பகிருங்கள்",
            "அனுப்பவும்", "அனுப்புங்கள்",
            "கொடுக்கவும்", "கொடுங்கள்",
            "உள்ளிடவும்", "தெரிவிக்கவும்"
        ]

        tamil_threats = [
            "முடக்கப்படும்",
            "முடக்கப்பட்டுள்ளது",
            "நிறுத்தப்படும்",
            "துண்டிக்கப்படும்",
            "தடை செய்யப்படும்",
            "சஸ்பெண்ட் செய்யப்படும்"
        ]

        tamil_payment = [
            "பணம் செலுத்தவும்",
            "பணம் அனுப்பவும்",
            "உடனே செலுத்தவும்",
            "பணம் கட்டவும்",
            "உடனடியாக பணம் செலுத்தவும்"
        ]

        tamil_credential_found = any(
            word in message for word in tamil_credentials
        )

        tamil_request_found = any(
            word in message for word in tamil_requests
        )

        tamil_threat_found = any(
            word in message for word in tamil_threats
        )

        tamil_payment_found = any(
            word in message for word in tamil_payment
        )

        if tamil_credential_found and tamil_request_found:
            high_risk = True
            indicators.append("Tamil request to share sensitive credentials")

        if tamil_threat_found:
            indicators.append("Tamil account or service threat")

        if tamil_payment_found:
            indicators.append("Tamil payment demand")

        if tamil_threat_found and (
            tamil_payment_found or detected_urls
        ):
            high_risk = True

    # --------------------------------
    # HINDI DETECTION
    # --------------------------------

    elif language == "hi":

        hindi_credentials = [
            "otp", "pin", "cvv",
            "पासवर्ड", "ओटीपी", "पिन"
        ]

        hindi_requests = [
            "भेजें", "बताएं",
            "साझा करें", "दर्ज करें",
            "दे दें", "बताइए"
        ]

        hindi_threats = [
            "खाता बंद", "खाता ब्लॉक",
            "सिम बंद", "बिजली काट",
            "कनेक्शन काट", "निलंबित"
        ]

        hindi_payment = [
            "पैसे भेजें", "भुगतान करें",
            "तुरंत भुगतान", "अभी पैसे"
        ]

        hindi_credential_found = any(
            word in message for word in hindi_credentials
        )

        hindi_request_found = any(
            word in message for word in hindi_requests
        )

        hindi_threat_found = any(
            word in message for word in hindi_threats
        )

        hindi_payment_found = any(
            word in message for word in hindi_payment
        )

        if hindi_credential_found and hindi_request_found:
            high_risk = True
            indicators.append("Hindi request to share sensitive credentials")

        if hindi_threat_found:
            indicators.append("Hindi account or service threat")

        if hindi_payment_found:
            indicators.append("Hindi payment demand")

        if hindi_threat_found and (
            hindi_payment_found or detected_urls
        ):
            high_risk = True

    # --------------------------------
    # COMMON URL ANALYSIS
    # --------------------------------

    if detected_urls:
        medium_risk = True
        indicators.append("Message contains an unverified link")

    if url_warnings:
        medium_risk = True
        indicators.extend(url_warnings)

    # --------------------------------
    # ROUTINE RECHARGE REMINDER
    # --------------------------------

    recharge_reminder = (
        language == "en"
        and any(word in message for word in [
            "recharge", "airtel pack", "mobile pack"
        ])
        and any(word in message for word in [
            "ending in", "expires in",
            "validity ends", "pack is ending"
        ])
        and "ignore if already done" in message
    )

    # --------------------------------
    # FINAL RISK CLASSIFICATION
    # --------------------------------

    if high_risk:
        risk = "HIGH"

    elif recharge_reminder:
        risk = "LOW"
        indicators = [
            "Routine-looking recharge reminder",
            "Sender and link still need independent verification"
        ]

    elif medium_risk:
        risk = "MEDIUM"

    elif indicators:
        risk = "LOW"

    else:
        risk = "UNKNOWN"

    result = {
        "risk_level": risk,
        "language": language,
        "matched_indicators": indicators,
        "detected_urls": detected_urls,
        "url_warnings": url_warnings,
        "message": translations[language][risk.lower()],
        "recommendation": translations[language]["advice"]
    }

    return JSONResponse(content=result)


app.mount('/', StaticFiles(directory='frontend', html=True), name='frontend')
