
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
        "high": "\u0bae\u0bcb\u0b9a\u0b9f\u0bbf \u0b8e\u0b9a\u0bcd\u0b9a\u0bb0\u0bbf\u0b95\u0bcd\u0b95\u0bc8 \u0b85\u0bb1\u0bbf\u0b95\u0bc1\u0bb1\u0bbf\u0b95\u0bb3\u0bcd \u0ba4\u0bc6\u0ba9\u0bcd\u0baa\u0b9f\u0bc1\u0b95\u0bbf\u0ba9\u0bcd\u0bb1\u0ba9. \u0b95\u0bcb\u0bb0\u0baa\u0bcd\u0baa\u0b9f\u0bcd\u0b9f \u0b9a\u0bc6\u0baf\u0bb2\u0bc8\u0b9a\u0bcd \u0b9a\u0bc6\u0baf\u0bcd\u0baf \u0bb5\u0bc7\u0ba3\u0bcd\u0b9f\u0bbe\u0bae\u0bcd.",
        "medium": "\u0b9a\u0bbf\u0bb2 \u0b9a\u0ba8\u0bcd\u0ba4\u0bc7\u0b95\u0ba4\u0bcd\u0ba4\u0bbf\u0bb1\u0bcd\u0b95\u0bc1\u0bb0\u0bbf\u0baf \u0b85\u0bb1\u0bbf\u0b95\u0bc1\u0bb1\u0bbf\u0b95\u0bb3\u0bcd \u0b89\u0bb3\u0bcd\u0bb3\u0ba9. \u0b9a\u0bc6\u0baf\u0bb2\u0bcd\u0baa\u0b9f\u0bc1\u0bb5\u0ba4\u0bb1\u0bcd\u0b95\u0bc1 \u0bae\u0bc1\u0ba9\u0bcd \u0ba4\u0ba9\u0bbf\u0baf\u0bbe\u0b95\u0b9a\u0bcd \u0b9a\u0bb0\u0bbf\u0baa\u0bbe\u0bb0\u0bcd\u0b95\u0bcd\u0b95\u0bb5\u0bc1\u0bae\u0bcd.",
        "low": "\u0bb5\u0bb2\u0bc1\u0bb5\u0bbe\u0ba9 \u0bae\u0bcb\u0b9a\u0b9f\u0bbf \u0b85\u0bb1\u0bbf\u0b95\u0bc1\u0bb1\u0bbf\u0b95\u0bb3\u0bcd \u0b95\u0ba3\u0bcd\u0b9f\u0bb1\u0bbf\u0baf\u0baa\u0bcd\u0baa\u0b9f\u0bb5\u0bbf\u0bb2\u0bcd\u0bb2\u0bc8. \u0b85\u0ba9\u0bc1\u0baa\u0bcd\u0baa\u0bc1\u0ba8\u0bb0\u0bc1\u0bae\u0bcd \u0b87\u0ba3\u0bc8\u0baa\u0bcd\u0baa\u0bc1\u0bae\u0bcd \u0b89\u0bb1\u0bc1\u0ba4\u0bbf\u0baa\u0bcd\u0baa\u0b9f\u0bc1\u0ba4\u0bcd\u0ba4\u0baa\u0bcd\u0baa\u0b9f\u0bb5\u0bbf\u0bb2\u0bcd\u0bb2\u0bc8.",
        "unknown": "\u0b87\u0ba8\u0bcd\u0ba4\u0b9a\u0bcd \u0b9a\u0bc6\u0baf\u0bcd\u0ba4\u0bbf\u0baf\u0bc8 \u0bae\u0ba4\u0bbf\u0baa\u0bcd\u0baa\u0bbf\u0b9f \u0baa\u0bcb\u0ba4\u0bc1\u0bae\u0bbe\u0ba9 \u0ba4\u0b95\u0bb5\u0bb2\u0bcd \u0b87\u0bb2\u0bcd\u0bb2\u0bc8.",
        "advice": "OTP, PIN, CVV \u0b85\u0bb2\u0bcd\u0bb2\u0ba4\u0bc1 \u0b95\u0b9f\u0bb5\u0bc1\u0b9a\u0bcd\u0b9a\u0bca\u0bb1\u0bcd\u0b95\u0bb3\u0bc8 \u0b92\u0bb0\u0bc1\u0baa\u0bcb\u0ba4\u0bc1\u0bae\u0bcd \u0baa\u0b95\u0bbf\u0bb0 \u0bb5\u0bc7\u0ba3\u0bcd\u0b9f\u0bbe\u0bae\u0bcd. \u0b85\u0ba4\u0bbf\u0b95\u0bbe\u0bb0\u0baa\u0bcd\u0baa\u0bc2\u0bb0\u0bcd\u0bb5 \u0b9a\u0bc6\u0baf\u0bb2\u0bbf \u0b85\u0bb2\u0bcd\u0bb2\u0ba4\u0bc1 \u0b87\u0ba3\u0bc8\u0baf\u0ba4\u0bb3\u0bae\u0bcd \u0bae\u0bc2\u0bb2\u0bae\u0bcd \u0b9a\u0bb0\u0bbf\u0baa\u0bbe\u0bb0\u0bcd\u0b95\u0bcd\u0b95\u0bb5\u0bc1\u0bae\u0bcd."
    },
    "hi": {
        "high": "\u0927\u094b\u0916\u093e\u0927\u0921\u093c\u0940 \u0915\u0947 \u092e\u091c\u092c\u0942\u0924 \u0938\u0902\u0915\u0947\u0924 \u092e\u093f\u0932\u0947 \u0939\u0948\u0902\u0964 \u0905\u0928\u0941\u0930\u094b\u0927 \u0915\u0940 \u0917\u0908 \u0915\u093e\u0930\u094d\u0930\u0935\u093e\u0908 \u0928 \u0915\u0930\u0947\u0902\u0964",
        "medium": "\u0915\u0941\u091b \u0938\u0902\u0926\u093f\u0917\u094d\u0927 \u0938\u0902\u0915\u0947\u0924 \u092e\u093f\u0932\u0947 \u0939\u0948\u0902\u0964 \u0915\u094b\u0908 \u0915\u0926\u092e \u0909\u0920\u093e\u0928\u0947 \u0938\u0947 \u092a\u0939\u0932\u0947 \u0938\u094d\u0935\u0924\u0902\u0924\u094d\u0930 \u0930\u0942\u092a \u0938\u0947 \u091c\u093e\u0902\u091a \u0915\u0930\u0947\u0902\u0964",
        "low": "\u0927\u094b\u0916\u093e\u0927\u0921\u093c\u0940 \u0915\u0947 \u0915\u094b\u0908 \u092e\u091c\u092c\u0942\u0924 \u0938\u0902\u0915\u0947\u0924 \u0928\u0939\u0940\u0902 \u092e\u093f\u0932\u0947\u0964 \u092d\u0947\u091c\u0928\u0947 \u0935\u093e\u0932\u0947 \u0914\u0930 \u0932\u093f\u0902\u0915 \u0915\u0940 \u092a\u0941\u0937\u094d\u091f\u093f \u0928\u0939\u0940\u0902 \u0939\u0941\u0908 \u0939\u0948\u0964",
        "unknown": "\u0907\u0938 \u0938\u0902\u0926\u0947\u0936 \u0915\u093e \u0906\u0915\u0932\u0928 \u0915\u0930\u0928\u0947 \u0915\u0947 \u0932\u093f\u090f \u092a\u0930\u094d\u092f\u093e\u092a\u094d\u0924 \u091c\u093e\u0928\u0915\u093e\u0930\u0940 \u0928\u0939\u0940\u0902 \u0939\u0948\u0964",
        "advice": "OTP, PIN, CVV \u092f\u093e \u092a\u093e\u0938\u0935\u0930\u094d\u0921 \u0915\u092d\u0940 \u0938\u093e\u091d\u093e \u0928 \u0915\u0930\u0947\u0902\u0964 \u0906\u0927\u093f\u0915\u093e\u0930\u093f\u0915 \u0910\u092a \u092f\u093e \u0935\u0947\u092c\u0938\u093e\u0907\u091f \u0938\u0947 \u091c\u093e\u0902\u091a \u0915\u0930\u0947\u0902\u0964"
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
            "\u0b95\u0b9f\u0bb5\u0bc1\u0b9a\u0bcd\u0b9a\u0bca\u0bb2\u0bcd",
            "\u0b85\u0b9f\u0bc8\u0baf\u0bbe\u0bb3 \u0b8e\u0ba3\u0bcd"
        ]

        tamil_requests = [
            "\u0baa\u0b95\u0bbf\u0bb0\u0bb5\u0bc1\u0bae\u0bcd",
            "\u0b85\u0ba9\u0bc1\u0baa\u0bcd\u0baa\u0bb5\u0bc1\u0bae\u0bcd",
            "\u0b95\u0bc2\u0bb1\u0bb5\u0bc1\u0bae\u0bcd",
            "\u0b89\u0bb3\u0bcd\u0bb3\u0bbf\u0b9f\u0bb5\u0bc1\u0bae\u0bcd",
            "\u0ba4\u0bc6\u0bb0\u0bbf\u0bb5\u0bbf\u0b95\u0bcd\u0b95\u0bb5\u0bc1\u0bae\u0bcd",
            "\u0b95\u0bca\u0b9f\u0bc1\u0b95\u0bcd\u0b95\u0bb5\u0bc1\u0bae\u0bcd"
        ]

        tamil_threats = [
            '\u0bae\u0bbf\u0ba9\u0bcd\u0b9a\u0bbe\u0bb0 \u0b87\u0ba3\u0bc8\u0baa\u0bcd\u0baa\u0bc1 \u0b87\u0ba9\u0bcd\u0bb1\u0bc1 \u0ba4\u0bc1\u0ba3\u0bcd\u0b9f\u0bbf\u0b95\u0bcd\u0b95\u0baa\u0bcd\u0baa\u0b9f\u0bc1\u0bae\u0bcd',
            '\u0bae\u0bbf\u0ba9\u0bcd\u0b9a\u0bbe\u0bb0 \u0b87\u0ba3\u0bc8\u0baa\u0bcd\u0baa\u0bc1 \u0ba4\u0bc1\u0ba3\u0bcd\u0b9f\u0bbf\u0b95\u0bcd\u0b95\u0baa\u0bcd\u0baa\u0b9f\u0bc1\u0bae\u0bcd',
            '\u0bae\u0bbf\u0ba9\u0bcd \u0b87\u0ba3\u0bc8\u0baa\u0bcd\u0baa\u0bc1 \u0ba4\u0bc1\u0ba3\u0bcd\u0b9f\u0bbf\u0b95\u0bcd\u0b95\u0baa\u0bcd\u0baa\u0b9f\u0bc1\u0bae\u0bcd',
            '\u0b87\u0ba3\u0bc8\u0baa\u0bcd\u0baa\u0bc1 \u0b87\u0ba9\u0bcd\u0bb1\u0bc1 \u0ba4\u0bc1\u0ba3\u0bcd\u0b9f\u0bbf\u0b95\u0bcd\u0b95\u0baa\u0bcd\u0baa\u0b9f\u0bc1\u0bae\u0bcd',
        ]

        tamil_payment = [
            "\u0b89\u0b9f\u0ba9\u0bc7 \u0baa\u0ba3\u0bae\u0bcd \u0b9a\u0bc6\u0bb2\u0bc1\u0ba4\u0bcd\u0ba4\u0bb5\u0bc1\u0bae\u0bcd",
            "\u0baa\u0ba3\u0bae\u0bcd \u0b85\u0ba9\u0bc1\u0baa\u0bcd\u0baa\u0bb5\u0bc1\u0bae\u0bcd",
            "\u0baa\u0ba3\u0bae\u0bcd \u0b9a\u0bc6\u0bb2\u0bc1\u0ba4\u0bcd\u0ba4\u0bc1",
            "\u0b95\u0b9f\u0bcd\u0b9f\u0ba3\u0bae\u0bcd \u0b9a\u0bc6\u0bb2\u0bc1\u0ba4\u0bcd\u0ba4\u0bb5\u0bc1\u0bae\u0bcd",
            "\u0b85\u0baa\u0bb0\u0bbe\u0ba4\u0bae\u0bcd \u0b9a\u0bc6\u0bb2\u0bc1\u0ba4\u0bcd\u0ba4\u0bb5\u0bc1\u0bae\u0bcd"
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
            high_risk = True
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
            "\u0913\u091f\u0940\u092a\u0940",
            "\u092a\u093e\u0938\u0935\u0930\u094d\u0921",
            "\u0917\u0941\u092a\u094d\u0924 \u0915\u094b\u0921"
        ]

        hindi_requests = [
            "\u092d\u0947\u091c\u0947\u0902",
            "\u092c\u0924\u093e\u090f\u0902",
            "\u0938\u093e\u091d\u093e \u0915\u0930\u0947\u0902",
            "\u0926\u0930\u094d\u091c \u0915\u0930\u0947\u0902",
            "\u0926\u0947\u0902",
            "\u092c\u0924\u093e\u0907\u090f"
        ]

        hindi_threats = [
            '\u092c\u093f\u091c\u0932\u0940 \u0915\u0928\u0947\u0915\u094d\u0936\u0928 \u0906\u091c \u0915\u093e\u091f \u0926\u093f\u092f\u093e \u091c\u093e\u090f\u0917\u093e',
            '\u092c\u093f\u091c\u0932\u0940 \u0915\u0928\u0947\u0915\u094d\u0936\u0928 \u0915\u093e\u091f \u0926\u093f\u092f\u093e \u091c\u093e\u090f\u0917\u093e',
            '\u092c\u093f\u091c\u0932\u0940 \u0915\u093e\u091f \u0926\u0940 \u091c\u093e\u090f\u0917\u0940',
            '\u0915\u0928\u0947\u0915\u094d\u0936\u0928 \u0906\u091c \u0915\u093e\u091f \u0926\u093f\u092f\u093e \u091c\u093e\u090f\u0917\u093e',
        ]

        hindi_payment = [
            "\u092a\u0948\u0938\u0947 \u092d\u0947\u091c\u0947\u0902",
            "\u092d\u0941\u0917\u0924\u093e\u0928 \u0915\u0930\u0947\u0902",
            "\u0924\u0941\u0930\u0902\u0924 \u092d\u0941\u0917\u0924\u093e\u0928",
            "\u091c\u0941\u0930\u094d\u092e\u093e\u0928\u093e \u092d\u0930\u0947\u0902"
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
            high_risk = True
            indicators.append("Hindi account or service threat")

        if hindi_payment_found:
            indicators.append("Hindi payment demand")

        if hindi_threat_found and (
            hindi_payment_found or detected_urls
        ):
            high_risk = True


    # --------------------------------
    # MULTILINGUAL UPI AND PAYMENT SCAM DETECTION
    # --------------------------------

    upi_terms = [
        "upi", "google pay", "gpay", "phonepe", "paytm",
        "bhim", "upi payment", "upi pin",
        "?????", "?????? ??", "??????", "???????",
        "???? ???", "???? ??????",
        "??????", "???? ??", "?????", "??????",
        "?????? ???", "???? ?????", "???? ???????"
    ]

    credential_terms = [
        "otp", "one time password", "upi pin", "pin",
        "cvv", "password", "banking password",
        "?????", "????? ???", "???? ???",
        "??????????", "otp ?????",
        "?????", "????? ???", "??? ????", "???????"
    ]

    credential_actions = [
        "share", "send", "tell", "enter", "provide",
        "reveal", "submit", "confirm", "verify",
        "????", "??????", "??????", "?????",
        "???????", "?????????",
        "?????", "?????", "???? ????", "???? ????",
        "?????", "?????"
    ]

    collect_terms = [
        "collect request", "payment request",
        "approve request", "accept request",
        "approve payment", "accept payment",
        "request money", "receive money",
        "???? ?????? ????????", "???????? ????????",
        "?????? ??????", "???????? ??????",
        "???? ?? ??????", "?????? ?????????",
        "?????? ???????", "?????? ??????",
        "?????? ???", "??????? ????"
    ]

    qr_receive_terms = [
        "scan qr to receive", "scan qr code to receive",
        "scan this qr and receive", "receive money scan qr",
        "scan qr for refund", "scan qr to get refund",
        "???? ??? qr", "???? ?? qr",
        "???? ??? ???????", "???????? ??? qr",
        "???? ???? ?? ??? qr", "???? ??????? ???? ?? ??? qr",
        "????? ???? ?? ??? qr"
    ]

    urgency_terms = [
        "immediately", "urgent", "today", "now",
        "account blocked", "account suspended",
        "kyc expired", "kyc update", "kyc will expire",
        "will be blocked", "will be disconnected",
        "????", "?????", "??????",
        "?????? ??????", "?????? ?????????????",
        "???????", "?????????????",
        "?????", "?? ??", "???? ???", "???? ?????",
        "???????", "???????", "??? ?? ???? ?????"
    ]

    parcel_terms = [
        "parcel", "courier", "delivery", "customs",
        "package held", "parcel held", "delivery fee",
        "customs fee", "shipping fee",
        "???????", "???????", "???????",
        "??????? ???????", "??????? ???????",
        "??????", "??????", "???????",
        "???? ?????", "?????? ???"
    ]

    refund_terms = [
        "refund", "refund fee", "processing fee",
        "claim refund", "refund pending",
        "????????", "???? ???????", "????????? ???",
        "?????????? ???????",
        "?????", "???? ????", "????? ?????",
        "?????????? ???"
    ]

    payment_terms = [
        "pay", "payment", "transfer", "send money",
        "fee", "charge", "deposit",
        "???? ???????", "???????", "???? ??????",
        "???? ?????",
        "??????", "???? ???", "?????", "??? ????"
    ]

    has_credential = language == "en" and any(x in message for x in credential_terms)
    asks_credential = language == "en" and any(x in message for x in credential_actions)
    has_collect = language == "en" and any(x in message for x in collect_terms)
    has_qr_receive = language == "en" and (any(x in message for x in qr_receive_terms) or ("qr" in message and "scan" in message and ("receive" in message or "refund" in message)))
    has_urgency = language == "en" and any(x in message for x in urgency_terms)
    has_parcel = language == "en" and any(x in message for x in parcel_terms)
    has_refund = language == "en" and any(x in message for x in refund_terms)
    asks_payment = language == "en" and any(x in message for x in payment_terms)
    has_upi = language == "en" and any(x in message for x in upi_terms)

    if has_credential and asks_credential:
        high_risk = True
        indicators.append("Request to disclose payment or banking credentials")

    if has_collect and (has_upi or asks_payment or has_urgency):
        high_risk = True
        indicators.append("Suspicious payment collect or approval request")

    if has_qr_receive:
        high_risk = True
        indicators.append("Suspicious QR code instruction to receive money")

    if has_refund and has_credential:
        high_risk = True
        indicators.append("Refund message requesting sensitive credentials")

    if has_refund and asks_payment:
        medium_risk = True
        indicators.append("Suspicious refund or processing fee request")

    if has_parcel and asks_payment:
        medium_risk = True
        indicators.append("Parcel or delivery fee payment request")

    if has_upi and has_urgency and asks_payment:
        medium_risk = True
        indicators.append("Urgent UPI or payment instruction")

    bank_terms = [
        "bank", "bank account", "kyc",
        "?????", "??????? ??????", "???????",
        "????", "???? ????", "???????"
    ]

    if language == "en" and any(x in message for x in bank_terms) and has_urgency:
        medium_risk = True
        indicators.append("Urgent bank or KYC warning")

    if has_credential and asks_credential:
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
