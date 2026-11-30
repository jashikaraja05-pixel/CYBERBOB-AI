
import re
import ipaddress
from urllib.parse import urlparse

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.responses import JSONResponse, FileResponse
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
        "high": "?????????? ?????? ?????????? ?????. ????????? ?????????? ????? ????????.",
        "medium": "??? ????????????????? ?????????? ?????. ?????????????? ???? ?????? ??????????????.",
        "low": "?????? ????? ?????????? ?????????????????. ?????????? ?????? ??????? ???????????????????????.",
        "unknown": "???? ???????? ???????? ??????? ????? ?????.",
        "advice": "OTP, PIN, CVV ?????? ???????????? ???? ????????. ????????????? ????? ?????? ???????????? ??????????????."
    },
    "hi": {
        "high": "???????? ?? ????? ????? ???? ???? ???? ?? ??? ? ?????",
        "medium": "??? ??????? ????? ???? ???? ???????? ?? ???? ???????? ??? ?? ?????? ?????",
        "low": "???????? ?? ????? ????? ???? ????? ????? ???? ?? ???? ?? ?????? ???? ??? ???",
        "unknown": "?? ????? ?? ???? ???? ?? ??? ???????? ??????? ???? ???",
        "advice": "OTP, PIN, CVV ?? ??????? ???? ? ????? ???????? ?? ?? ??????? ?? ?????? ?????"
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
    return FileResponse("frontend/index.html")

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
            "??????????", "????? ???", "?????"
        ]

        tamil_requests = [
            "????????", "??????????",
            "??????????", "????????????",
            "???????????", "?????????",
            "??????????", "?????????????"
        ]

        tamil_threats = [
            "?????????????",
            "??????????????????",
            "??????????????",
            "????????????????",
            "??? ????????????",
            "????????? ????????????"
        ]

        tamil_payment = [
            "???? ???????????",
            "???? ??????????",
            "???? ???????????",
            "???? ????????",
            "???????? ???? ???????????"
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
            "???????", "?????", "???"
        ]

        hindi_requests = [
            "?????", "?????",
            "???? ????", "???? ????",
            "?? ???", "?????"
        ]

        hindi_threats = [
            "???? ???", "???? ?????",
            "??? ???", "????? ???",
            "??????? ???", "???????"
        ]

        hindi_payment = [
            "???? ?????", "?????? ????",
            "????? ??????", "??? ????"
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
