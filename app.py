
import os
import json
import html
import hashlib
import tempfile
from pathlib import Path

import requests
import streamlit as st
import ollama

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

try:
    from faster_whisper import WhisperModel
except ImportError:
    WhisperModel = None


# ============================================================
# 1. CONFIGURATION
# ============================================================

APP_NAME = "RYTHU MITHRA"
APP_NAME_TE = "రైతు మిత్ర"
TAGLINE = "Your Smart Farming Companion"

MODEL = "qwen2.5:3b"
VISION_MODEL = "qwen2.5vl:3b"

WORKSPACE = Path.home() / "RythuMithra_Workspace"
WORKSPACE.mkdir(parents=True, exist_ok=True)

PROFILE_FILE = WORKSPACE / "farmer_profile.json"

st.set_page_config(
    page_title="RYTHU MITHRA | రైతు మిత్ర",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. TRANSLATIONS
# ============================================================

LANGUAGES = {
    "English": {
        "tagline": "Your Smart Farming Companion",
        "language": "Language",
        "home": "Home",
        "profile": "Farmer Profile",
        "assistant": "AI Farming Assistant",
        "crop": "Crop Disease Detection",
        "weather": "Weather Updates",
        "market": "Market Prices",
        "schemes": "Government Schemes",
        "fertilizer": "Fertilizer Guidance",
        "cooperative": "Cooperative Assistance",
        "welcome": "Welcome to RYTHU MITHRA!",
        "welcome_text": "Your intelligent farming companion. Ask questions, identify crop problems and get farming guidance.",
        "ask": "Ask RYTHU MITHRA...",
        "location": "Enter your village or city",
        "get_weather": "Get Weather",
        "weather_title": "Local Weather",
        "temperature": "Temperature",
        "humidity": "Humidity",
        "wind": "Wind Speed",
        "forecast": "3-Day Forecast",
        "upload": "Upload a crop photo",
        "camera": "Take a crop photo",
        "analyze": "Analyze Crop",
        "crop_title": "Crop Health Analysis",
        "crop_help": "Upload or capture a clear photograph of the affected plant.",
        "market_info": "View reported mandi prices for crops in Andhra Pradesh.",
        "market_help": "Check reported wholesale prices by crop and district.",
        "scheme_info": "Government scheme details should be verified on official portals.",
        "scheme_help": "Verify eligibility and application details on official government websites.",
        "fertilizer_prompt": "Ask about fertilizer, soil nutrients, dosage or application timing.",
        "cooperative_prompt": "Ask about cooperative societies, loans, storage, procurement or farmer groups.",
        "thinking": "RYTHU MITHRA is thinking...",
        "analyzing": "Examining your crop photograph...",
        "weather_error": "Unable to retrieve weather information. Check the location and internet connection.",
        "ai_error": "The local AI could not respond. Make sure Ollama is running and the model is installed.",
        "vision_error": "Crop image analysis failed. Check that the vision model is installed.",
        "voice_error": "Voice recognition is unavailable. Please type your question.",
        "no_image": "Please capture or upload a crop photograph first.",
        "clear_chat": "Clear Conversation",
        "chat_title": "Talk to RYTHU MITHRA",
        "features": "Farming Services",
        "system": "System Information",
        "weather_note": "Weather information is based on Open-Meteo forecasts, not an official IMD warning.",
        "crop_note": "AI crop diagnosis is preliminary. Confirm serious disease problems with an agricultural expert.",
        "footer": "Built to support farmers and agricultural communities.",
        "rain": "Rain probability",
        "conditions": "Conditions",
        "send_hint": "Type your question in the chat box below.",
        "voice": "Voice Input",
        "image_source": "Choose photo source",
        "photo_camera": "Camera",
        "photo_upload": "Upload",
        "no_weather_location": "Please enter a location.",
        "unknown": "Unknown weather",
        "chat_error": "I could not complete that request. Please try again.",
        "profile_title": "Farmer Profile",
        "profile_description": "Save your farming information for personalized guidance.",
        "personal_details": "Personal Details",
        "farm_details": "Farm Details",
        "crop_details": "Crop Details",
        "preferences": "Preferences",
        "farmer_name": "Farmer Name",
        "age": "Age (optional)",
        "mobile": "Mobile Number (optional)",
        "state": "State",
        "district": "District",
        "village": "Village",
        "land": "Total Land Area (Acres)",
        "soil": "Soil Type",
        "irrigation": "Irrigation Facility",
        "main_crops": "Main Crops Grown",
        "current_crop": "Currently Growing Crop",
        "farming_type": "Farming Type",
        "preferred_language": "Preferred Language",
        "save_profile": "Save Farmer Profile",
        "profile_saved": "Farmer profile saved successfully!",
        "profile_error": "Unable to save the profile.",
        "clear_profile": "Clear Farmer Profile",
        "profile_cleared": "Farmer profile cleared.",
        "saved_profile": "Saved Profile",
        "no_profile": "No farmer profile saved yet.",
        "select_soil": "Select Soil Type",
        "select_irrigation": "Select Irrigation",
        "organic": "Organic",
        "conventional": "Conventional",
        "mixed": "Mixed",
        "confirm_clear": "I understand that clearing will delete my saved farmer details.",
        "current_crop_missing": "Select at least one main crop to choose your current crop.",
        "market_source": "Source: Third-party mandi data service",
        "market_note": "Prices are reported wholesale mandi prices in ₹ per quintal. They are not guaranteed farm-gate prices."
    },

    "తెలుగు": {
        "tagline": "మీ స్మార్ట్ వ్యవసాయ సహాయకుడు",
        "language": "భాష",
        "home": "హోమ్",
        "profile": "రైతు ప్రొఫైల్",
        "assistant": "AI వ్యవసాయ సహాయకుడు",
        "crop": "పంట వ్యాధుల గుర్తింపు",
        "weather": "వాతావరణ సమాచారం",
        "market": "మార్కెట్ ధరలు",
        "schemes": "ప్రభుత్వ పథకాలు",
        "fertilizer": "ఎరువుల సలహాలు",
        "cooperative": "సహకార సంఘాల సహాయం",
        "welcome": "RYTHU MITHRA కు స్వాగతం!",
        "welcome_text": "మీ తెలివైన వ్యవసాయ మిత్రుడు. ప్రశ్నలు అడగండి, పంట సమస్యలను గుర్తించండి, వ్యవసాయ సలహాలు పొందండి.",
        "ask": "RYTHU MITHRA ను అడగండి...",
        "location": "మీ గ్రామం లేదా పట్టణం పేరు నమోదు చేయండి",
        "get_weather": "వాతావరణం తెలుసుకోండి",
        "weather_title": "స్థానిక వాతావరణం",
        "temperature": "ఉష్ణోగ్రత",
        "humidity": "తేమ",
        "wind": "గాలి వేగం",
        "forecast": "3 రోజుల వాతావరణ సూచన",
        "upload": "పంట ఫోటో అప్‌లోడ్ చేయండి",
        "camera": "పంట ఫోటో తీయండి",
        "analyze": "పంటను విశ్లేషించండి",
        "crop_title": "పంట ఆరోగ్య విశ్లేషణ",
        "crop_help": "ప్రభావితమైన మొక్క యొక్క స్పష్టమైన ఫోటోను అప్‌లోడ్ చేయండి లేదా తీయండి.",
        "market_info": "ఆంధ్రప్రదేశ్ పంటల మార్కెట్ ధరలను చూడండి.",
        "market_help": "పంట మరియు జిల్లా ఆధారంగా నమోదైన టోకు ధరలను తెలుసుకోండి.",
        "scheme_info": "ప్రభుత్వ పథకాల వివరాలను అధికారిక వెబ్‌సైట్లలో నిర్ధారించుకోండి.",
        "scheme_help": "అర్హత మరియు దరఖాస్తు వివరాలను అధికారిక ప్రభుత్వ వెబ్‌సైట్లలో నిర్ధారించుకోండి.",
        "fertilizer_prompt": "ఎరువులు, నేల పోషకాలు, మోతాదు లేదా వాడే సమయం గురించి అడగండి.",
        "cooperative_prompt": "సహకార సంఘాలు, రుణాలు, నిల్వ, కొనుగోలు లేదా రైతు సంఘాల గురించి అడగండి.",
        "thinking": "RYTHU MITHRA ఆలోచిస్తోంది...",
        "analyzing": "మీ పంట ఫోటోను పరిశీలిస్తోంది...",
        "weather_error": "వాతావరణ సమాచారం పొందలేకపోయాము. ప్రాంతం పేరు మరియు ఇంటర్నెట్ కనెక్షన్ తనిఖీ చేయండి.",
        "ai_error": "స్థానిక AI స్పందించలేకపోయింది. Ollama నడుస్తోందో మరియు మోడల్ ఇన్‌స్టాల్ అయిందో తనిఖీ చేయండి.",
        "vision_error": "పంట ఫోటో విశ్లేషణ విఫలమైంది. Vision మోడల్ ఇన్‌స్టాల్ అయిందో తనిఖీ చేయండి.",
        "voice_error": "వాయిస్ గుర్తింపు అందుబాటులో లేదు. దయచేసి మీ ప్రశ్నను టైప్ చేయండి.",
        "no_image": "ముందుగా పంట ఫోటో తీయండి లేదా అప్‌లోడ్ చేయండి.",
        "clear_chat": "సంభాషణను తొలగించండి",
        "chat_title": "RYTHU MITHRA తో మాట్లాడండి",
        "features": "వ్యవసాయ సేవలు",
        "system": "సిస్టమ్ సమాచారం",
        "weather_note": "ఈ సమాచారం Open-Meteo వాతావరణ అంచనాల ఆధారంగా ఉంటుంది. ఇది అధికారిక IMD హెచ్చరిక కాదు.",
        "crop_note": "AI పంట నిర్ధారణ ప్రాథమిక సమాచారం మాత్రమే. తీవ్రమైన సమస్యల కోసం వ్యవసాయ నిపుణుడిని సంప్రదించండి.",
        "footer": "రైతులు మరియు వ్యవసాయ సమాజాల కోసం రూపొందించబడింది.",
        "rain": "వర్షం పడే అవకాశం",
        "conditions": "వాతావరణ పరిస్థితి",
        "send_hint": "క్రింద ఉన్న చాట్ బాక్స్‌లో మీ ప్రశ్నను టైప్ చేయండి.",
        "voice": "వాయిస్ ఇన్‌పుట్",
        "image_source": "ఫోటో విధానాన్ని ఎంచుకోండి",
        "photo_camera": "కెమెరా",
        "photo_upload": "అప్‌లోడ్",
        "no_weather_location": "దయచేసి ప్రాంతం పేరు నమోదు చేయండి.",
        "unknown": "తెలియని వాతావరణం",
        "chat_error": "మీ అభ్యర్థనను పూర్తి చేయలేకపోయాను. మళ్లీ ప్రయత్నించండి.",
        "profile_title": "రైతు ప్రొఫైల్",
        "profile_description": "వ్యక్తిగత వ్యవసాయ సలహాల కోసం మీ వివరాలను భద్రపరచండి.",
        "personal_details": "వ్యక్తిగత వివరాలు",
        "farm_details": "పొలం వివరాలు",
        "crop_details": "పంట వివరాలు",
        "preferences": "ప్రాధాన్యతలు",
        "farmer_name": "రైతు పేరు",
        "age": "వయస్సు (ఐచ్ఛికం)",
        "mobile": "మొబైల్ నంబర్ (ఐచ్ఛికం)",
        "state": "రాష్ట్రం",
        "district": "జిల్లా",
        "village": "గ్రామం",
        "land": "మొత్తం భూమి (ఎకరాలు)",
        "soil": "నేల రకం",
        "irrigation": "నీటిపారుదల సౌకర్యం",
        "main_crops": "ప్రధాన పంటలు",
        "current_crop": "ప్రస్తుతం సాగు చేస్తున్న పంట",
        "farming_type": "వ్యవసాయ విధానం",
        "preferred_language": "ప్రాధాన్య భాష",
        "save_profile": "రైతు ప్రొఫైల్ భద్రపరచండి",
        "profile_saved": "రైతు ప్రొఫైల్ విజయవంతంగా భద్రపరచబడింది!",
        "profile_error": "ప్రొఫైల్ భద్రపరచలేకపోయాము.",
        "clear_profile": "రైతు ప్రొఫైల్ తొలగించండి",
        "profile_cleared": "రైతు ప్రొఫైల్ తొలగించబడింది.",
        "saved_profile": "భద్రపరచిన ప్రొఫైల్",
        "no_profile": "ఇంకా రైతు ప్రొఫైల్ భద్రపరచలేదు.",
        "select_soil": "నేల రకాన్ని ఎంచుకోండి",
        "select_irrigation": "నీటిపారుదల ఎంచుకోండి",
        "organic": "సేంద్రీయ",
        "conventional": "సాధారణ",
        "mixed": "మిశ్రమ",
        "confirm_clear": "మీ వివరాలు తొలగించబడతాయని నాకు తెలుసు.",
        "current_crop_missing": "ప్రస్తుత పంటను ఎంచుకోవడానికి కనీసం ఒక ప్రధాన పంటను ఎంచుకోండి.",
        "market_source": "మూలం: థర్డ్ పార్టీ మార్కెట్ డేటా సేవ",
        "market_note": "ధరలు క్వింటాల్‌కు రూపాయల్లో నమోదైన టోకు మార్కెట్ ధరలు మాత్రమే."
    }
}


# ============================================================
# 3. PROFILE STORAGE
# ============================================================

def load_farmer_profile():
    try:
        if PROFILE_FILE.exists():
            with open(PROFILE_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)

            if isinstance(data, dict):
                return data

    except (OSError, json.JSONDecodeError) as error:
        print("Profile loading error:", error)

    return {}


def save_farmer_profile(profile):
    try:
        WORKSPACE.mkdir(parents=True, exist_ok=True)

        with open(PROFILE_FILE, "w", encoding="utf-8") as file:
            json.dump(
                profile,
                file,
                ensure_ascii=False,
                indent=4
            )

        return True

    except OSError as error:
        print("Profile saving error:", error)
        return False


def clear_farmer_profile():
    try:
        if PROFILE_FILE.exists():
            PROFILE_FILE.unlink()

        return True

    except OSError as error:
        print("Profile clearing error:", error)
        return False


# ============================================================
# 4. WEATHER CODES
# ============================================================

WEATHER_CODES = {
    0: ("Clear sky", "ఆకాశం నిర్మలంగా ఉంది"),
    1: ("Mainly clear", "ఆకాశం ఎక్కువగా నిర్మలంగా ఉంది"),
    2: ("Partly cloudy", "కొంత మేఘావృతం"),
    3: ("Overcast", "పూర్తిగా మేఘావృతం"),
    45: ("Fog", "పొగమంచు"),
    48: ("Depositing rime fog", "పొగమంచు"),
    51: ("Light drizzle", "తేలికపాటి చిరుజల్లు"),
    53: ("Moderate drizzle", "మోస్తరు చిరుజల్లు"),
    55: ("Dense drizzle", "బలమైన చిరుజల్లు"),
    61: ("Slight rain", "తేలికపాటి వర్షం"),
    63: ("Moderate rain", "మోస్తరు వర్షం"),
    65: ("Heavy rain", "భారీ వర్షం"),
    71: ("Slight snowfall", "తేలికపాటి మంచు"),
    73: ("Moderate snowfall", "మోస్తరు మంచు"),
    75: ("Heavy snowfall", "భారీ మంచు"),
    80: ("Rain showers", "జల్లుల వర్షం"),
    81: ("Moderate rain showers", "మోస్తరు జల్లుల వర్షం"),
    82: ("Heavy rain showers", "తీవ్రమైన జల్లుల వర్షం"),
    95: ("Thunderstorm", "ఉరుములతో కూడిన వర్షం"),
    96: ("Thunderstorm with hail", "వడగళ్లతో ఉరుములు"),
    99: ("Heavy thunderstorm with hail", "భారీ వడగళ్ల వర్షం")
}


def get_weather_description(code, language):
    values = WEATHER_CODES.get(code)

    if values is None:
        return LANGUAGES[language]["unknown"]

    return values[0] if language == "English" else values[1]


# ============================================================
# 5. SESSION STATE
# ============================================================

DEFAULTS = {
    "language": "English",
    "messages": [],
    "weather_data": None,
    "weather_location": "",
    "crop_analysis": None,
    "crop_analysis_key": None,
    "last_audio_hash": None,
    "selected_service": "Home",
    "voice_enabled": False,
    "farmer_profile": load_farmer_profile()
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

# Refresh saved profile when the app reruns.
st.session_state.farmer_profile = load_farmer_profile()

lang = st.session_state.language
T = LANGUAGES[lang]


# ============================================================
# 6. AGRICULTURE THEME
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --forest: #174A30;
    --leaf: #367C4B;
    --leaf-light: #DCEED8;
    --background: #F0F6E9;
    --cream: #FFF3D6;
    --cream-text: #79521C;
    --white: #FFFFFF;
    --border: #A8C9A8;
    --soft-green: #EAF4E5;
    --muted-green: #52785B;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: var(--background) !important;
    color: var(--forest) !important;
}

.stApp p, .stApp li, .stApp label,
.stApp span, .stApp div, .stApp small {
    color: var(--forest);
}

.stApp h1, .stApp h2, .stApp h3,
.stApp h4, .stApp h5 {
    color: var(--forest) !important;
}

section[data-testid="stSidebar"] {
    background: var(--forest) !important;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span {
    color: var(--white) !important;
}

section[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: var(--white) !important;
    border: 2px solid var(--leaf-light) !important;
}

section[data-testid="stSidebar"] [data-baseweb="select"] * {
    color: var(--forest) !important;
    -webkit-text-fill-color: var(--forest) !important;
}

.rm-hero {
    background: linear-gradient(120deg, #174A30, #367C4B) !important;
    padding: 34px;
    border-radius: 22px;
    margin-bottom: 24px;
}

.rm-hero h1, .rm-hero p, .rm-hero span {
    color: var(--white) !important;
}

.rm-card {
    background: var(--white) !important;
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 22px;
    min-height: 130px;
}

.rm-card h3 {
    color: var(--forest) !important;
    font-size: 19px;
}

.rm-card p, .rm-card div {
    color: var(--muted-green) !important;
}

.stTextInput input, .stTextArea textarea,
.stNumberInput input, [data-testid="stChatInput"] textarea {
    background: var(--white) !important;
    color: var(--forest) !important;
    -webkit-text-fill-color: var(--forest) !important;
    border: 2px solid var(--border) !important;
    caret-color: var(--leaf) !important;
    border-radius: 10px !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder,
[data-testid="stChatInput"] textarea::placeholder {
    color: var(--muted-green) !important;
    -webkit-text-fill-color: var(--muted-green) !important;
    opacity: 1 !important;
}

[data-baseweb="select"] > div {
    background: var(--white) !important;
    border: 2px solid var(--border) !important;
    border-radius: 10px !important;
}

[data-baseweb="select"] *,
[data-baseweb="select"] input {
    color: var(--forest) !important;
    -webkit-text-fill-color: var(--forest) !important;
}

[data-baseweb="popover"], [data-baseweb="menu"],
[role="listbox"] {
    background: var(--white) !important;
    border-color: var(--border) !important;
}

[role="option"] {
    background: var(--white) !important;
    color: var(--forest) !important;
    -webkit-text-fill-color: var(--forest) !important;
}

[role="option"]:hover, [aria-selected="true"] {
    background: var(--leaf-light) !important;
    color: var(--forest) !important;
    -webkit-text-fill-color: var(--forest) !important;
}

.stRadio label, .stRadio label span, .stRadio p,
.stCheckbox label, .stCheckbox label span, .stCheckbox p {
    color: var(--forest) !important;
}

.stButton > button {
    background: var(--leaf) !important;
    color: var(--white) !important;
    border: 2px solid var(--forest) !important;
    border-radius: 12px;
    min-height: 44px;
    font-weight: 700;
}

.stButton > button *,
.stButton > button p,
.stButton > button span {
    color: var(--white) !important;
    -webkit-text-fill-color: var(--white) !important;
}

.stButton > button:hover {
    background: var(--forest) !important;
}

[data-testid="stFileUploader"] {
    background: var(--white) !important;
    border: 2px solid var(--border) !important;
    border-radius: 12px;
}

[data-testid="stFileUploader"] * {
    color: var(--forest) !important;
}

[data-testid="stMetric"] {
    background: var(--white) !important;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 14px;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] * {
    color: var(--muted-green) !important;
}

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] * {
    color: var(--forest) !important;
}

div[data-testid="stChatMessage"] {
    background: var(--white) !important;
    border-radius: 14px;
    border: 1px solid var(--border);
    padding: 12px;
}

div[data-testid="stChatMessage"] p,
div[data-testid="stChatMessage"] li {
    color: var(--forest) !important;
}

[data-testid="stChatInput"] {
    background: var(--white) !important;
    border: 2px solid var(--border) !important;
    border-radius: 12px !important;
}

[data-testid="stAlert"] {
    background: var(--soft-green) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: var(--forest) !important;
}

.stCaption, [data-testid="stCaption"], small {
    color: var(--muted-green) !important;
}

[data-testid="stExpander"] {
    background: var(--white) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary span {
    color: var(--forest) !important;
}

.stApp a {
    color: var(--leaf) !important;
    font-weight: 700;
}

.rm-footer {
    color: var(--muted-green) !important;
    text-align: center;
    padding: 25px 0 10px;
    font-size: 13px;
}

button:focus-visible, input:focus-visible,
textarea:focus-visible {
    outline: 3px solid #E2A83B !important;
    outline-offset: 2px !important;
}

[data-testid="stDataFrame"] {
    background: var(--white) !important;
}

[data-testid="stDataFrame"] * {
    color: var(--forest) !important;
}

hr {
    border-color: var(--border) !important;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# 7. UI HELPERS
# ============================================================

def show_hero(title, subtitle):
    st.markdown(
        f"""
        <div class="rm-hero">
            <h1>🌱 {html.escape(title)}</h1>
            <p>{html.escape(subtitle)}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def service_card(icon, title, description):
    st.markdown(
        f"""
        <div class="rm-card">
            <div style="font-size:30px;">{icon}</div>
            <h3>{html.escape(title)}</h3>
            <p>{html.escape(description)}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# 8. FARMER PROFILE
# ============================================================

def show_farmer_profile():
    show_hero(T["profile_title"], T["profile_description"])

    profile = st.session_state.farmer_profile

    soil_options = [
        T["select_soil"],
        "Red Soil",
        "Black Soil",
        "Alluvial Soil",
        "Sandy Soil",
        "Clay Soil",
        "Loamy Soil",
        "Other"
    ]

    irrigation_options = [
        T["select_irrigation"],
        "Borewell",
        "Canal",
        "Rainfed",
        "Drip Irrigation",
        "Sprinkler",
        "Other"
    ]

    farming_options = [
        T["conventional"],
        T["organic"],
        T["mixed"]
    ]

    crop_options = [
        "Rice",
        "Paddy",
        "Maize",
        "Cotton",
        "Chilli",
        "Groundnut",
        "Sugarcane",
        "Turmeric",
        "Mango",
        "Tomato",
        "Onion",
        "Potato",
        "Red Gram",
        "Green Gram",
        "Black Gram",
        "Other"
    ]

    st.markdown("### " + T["personal_details"])

    with st.form("farmer_profile_form"):

        name = st.text_input(
            T["farmer_name"],
            value=profile.get("name", "")
        )

        age = st.number_input(
            T["age"],
            min_value=18,
            max_value=100,
            value=int(profile.get("age", 18))
        )

        mobile = st.text_input(
            T["mobile"],
            value=profile.get("mobile", "")
        )

        st.markdown("### " + T["farm_details"])

        state = st.text_input(
            T["state"],
            value=profile.get("state", "Andhra Pradesh")
        )

        district = st.text_input(
            T["district"],
            value=profile.get("district", "")
        )

        village = st.text_input(
            T["village"],
            value=profile.get("village", "")
        )

        land_area = st.number_input(
            T["land"],
            min_value=0.0,
            max_value=10000.0,
            value=float(profile.get("land_area", 0.0)),
            step=0.5
        )

        soil_index = (
            soil_options.index(profile["soil_type"])
            if profile.get("soil_type") in soil_options
            else 0
        )

        soil_type = st.selectbox(
            T["soil"],
            soil_options,
            index=soil_index
        )

        irrigation_index = (
            irrigation_options.index(profile["irrigation"])
            if profile.get("irrigation") in irrigation_options
            else 0
        )

        irrigation = st.selectbox(
            T["irrigation"],
            irrigation_options,
            index=irrigation_index
        )

        st.markdown("### " + T["crop_details"])

        saved_crops = [
            crop for crop in profile.get("crops", [])
            if crop in crop_options
        ]

        selected_crops = st.multiselect(
            T["main_crops"],
            crop_options,
            default=saved_crops
        )

        available_current_crops = selected_crops or crop_options

        saved_current_crop = profile.get("current_crop", "")

        current_crop_index = (
            available_current_crops.index(saved_current_crop)
            if saved_current_crop in available_current_crops
            else 0
        )

        current_crop = st.selectbox(
            T["current_crop"],
            available_current_crops,
            index=current_crop_index
        )

        farming_index = (
            farming_options.index(profile["farming_type"])
            if profile.get("farming_type") in farming_options
            else 0
        )

        farming_type = st.selectbox(
            T["farming_type"],
            farming_options,
            index=farming_index
        )

        st.markdown("### " + T["preferences"])

        preferred_language = st.selectbox(
            T["preferred_language"],
            ["English", "తెలుగు"],
            index=(
                0 if profile.get("language", lang) == "English"
                else 1
            )
        )

        submitted = st.form_submit_button(
            "💾 " + T["save_profile"],
            use_container_width=True
        )

        if submitted:

            if not name.strip():
                st.error("Please enter your farmer name.")

            elif not village.strip():
                st.error("Please enter your village.")

            elif not district.strip():
                st.error("Please enter your district.")

            elif not selected_crops:
                st.error(T["current_crop_missing"])

            else:
                new_profile = {
                    "name": name.strip(),
                    "age": age,
                    "mobile": mobile.strip(),
                    "state": state.strip(),
                    "district": district.strip(),
                    "village": village.strip(),
                    "land_area": land_area,
                    "soil_type": soil_type,
                    "irrigation": irrigation,
                    "crops": selected_crops,
                    "current_crop": current_crop,
                    "farming_type": farming_type,
                    "language": preferred_language
                }

                if save_farmer_profile(new_profile):
                    st.session_state.farmer_profile = new_profile
                    st.success(T["profile_saved"])
                    st.rerun()
                else:
                    st.error(T["profile_error"])

    # Display saved profile
    profile = st.session_state.farmer_profile

    if profile:
        st.divider()
        st.markdown("### " + T["saved_profile"])

        col1, col2 = st.columns(2)

        with col1:
            st.write(
                f"**{T['farmer_name']}:**",
                profile.get("name", "")
            )
            st.write(
                f"**{T['age']}:**",
                profile.get("age", "")
            )
            st.write(
                f"**{T['mobile']}:**",
                profile.get("mobile") or "Not provided"
            )
            st.write(
                f"**{T['village']}:**",
                profile.get("village", "")
            )
            st.write(
                f"**{T['district']}:**",
                profile.get("district", "")
            )

        with col2:
            st.write(
                f"**{T['state']}:**",
                profile.get("state", "")
            )
            st.write(
                f"**{T['land']}:**",
                str(profile.get("land_area", 0)) + " acres"
            )
            st.write(
                f"**{T['soil']}:**",
                profile.get("soil_type", "")
            )
            st.write(
                f"**{T['irrigation']}:**",
                profile.get("irrigation", "")
            )
            st.write(
                f"**{T['current_crop']}:**",
                profile.get("current_crop", "")
            )

        st.write(
            f"**{T['main_crops']}:**",
            ", ".join(profile.get("crops", []))
        )

        if st.checkbox(T["confirm_clear"], key="confirm_profile_clear"):
            if st.button("🗑️ " + T["clear_profile"]):
                if clear_farmer_profile():
                    st.session_state.farmer_profile = {}
                    st.success(T["profile_cleared"])
                    st.rerun()
                else:
                    st.error(T["profile_error"])

    else:
        st.info(T["no_profile"])


# ============================================================
# 9. AI SYSTEM PROMPT AND FARMER CONTEXT
# ============================================================

def get_system_prompt(language):

    if language == "తెలుగు":
        return """
నువ్వు రైతు మిత్ర అనే వ్యవసాయ AI సహాయకుడివి.

ముఖ్యమైన నియమాలు:
1. ఎల్లప్పుడూ తెలుగులోనే సమాధానం ఇవ్వాలి.
2. రైతుకు సులభంగా అర్థమయ్యే భాష ఉపయోగించాలి.
3. తెలుగు మరియు ఇంగ్లీష్ కలిపి అడిగినా అర్థం చేసుకోవాలి.
4. అవసరమైనప్పుడు చిన్న దశలుగా సూచనలు ఇవ్వాలి.
5. తెలియని విషయాలను కల్పించి చెప్పకూడదు.
6. ఖచ్చితమైన మందుల లేదా ఎరువుల మోతాదులను ఊహించి చెప్పకూడదు.
7. పంట వ్యాధి అనుమానం ఉంటే వ్యవసాయ అధికారిని సంప్రదించమని సూచించాలి.
8. తాజా వాతావరణం, మార్కెట్ ధరలు లేదా ప్రభుత్వ పథకాల సమాచారం లేకపోతే నిజాయితీగా చెప్పాలి.
9. నువ్వు రైతు మిత్ర AI సహాయకుడివని గుర్తుంచుకో.
10. సమాధానాలు స్పష్టంగా, స్నేహపూర్వకంగా ఉండాలి.
"""

    return """
You are RYTHU MITHRA, a helpful AI farming assistant.

Rules:
1. Always respond in English.
2. Understand mixed Telugu-English questions.
3. Use simple language suitable for farmers.
4. Give clear, practical steps.
5. Never invent facts, prices, schemes or weather information.
6. Never guess exact pesticide or fertilizer dosages.
7. Recommend an agricultural expert for serious crop disease issues.
8. Clearly state when live data is unavailable.
9. Identify yourself as RYTHU MITHRA.
10. Be friendly, clear and concise.
"""


def get_farmer_context():

    # Load the most recently saved profile.
    profile = load_farmer_profile()

    if not profile:
        return """
No farmer profile has been saved.

Do not assume the farmer's location, land size, soil or crops.
If the question needs crop-specific information, ask which crop
the farmer is currently growing.
"""

    crops = profile.get("crops", [])

    if isinstance(crops, list):
        crops = ", ".join(crops)

    return f"""
FARMER PROFILE - PERSONALIZED FARMING CONTEXT

Farmer name: {profile.get('name') or 'Not provided'}

Location:
Village: {profile.get('village') or 'Not provided'}
District: {profile.get('district') or 'Not provided'}
State: {profile.get('state') or 'Not provided'}

Land area: {profile.get('land_area', 'Not provided')} acres
Soil type: {profile.get('soil_type', 'Not provided')}
Irrigation: {profile.get('irrigation', 'Not provided')}

Main crops: {crops or 'Not provided'}
CURRENT CROP: {profile.get('current_crop') or 'Not selected'}

Farming type: {profile.get('farming_type', 'Not provided')}

PERSONALIZATION INSTRUCTIONS:

1. Use the current crop when the farmer asks about their crop.
2. Give advice suitable for the farmer's location and soil.
3. Consider irrigation facilities when suggesting farming practices.
4. Explain recommendations in simple practical steps.
5. Never assume information that is missing.
6. Never invent pesticide or fertilizer dosages.
7. Never invent live weather or market prices.
8. Do not reveal or repeat the farmer's mobile number.
9. Do not unnecessarily repeat personal information.
"""


def ask_jarvis(messages, language):

    try:
        system_message = (
            get_system_prompt(language)
            + "\n\n"
            + get_farmer_context()
        )

        response = ollama.chat(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_message
                }
            ] + messages,
            options={
                "temperature": 0.4,
                "num_predict": 450
            }
        )

        answer = response.message.content

        return answer if answer else T["chat_error"]

    except Exception as error:
        print("Ollama chat error:", error)
        return T["ai_error"]


# ============================================================
# 10. CROP IMAGE ANALYSIS
# ============================================================

def analyze_crop_image(image_bytes, language):

    if language == "తెలుగు":
        prompt = """
ఈ మొక్క ఫోటోను పరిశీలించి రైతుకు తెలుగులో సులభంగా నివేదిక ఇవ్వండి.

1. మొక్క ఆరోగ్య స్థితి
2. కనిపిస్తున్న లక్షణాలు
3. ఉండే అవకాశం ఉన్న సమస్య
4. రైతు తీసుకోవాల్సిన జాగ్రత్తలు
5. తదుపరి చర్య

నిర్ధారణ ఖచ్చితంగా తెలియకపోతే స్పష్టంగా చెప్పండి.
ఫోటో ఆధారంగా మాత్రమే ఖచ్చితమైన వ్యాధి నిర్ధారణ చేయవద్దు.
మందుల మోతాదులను ఊహించి చెప్పవద్దు.
ఫోటోలో మొక్క స్పష్టంగా లేకపోతే చెప్పండి.
"""
    else:
        prompt = """
Examine this crop photograph and prepare a simple report for a farmer.

1. Crop health status
2. Visible symptoms
3. Possible problem
4. Recommended precautions
5. Next steps

Be honest about uncertainty.
Do not claim a definite diagnosis from an image alone.
Do not invent pesticide or fertilizer dosages.
If the plant is not clearly visible, explain that.
"""

    try:
        result = ollama.chat(
            model=VISION_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                    "images": [image_bytes]
                }
            ],
            options={
                "temperature": 0.1,
                "repeat_penalty": 1.3,
                "top_p": 0.8,
                "num_predict": 450
            }
        )

        answer = result.message.content

        return answer if answer else T["vision_error"]

    except Exception as error:
        print("Vision model error:", error)
        return T["vision_error"]


# ============================================================
# 11. WEATHER SERVICE
# ============================================================

def get_weather(location):

    try:
        geo_response = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={
                "name": location,
                "count": 1,
                "language": "en",
                "format": "json"
            },
            timeout=15
        )

        geo_response.raise_for_status()

        results = geo_response.json().get("results", [])

        if not results:
            return None

        place = results[0]

        forecast_response = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": (
                    "temperature_2m,relative_humidity_2m,"
                    "apparent_temperature,is_day,precipitation,"
                    "weather_code,wind_speed_10m"
                ),
                "daily": (
                    "weather_code,temperature_2m_max,"
                    "temperature_2m_min,precipitation_probability_max"
                ),
                "timezone": "auto",
                "forecast_days": 3
            },
            timeout=15
        )

        forecast_response.raise_for_status()

        return {
            "place": place,
            "weather": forecast_response.json()
        }

    except Exception as error:
        print("Weather error:", error)
        return None


def show_weather(data, language):

    if not data:
        st.error(T["weather_error"])
        return

    weather = data["weather"]
    current = weather["current"]
    daily = weather["daily"]
    place = data["place"]

    place_name = place.get("name", "")
    admin = place.get("admin1", "")

    st.subheader(
        "📍 " + ", ".join(
            part for part in [place_name, admin] if part
        )
    )

    cols = st.columns(4)

    with cols[0]:
        st.metric(
            T["temperature"],
            f'{current["temperature_2m"]} °C'
        )

    with cols[1]:
        st.metric(
            T["humidity"],
            f'{current["relative_humidity_2m"]}%'
        )

    with cols[2]:
        st.metric(
            T["wind"],
            f'{current["wind_speed_10m"]} km/h'
        )

    with cols[3]:
        st.metric(
            T["rain"],
            f'{current["precipitation"]} mm'
        )

    st.info(
        "🌤️ " + T["conditions"] + ": "
        + get_weather_description(
            current["weather_code"],
            language
        )
    )

    st.markdown("### " + T["forecast"])

    for i in range(len(daily["time"])):

        date = daily["time"][i]
        code = daily["weather_code"][i]
        low = daily["temperature_2m_min"][i]
        high = daily["temperature_2m_max"][i]
        rain = daily["precipitation_probability_max"][i]

        description = get_weather_description(code, language)

        st.markdown(
            f"""
            <div class="rm-card" style="margin-bottom:10px;min-height:0;">
                <b>📅 {html.escape(date)}</b>
                <div style="margin-top:8px;">
                    🌡️ {low}°C - {high}°C
                    &nbsp;&nbsp; 🌧️ {rain}%
                </div>
                <div style="margin-top:6px;">
                    {html.escape(description)}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.caption(T["weather_note"])


# ============================================================
# 12. MARKET PRICE SERVICE
# ============================================================

def get_market_prices(commodity, district=""):

    url = "https://api.dharun.dev/v1/mandi"

    params = {
        "commodity": commodity,
        "state": "Andhra Pradesh",
        "limit": 100
    }

    if district.strip():
        params["district"] = district.strip()

    try:
        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        response.raise_for_status()

        result = response.json()

        if isinstance(result, list):
            return result

        records = result.get("data", [])

        return records if isinstance(records, list) else None

    except Exception as error:
        print("Market price error:", error)
        return None


# ============================================================
# 13. VOICE SERVICES
# ============================================================

@st.cache_resource
def load_whisper():

    if WhisperModel is None:
        return None

    try:
        return WhisperModel(
            "base",
            device="cpu",
            compute_type="int8"
        )

    except Exception as error:
        print("Whisper error:", error)
        return None


def transcribe_audio(audio_bytes, language):

    model = load_whisper()

    if model is None:
        return None

    temporary_file = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".wav",
            delete=False
        ) as file:
            file.write(audio_bytes)
            temporary_file = file.name

        language_code = "te" if language == "తెలుగు" else "en"

        segments, info = model.transcribe(
            temporary_file,
            language=language_code,
            beam_size=3
        )

        text = " ".join(
            segment.text.strip()
            for segment in segments
        )

        return text.strip() if text.strip() else None

    except Exception as error:
        print("Audio transcription error:", error)
        return None

    finally:
        if temporary_file and os.path.exists(temporary_file):
            os.remove(temporary_file)


def speak_text(text):

    if pyttsx3 is None:
        return

    try:
        engine = pyttsx3.init()
        engine.setProperty("rate", 165)
        engine.say(text)
        engine.runAndWait()
        engine.stop()

    except Exception as error:
        print("Speech output error:", error)


# ============================================================
# 14. CHAT PROCESSING
# ============================================================

def process_message(user_text):

    st.session_state.messages.append({
        "role": "user",
        "content": user_text
    })

    answer = ask_jarvis(
        st.session_state.messages,
        st.session_state.language
    )

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    return answer


# ============================================================
# 15. SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.markdown(
        """
        <div style="text-align:center;padding:18px 5px 22px;">
            <div style="font-size:48px;">🌱</div>
            <div style="font-size:25px;font-weight:800;color:white;">
                RYTHU MITHRA
            </div>
            <div style="font-size:18px;color:#DCEED8;">
                రైతు మిత్ర
            </div>
            <div style="font-size:12px;color:#DCEED8;margin-top:7px;">
                Your Smart Farming Companion
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    new_language = st.selectbox(
        T["language"],
        ["English", "తెలుగు"],
        index=0 if lang == "English" else 1
    )

    if new_language != lang:
        st.session_state.language = new_language
        st.rerun()

    st.markdown("---")
    st.markdown("### 🌾 " + T["features"])

    services = [
        ("Home", "🏡", T["home"]),
        ("Profile", "👨‍🌾", T["profile"]),
        ("Assistant", "🤖", T["assistant"]),
        ("Crop", "🌿", T["crop"]),
        ("Weather", "🌤️", T["weather"]),
        ("Market", "📊", T["market"]),
        ("Schemes", "🏛️", T["schemes"]),
        ("Fertilizer", "🧪", T["fertilizer"]),
        ("Cooperative", "🤝", T["cooperative"])
    ]

    for service_id, icon, label in services:

        if st.button(
            f"{icon}  {label}",
            key=f"nav_{service_id}",
            use_container_width=True
        ):
            st.session_state.selected_service = service_id
            st.rerun()

    st.markdown("---")

    profile_name = st.session_state.farmer_profile.get("name")

    if profile_name:
        st.markdown(f"**👨‍🌾 {profile_name}**")
    else:
        st.caption(T["no_profile"])

    if st.button(T["clear_chat"], use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    with st.expander(T["system"]):
        st.write("**Application:** RYTHU MITHRA")
        st.write("**Text AI:** " + MODEL)
        st.write("**Vision AI:** " + VISION_MODEL)
        st.write("**Runtime:** Ollama / Local")
        st.write("**Profile storage:** Local JSON file")


# ============================================================
# 16. PAGE SELECTION
# ============================================================

service = st.session_state.selected_service


# ============================================================
# 17. HOME
# ============================================================

if service == "Home":

    show_hero(
        "RYTHU MITHRA | రైతు మిత్ర",
        T["tagline"]
    )

    st.markdown(f"## 🌾 {T['welcome']}")
    st.write(T["welcome_text"])

    profile = st.session_state.farmer_profile

    if profile:

        st.success(
            f"Welcome, {profile.get('name') or 'Farmer'}! "
            "Your farmer profile is active."
        )

        st.write(
            f"📍 {profile.get('village', '')}, "
            f"{profile.get('district', '')}, "
            f"{profile.get('state', '')}"
        )

        st.write(
            "🌾 Current crop: "
            + (profile.get("current_crop") or "Not specified")
        )

    else:

        st.info(
            "Create your Farmer Profile to receive personalized farming guidance."
            if lang == "English"
            else "వ్యక్తిగత వ్యవసాయ సలహాల కోసం రైతు ప్రొఫైల్ సృష్టించండి."
        )

    st.markdown("### " + T["features"])

    cards = [
        ("👨‍🌾", T["profile"], T["profile_description"]),
        ("🤖", T["assistant"], T["ask"]),
        ("🌿", T["crop"], T["crop_help"]),
        ("🌤️", T["weather"], T["weather_note"]),
        ("📊", T["market"], T["market_info"]),
        ("🏛️", T["schemes"], T["scheme_info"]),
        ("🧪", T["fertilizer"], T["fertilizer_prompt"]),
        ("🤝", T["cooperative"], T["cooperative_prompt"])
    ]

    for start in range(0, len(cards), 2):

        cols = st.columns(2)

        for j, col in enumerate(cols):

            index = start + j

            if index < len(cards):

                icon, title, description = cards[index]

                with col:
                    service_card(
                        icon,
                        title,
                        description
                    )

    st.markdown("---")

    st.markdown(
        """
        <div style="text-align:center;padding:20px;">
            <div style="font-size:36px;">🌱</div>
            <h2 style="color:#174A30;">RYTHU MITHRA</h2>
            <p style="color:#52785B;">
                రైతు మిత్ర - Your Smart Farming Companion
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# 18. FARMER PROFILE
# ============================================================

elif service == "Profile":

    show_farmer_profile()


# ============================================================
# 19. AI FARMING ASSISTANT
# ============================================================

elif service == "Assistant":

    show_hero(
        T["chat_title"],
        T["tagline"]
    )

    st.info(T["send_hint"])

    profile = st.session_state.farmer_profile

    if profile:

        st.caption(
            "Personalized guidance enabled for "
            + (profile.get("name") or "your farmer profile")
            + " | Current crop: "
            + (profile.get("current_crop") or "Not selected")
        )

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input(T["ask"])

    if prompt:

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner(T["thinking"]):
                answer = process_message(prompt)

            st.markdown(answer)

            if st.session_state.voice_enabled:
                speak_text(answer)

    st.markdown("---")
    st.markdown("### 🎙️ " + T["voice"])

    audio = st.audio_input(
        "Record your question",
        key="voice_recording"
    )

    if audio is not None:

        audio_bytes = audio.getvalue()

        audio_hash = hashlib.sha256(
            audio_bytes
        ).hexdigest()

        if audio_hash != st.session_state.last_audio_hash:

            st.session_state.last_audio_hash = audio_hash

            with st.spinner(T["thinking"]):

                recognized = transcribe_audio(
                    audio_bytes,
                    st.session_state.language
                )

            if recognized:

                st.success(recognized)

                with st.chat_message("assistant"):

                    answer = process_message(recognized)

                    st.markdown(answer)

                    if st.session_state.voice_enabled:
                        speak_text(answer)

            else:
                st.error(T["voice_error"])

    st.checkbox(
        "Enable spoken answers",
        key="voice_enabled"
    )


# ============================================================
# 20. CROP DISEASE DETECTION
# ============================================================

elif service == "Crop":

    show_hero(
        T["crop_title"],
        T["crop_help"]
    )

    st.info(T["crop_note"])

    source = st.radio(
        T["image_source"],
        [T["photo_camera"], T["photo_upload"]],
        horizontal=True
    )

    image_file = None

    if source == T["photo_camera"]:

        image_file = st.camera_input(
            T["camera"],
            key="crop_camera"
        )

    else:

        image_file = st.file_uploader(
            T["upload"],
            type=["jpg", "jpeg", "png", "webp"],
            key="crop_upload"
        )

    if image_file is not None:

        image_bytes = image_file.getvalue()

        image_hash = hashlib.sha256(
            image_bytes
        ).hexdigest()

        st.image(
            image_bytes,
            caption=T["crop_title"],
            use_container_width=True
        )

        if st.session_state.crop_analysis_key != image_hash:
            st.session_state.crop_analysis = None

        if st.button(
            "🌿 " + T["analyze"],
            use_container_width=True
        ):

            with st.spinner(T["analyzing"]):

                result = analyze_crop_image(
                    image_bytes,
                    st.session_state.language
                )

                st.session_state.crop_analysis = result
                st.session_state.crop_analysis_key = image_hash

        if st.session_state.crop_analysis:

            st.markdown("---")
            st.markdown("### " + T["crop_title"])
            st.markdown(st.session_state.crop_analysis)

    else:
        st.info(T["no_image"])


# ============================================================
# 21. WEATHER UPDATES
# ============================================================

elif service == "Weather":

    show_hero(
        T["weather_title"],
        T["weather_note"]
    )

    saved_profile = st.session_state.farmer_profile

    default_location = st.session_state.weather_location

    if not default_location and saved_profile:

        default_location = ", ".join(
            value for value in [
                saved_profile.get("village", ""),
                saved_profile.get("district", ""),
                saved_profile.get("state", "")
            ] if value
        )

    location = st.text_input(
        T["location"],
        value=default_location
    )

    if st.button(
        "🌤️ " + T["get_weather"],
        use_container_width=True
    ):

        if not location.strip():

            st.warning(T["no_weather_location"])

        else:

            with st.spinner(T["thinking"]):
                result = get_weather(location.strip())

            if result:

                st.session_state.weather_data = result
                st.session_state.weather_location = location.strip()

            else:

                st.session_state.weather_data = None
                st.error(T["weather_error"])

    if st.session_state.weather_data:

        show_weather(
            st.session_state.weather_data,
            st.session_state.language
        )


# ============================================================
# 22. MARKET PRICES
# ============================================================

elif service == "Market":

    show_hero(
        T["market"],
        T["market_info"]
    )

    if lang == "English":

        st.write(
            "Find reported wholesale prices in Andhra Pradesh mandis."
        )

        commodity_label = "Select crop"
        district_label = "District (optional)"
        search_label = "Get Market Prices"
        no_data = "No reported prices found for this selection."
        error_msg = "Unable to retrieve market prices. Please try again."

    else:

        st.write(
            "ఆంధ్రప్రదేశ్ మార్కెట్లలో నమోదైన పంటల టోకు ధరలను తెలుసుకోండి."
        )

        commodity_label = "పంటను ఎంచుకోండి"
        district_label = "జిల్లా పేరు (ఐచ్ఛికం)"
        search_label = "మార్కెట్ ధరలు తెలుసుకోండి"
        no_data = "ఈ ఎంపికకు సంబంధించిన మార్కెట్ ధరలు అందుబాటులో లేవు."
        error_msg = "మార్కెట్ ధరలను పొందలేకపోయాము. మళ్లీ ప్రయత్నించండి."

    crops = [
        "Paddy(Dhan)(Common)",
        "Maize",
        "Cotton",
        "Groundnut",
        "Chilli",
        "Turmeric",
        "Tomato",
        "Onion",
        "Potato",
        "Red Gram",
        "Green Gram",
        "Black Gram",
        "Soyabean"
    ]

    selected_crop = st.selectbox(
        commodity_label,
        crops
    )

    profile_district = st.session_state.farmer_profile.get(
        "district",
        ""
    )

    district = st.text_input(
        district_label,
        value=profile_district,
        placeholder="Example: East Godavari"
    )

    if st.button(
        search_label,
        use_container_width=True
    ):

        with st.spinner(T["thinking"]):

            records = get_market_prices(
                selected_crop,
                district
            )

        if records is None:

            st.error(error_msg)

        elif len(records) == 0:

            st.warning(no_data)

        else:

            try:
                import pandas as pd

                df = pd.DataFrame(records)

                columns = {
                    "state": "State",
                    "district": "District",
                    "market": "Market",
                    "commodity": "Crop",
                    "variety": "Variety",
                    "arrival_date": "Date",
                    "min_price": "Minimum (₹/quintal)",
                    "max_price": "Maximum (₹/quintal)",
                    "modal_price": "Modal (₹/quintal)"
                }

                available = [
                    column for column in columns
                    if column in df.columns
                ]

                if not available:

                    st.warning(
                        "The market service returned data in an unexpected format."
                    )

                else:

                    df = df[available].rename(
                        columns=columns
                    )

                    for price_column in [
                        "Minimum (₹/quintal)",
                        "Maximum (₹/quintal)",
                        "Modal (₹/quintal)"
                    ]:

                        if price_column in df.columns:

                            df[price_column] = pd.to_numeric(
                                df[price_column],
                                errors="coerce"
                            )

                    st.success(
                        f"{len(df)} market records retrieved."
                    )

                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True
                    )

                    st.caption(T["market_source"])
                    st.info(T["market_note"])

            except Exception as error:

                print("Market display error:", error)

                st.error(
                    "Unable to display the returned market data."
                )

    st.markdown(
        "[View official AGMARKNET](https://agmarknet.gov.in/)"
    )


# ============================================================
# 23. GOVERNMENT SCHEMES
# ============================================================

elif service == "Schemes":

    show_hero(
        T["schemes"],
        T["tagline"]
    )

    st.warning(T["scheme_info"])
    st.write(T["scheme_help"])

    st.markdown("### Official government portals")

    st.markdown(
        "[PM-KISAN](https://pmkisan.gov.in/)"
    )

    st.markdown(
        "[Agriculture Infrastructure Fund](https://agriinfra.dac.gov.in/)"
    )

    st.markdown(
        "[Ministry of Agriculture and Farmers Welfare](https://agriwelfare.gov.in/)"
    )

    st.markdown(
        "[PM Fasal Bima Yojana](https://pmfby.gov.in/)"
    )

    st.caption(
        "Always verify current eligibility, deadlines and application "
        "procedures on official websites."
    )


# ============================================================
# 24. FERTILIZER GUIDANCE
# ============================================================

elif service == "Fertilizer":

    show_hero(
        T["fertilizer"],
        T["fertilizer_prompt"]
    )

    fertilizer_question = st.text_area(
        T["ask"],
        height=110,
        key="fertilizer_question"
    )

    if st.button("🧪 Get Guidance"):

        if fertilizer_question.strip():

            question = (
                "The farmer needs fertilizer guidance. "
                "Explain soil testing, crop stage, nutrient requirements "
                "and safe application practices. Never invent exact dosage. "
                + fertilizer_question
            )

            with st.spinner(T["thinking"]):

                answer = ask_jarvis(
                    [{"role": "user", "content": question}],
                    st.session_state.language
                )

            st.markdown(answer)

    st.info(
        "For exact fertilizer dosage, use a soil test and consult "
        "your local agricultural officer."
    )


# ============================================================
# 25. COOPERATIVE ASSISTANCE
# ============================================================

elif service == "Cooperative":

    show_hero(
        T["cooperative"],
        T["cooperative_prompt"]
    )

    cooperative_question = st.text_area(
        T["ask"],
        height=110,
        key="cooperative_question"
    )

    if st.button("🤝 Get Assistance"):

        if cooperative_question.strip():

            question = (
                "Help a farmer with cooperative society information. "
                "Explain practical steps in simple language. "
                "Do not invent local cooperative contacts or loan terms. "
                + cooperative_question
            )

            with st.spinner(T["thinking"]):

                answer = ask_jarvis(
                    [{"role": "user", "content": question}],
                    st.session_state.language
                )

            st.markdown(answer)

    st.markdown("### Useful topics")

    if lang == "English":

        st.markdown("""
        - Joining a Primary Agricultural Cooperative Society (PACS)
        - Understanding agricultural credit
        - Crop storage and procurement
        - Farmer Producer Organisations (FPOs)
        - Cooperative marketing
        """)

    else:

        st.markdown("""
        - ప్రాథమిక వ్యవసాయ సహకార సంఘంలో సభ్యత్వం
        - వ్యవసాయ రుణాల వివరాలు
        - పంట నిల్వ మరియు కొనుగోలు
        - రైతు ఉత్పత్తిదారుల సంఘాలు
        - సహకార మార్కెటింగ్
        """)


# ============================================================
# 26. FOOTER
# ============================================================

st.markdown("---")

st.markdown(
    f"""
    <div class="rm-footer">
        🌱 <b>RYTHU MITHRA | రైతు మిత్ర</b><br>
        {html.escape(T["footer"])}
    </div>
    """,
    unsafe_allow_html=True
)
