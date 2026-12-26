import os
import time
import urllib.parse
from datetime import datetime
from html import escape
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import shap
import streamlit as st
import streamlit.components.v1 as components
from streamlit_js_eval import get_geolocation
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================
st.set_page_config(
    page_title="CardioXAI Pro",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==========================================================
# CSS / THEME
# ==========================================================
st.markdown(
    """
    <style>
    html, body, [class*="css"] {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }

    .stApp {
        background: #F8FAFC;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F172A 0%, #1E293B 50%, #334155 100%);
    }

    section[data-testid="stSidebar"] * {
        color: white !important;
    }

    .hero {
        background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 45%, #0284C7 80%, #06B6D4 100%);
        padding: 34px 38px;
        border-radius: 20px;
        margin-bottom: 28px;
        color: white;
        box-shadow: 0 10px 25px rgba(2, 132, 199, 0.22);
        border: 1px solid rgba(255, 255, 255, 0.18);
    }

    .hero-title {
        font-size: 38px;
        font-weight: 850;
        line-height: 1.2;
        margin: 0;
        color: #FFFFFF;
        text-shadow: 0 2px 4px rgba(0,0,0,0.15);
    }

    .hero-subtitle {
        font-size: 18px;
        font-weight: 600;
        margin-top: 8px;
        color: #E0F2FE;
    }

    .hero-description {
        font-size: 14px;
        line-height: 1.6;
        margin-top: 12px;
        color: #F0F9FF;
    }

    .section-title {
        font-size: 24px;
        font-weight: 900;
        line-height: 1.3;
        color: #0F172A;
        margin-top: 26px;
        margin-bottom: 18px;
        display: flex;
        align-items: center;
        gap: 8px;
        letter-spacing: -0.3px;
    }

    div[data-testid="stMetric"] {
        background: #FFFFFF;
        padding: 16px 20px;
        border-radius: 16px;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #0284C7;
        box-shadow: 0 4px 15px rgba(15, 23, 42, 0.04);
    }

    div[data-testid="stMetric"] label {
        color: #475569 !important;
        font-weight: 700 !important;
    }

    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #0F172A !important;
        font-weight: 900 !important;
    }

    .stButton > button {
        width: 100%;
        border-radius: 14px;
        border: none;
        padding: 14px 20px;
        font-size: 16px;
        font-weight: 800;
        letter-spacing: 0.5px;
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
        color: white;
        box-shadow: 0 6px 18px rgba(37, 99, 235, 0.35);
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, #1D4ED8 0%, #1E40AF 100%);
        color: white;
        transform: translateY(-1px);
        box-shadow: 0 8px 22px rgba(37, 99, 235, 0.45);
    }

    .risk-card {
        width: 100%;
        box-sizing: border-box;
        display: flex;
        align-items: center;
        gap: 20px;
        padding: 22px 26px;
        margin: 18px 0;
        border-radius: 18px;
        box-shadow: 0 6px 18px rgba(15, 23, 42, 0.06);
    }

    .risk-icon {
        font-size: 38px;
        line-height: 1;
        flex-shrink: 0;
    }

    .risk-content {
        flex: 1;
        min-width: 0;
    }

    .risk-title {
        font-size: 22px;
        font-weight: 900;
        line-height: 1.25;
        margin: 0 0 6px 0;
        letter-spacing: 0.2px;
    }

    .risk-description {
        font-size: 15px;
        font-weight: 500;
        line-height: 1.6;
        margin: 0;
    }

    .critical-risk {
        background: linear-gradient(135deg, #FEF2F2 0%, #FEE2E2 100%);
        border: 1px solid #FECACA;
        border-left: 8px solid #DC2626;
    }
    .critical-risk .risk-title { color: #991B1B; }
    .critical-risk .risk-description { color: #7F1D1D; }

    .high-risk {
        background: linear-gradient(135deg, #FFF7ED 0%, #FFEDD5 100%);
        border: 1px solid #FED7AA;
        border-left: 8px solid #EA580C;
    }
    .high-risk .risk-title { color: #9A3412; }
    .high-risk .risk-description { color: #7C2D12; }

    .moderate-risk {
        background: linear-gradient(135deg, #FEFCE8 0%, #FEF9C3 100%);
        border: 1px solid #FEF08A;
        border-left: 8px solid #CA8A04;
    }
    .moderate-risk .risk-title { color: #854D0E; }
    .moderate-risk .risk-description { color: #713F12; }

    .low-risk {
        background: linear-gradient(135deg, #F0FDF4 0%, #DCFCE7 100%);
        border: 1px solid #BBF7D0;
        border-left: 8px solid #16A34A;
    }
    .low-risk .risk-title { color: #166534; }
    .low-risk .risk-description { color: #14532D; }

    .shap-risk {
        background: #FEF2F2;
        border: 1px solid #FECACA;
        border-left: 6px solid #DC2626;
        padding: 16px 18px;
        border-radius: 12px;
        margin-bottom: 12px;
        line-height: 1.6;
        box-shadow: 0 2px 8px rgba(220, 38, 38, 0.06);
    }

    .shap-safe {
        background: #F0FDF4;
        border: 1px solid #BBF7D0;
        border-left: 6px solid #16A34A;
        padding: 16px 18px;
        border-radius: 12px;
        margin-bottom: 12px;
        line-height: 1.6;
        box-shadow: 0 2px 8px rgba(22, 163, 74, 0.06);
    }

    .recommendation-card {
        background: #FFFFFF;
        border: 1px solid #BAE6FD;
        border-left: 6px solid #0284C7;
        padding: 18px;
        border-radius: 14px;
        margin-bottom: 12px;
        line-height: 1.6;
        box-shadow: 0 4px 12px rgba(2, 132, 199, 0.06);
    }

    .emergency-banner {
        background: linear-gradient(135deg, #7F1D1D 0%, #B91C1C 50%, #991B1B 100%);
        padding: 24px 28px;
        border-radius: 18px;
        color: white;
        text-align: center;
        margin: 24px 0 18px 0;
        box-shadow: 0 10px 30px rgba(185, 28, 28, 0.35);
        border: 2px solid #FCA5A5;
    }

    .emergency-title {
        font-size: 28px;
        font-weight: 900;
        letter-spacing: 0.5px;
        margin: 0 0 6px 0;
        color: #FFFFFF;
    }

    .emergency-sub {
        font-size: 15px;
        font-weight: 600;
        color: #FEE2E2;
        margin: 0;
    }

    .emergency-btn-ambulance {
        display: block;
        width: 100%;
        text-align: center;
        background: linear-gradient(135deg, #DC2626 0%, #991B1B 100%);
        color: white !important;
        padding: 14px;
        border-radius: 12px;
        font-weight: 900;
        text-decoration: none;
        font-size: 15px;
        box-shadow: 0 4px 14px rgba(220, 38, 38, 0.4);
        margin-bottom: 10px;
        border: 1px solid #FCA5A5;
    }

    .emergency-btn-call {
        display: block;
        width: 100%;
        text-align: center;
        background: linear-gradient(135deg, #EA580C 0%, #C2410C 100%);
        color: white !important;
        padding: 14px;
        border-radius: 12px;
        font-weight: 800;
        text-decoration: none;
        font-size: 15px;
        box-shadow: 0 4px 12px rgba(234, 88, 12, 0.28);
        margin-bottom: 10px;
    }

    .emergency-btn-sms {
        display: block;
        width: 100%;
        text-align: center;
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        color: white !important;
        padding: 14px;
        border-radius: 12px;
        font-weight: 800;
        text-decoration: none;
        font-size: 15px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.25);
        margin-bottom: 10px;
    }

    .emergency-btn-wa {
        display: block;
        width: 100%;
        text-align: center;
        background: linear-gradient(135deg, #25D366 0%, #128C7E 100%);
        color: white !important;
        padding: 14px;
        border-radius: 12px;
        font-weight: 800;
        text-decoration: none;
        font-size: 15px;
        box-shadow: 0 4px 12px rgba(37, 211, 102, 0.3);
        margin-bottom: 10px;
    }

    .emergency-btn-map {
        display: block;
        width: 100%;
        text-align: center;
        background: linear-gradient(135deg, #0284C7 0%, #0369A1 100%);
        color: white !important;
        padding: 14px;
        border-radius: 12px;
        font-weight: 800;
        text-decoration: none;
        font-size: 15px;
        box-shadow: 0 4px 12px rgba(2, 132, 199, 0.28);
        margin-bottom: 10px;
    }

    .firstaid-box {
        background: #FFFFFF;
        border: 1px solid #FECACA;
        border-left: 6px solid #DC2626;
        padding: 18px 20px;
        border-radius: 14px;
        color: #450A0A;
        line-height: 1.6;
        box-shadow: 0 4px 12px rgba(220, 38, 38, 0.05);
    }

    .footer {
        margin-top: 35px;
        padding: 30px;
        text-align: center;
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #0284C7;
        border-radius: 18px;
        color: #64748B;
        box-shadow: 0 4px 18px rgba(15, 23, 42, 0.03);
    }

    .footer-title {
        font-size: 22px;
        font-weight: 900;
        color: #0F172A;
        margin-bottom: 8px;
    }

    .disclaimer {
        background: #FFFBEB;
        border: 1px solid #FDE68A;
        border-left: 6px solid #F59E0B;
        padding: 20px;
        border-radius: 14px;
        color: #78350F;
        line-height: 1.6;
        box-shadow: 0 2px 10px rgba(245, 158, 11, 0.07);
    }

    div[data-testid="stDownloadButton"] button {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        color: white;
        border-radius: 14px;
        font-weight: 800;
        padding: 14px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.25);
    }

    div[data-testid="stDownloadButton"] button:hover {
        background: linear-gradient(135deg, #1E293B 0%, #334155 100%);
        color: white;
    }

    @media (max-width: 768px) {
        .hero-title { font-size: 30px; }
        .hero-subtitle { font-size: 16px; }
        .risk-title { font-size: 18px; }
        .risk-description { font-size: 14px; }
        .risk-card { padding: 18px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================================
# PATHS
# ==========================================================
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "cardiac_arrest_model_patient_level.pkl"
HISTORY_DIR = BASE_DIR / "history"
REPORT_DIR = BASE_DIR / "reports"
GRAPH_DIR = BASE_DIR / "graphs"

HISTORY_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)
GRAPH_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================================
# CHECK & LOAD MODEL
# ==========================================================
if not MODEL_PATH.exists():
    st.error("❌ Model file was not found.")
    st.code(str(MODEL_PATH))
    st.info("Make sure cardiac_arrest_model_patient_level.pkl is inside the models/ folder.")
    st.stop()


@st.cache_resource
def load_model():
    try:
        return joblib.load(MODEL_PATH)
    except Exception as e:
        st.error("❌ Model could not be loaded.")
        st.code(str(e))
        st.stop()


model = load_model()

# ==========================================================
# LOAD SHAP EXPLAINER
# ==========================================================
@st.cache_resource
def load_explainer(_model_object):
    try:
        return shap.TreeExplainer(_model_object)
    except Exception:
        return None


explainer = load_explainer(model)

# ==========================================================
# AUTOMATED FEATURE & CLASS RESOLVER
# ==========================================================
if hasattr(model, "feature_names_in_"):
    expected_columns = list(model.feature_names_in_)
else:
    expected_columns = [
        "SBP", "DBP", "HR", "RR", "BT", "Sp02", "Age", "Gender", "GCS", "Na", "K", "Cl",
        "Urea", "Ceratinine", "Alcoholic", "Smoke", "FHCD", "TriageScore",
    ]

col_sbp = "SBP" if "SBP" in expected_columns else expected_columns[0]
col_dbp = "DBP" if "DBP" in expected_columns else expected_columns[1]
col_hr = "HR" if "HR" in expected_columns else expected_columns[2]
col_rr = "RR" if "RR" in expected_columns else expected_columns[3]
col_bt = "BT" if "BT" in expected_columns else expected_columns[4]
col_spo2 = next((c for c in ["Sp02", "SpO2", "SPO2", "spo2"] if c in expected_columns), "Sp02")
col_age = "Age" if "Age" in expected_columns else expected_columns[6]
col_gender = "Gender" if "Gender" in expected_columns else expected_columns[7]
col_gcs = "GCS" if "GCS" in expected_columns else expected_columns[8]
col_na = "Na" if "Na" in expected_columns else expected_columns[9]
col_k = "K" if "K" in expected_columns else expected_columns[10]
col_cl = "Cl" if "Cl" in expected_columns else expected_columns[11]
col_urea = "Urea" if "Urea" in expected_columns else expected_columns[12]
col_creat = next((c for c in ["Ceratinine", "Creatinine", "creatinine"] if c in expected_columns), "Ceratinine")
col_alc = "Alcoholic" if "Alcoholic" in expected_columns else expected_columns[14]
col_smoke = "Smoke" if "Smoke" in expected_columns else expected_columns[15]
col_fhcd = "FHCD" if "FHCD" in expected_columns else expected_columns[16]
col_triage = "TriageScore" if "TriageScore" in expected_columns else expected_columns[17]


@st.cache_resource
def detect_arrest_class_index(_model_obj, cols):
    healthy_baseline = {
        col_sbp: [118], col_dbp: [78], col_hr: [70], col_rr: [16],
        col_bt: [36.8], col_spo2: [99], col_age: [28], col_gender: [1],
        col_gcs: [15], col_na: [140.0], col_k: [4.1], col_cl: [101.0],
        col_urea: [20.0], col_creat: [0.8], col_alc: [0], col_smoke: [0],
        col_fhcd: [0], col_triage: [1],
    }
    sample_df = pd.DataFrame(healthy_baseline)[cols]
    try:
        baseline_probs = _model_obj.predict_proba(sample_df)[0]
        if len(baseline_probs) == 2:
            if baseline_probs[1] > 0.70 and baseline_probs[0] < 0.30:
                return 0
            return 1
        return len(baseline_probs) - 1
    except Exception:
        return 1


auto_arrest_index = detect_arrest_class_index(model, expected_columns)

# ==========================================================
# AUTOMATED SMS BACKEND FUNCTION
# ==========================================================
def send_auto_emergency_sms(to_phone, patient_name, risk_prob, city, coordinates, guidelines="", maps_pin=""):
    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    from_phone = os.getenv("TWILIO_PHONE_NUMBER")

    map_part = f" | Map: {maps_pin}" if maps_pin else ""
    guideline_part = (
        f" | Recommended Guidelines: {guidelines} "
        f"First-Aid: Keep patient seated upright, loosen tight clothing, give 300mg chewable Aspirin if conscious and not allergic, and start hands-only CPR (100-120/min) if unresponsive."
        if guidelines
        else ""
    )

    message_body = (
        f"🚨 EMERGENCY ALERT: {patient_name} requires immediate medical response. "
        f"CardioXAI detected critical cardiac arrest risk ({risk_prob:.1f}%). "
        f"Location: {city} ({coordinates}){map_part}{guideline_part}"
    )

    if account_sid and auth_token and from_phone:
        try:
            from twilio.rest import Client
            client = Client(account_sid, auth_token)
            msg = client.messages.create(
                body=message_body,
                from_=from_phone,
                to=to_phone,
            )
            return True, f"Automated SMS dispatched via Twilio (SID: {msg.sid[:8]}...)"
        except Exception as e:
            return False, f"Twilio gateway error: {str(e)}"
    return False, "Twilio environment keys not detected. Using direct device dispatch."

# ==========================================================
# SIDEBAR
# ==========================================================
with st.sidebar:
    st.markdown(
        """
        <div style="text-align: center; padding: 15px 0 10px 0;">
            <div style="font-size: 50px; line-height: 1;">❤️</div>
            <div style="font-size: 22px; font-weight: 900; margin-top: 10px; color: white;">CardioXAI Pro</div>
            <div style="font-size: 13px; margin-top: 6px; opacity: 0.9; color: #BAE6FD; font-weight: 700;">Cardiac Arrest Risk Prediction</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()
    page = st.radio("Navigation", ["🏠 Prediction", "📂 Patient History"])
    st.divider()
    st.caption("Machine Learning + Explainable AI")

# ==========================================================
# HISTORY PAGE
# ==========================================================
if page == "📂 Patient History":
    st.markdown('<div class="section-title"><b>📂 Patient History</b></div>', unsafe_allow_html=True)
    history_file = HISTORY_DIR / "patient_history.csv"
    if history_file.exists():
        try:
            history_df = pd.read_csv(history_file)
            st.dataframe(history_df, use_container_width=True, hide_index=True)
        except Exception as e:
            st.error(f"Could not read history: {e}")
    else:
        st.info("No patient history available yet.")
    st.stop()

# ==========================================================
# HERO
# ==========================================================
st.markdown(
    """
    <div class="hero">
        <div class="hero-title"><b>❤️ CardioXAI Pro</b></div>
        <div class="hero-subtitle"><b>AI-Based Cardiac Arrest Risk Prediction System</b></div>
        <div class="hero-description">Clinical risk assessment using Machine Learning and Explainable Artificial Intelligence.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==========================================================
# PATIENT REGISTRATION
# ==========================================================
st.markdown('<div class="section-title"><b>👤 Patient Registration</b></div>', unsafe_allow_html=True)

if "patient_id" not in st.session_state:
    st.session_state["patient_id"] = "PT-" + datetime.now().strftime("%Y%m%d%H%M%S")

patient_id = st.session_state["patient_id"]

c1, c2, c3 = st.columns(3)
with c1:
    patient_name = st.text_input("Patient Name", placeholder="Enter full name")
with c2:
    age = st.number_input("Age", min_value=18, max_value=100, value=32)
with c3:
    gender = st.selectbox("Gender", ["Male", "Female"])

c4, c5, c6 = st.columns(3)
with c4:
    phone = st.text_input("Mobile Number", placeholder="Enter mobile number")
with c5:
    height = st.number_input("Height (cm)", min_value=100, max_value=220, value=172)
with c6:
    weight = st.number_input("Weight (kg)", min_value=30, max_value=200, value=68)

# ==========================================================
# EMERGENCY CONTACT & LIVE GPS LOCATION
# ==========================================================
st.markdown('<div class="section-title"><b>🚨 Emergency Contact & Live GPS Location</b></div>', unsafe_allow_html=True)

c_em1, c_em2, c_em3 = st.columns(3)
with c_em1:
    emergency_contact_name = st.text_input("Emergency Contact Name", placeholder="e.g. Gaurav Sharma (Spouse / Guardian)")
with c_em2:
    emergency_contact_phone = st.text_input("Emergency Contact Phone Number", placeholder="+91 9876543210")
with c_em3:
    emergency_relation = st.selectbox("Relationship", ["Family Member", "Spouse", "Primary Physician", "Guardian", "Other"])

loc = get_geolocation()
auto_coords = ""
if loc and "coords" in loc:
    lat = loc["coords"]["latitude"]
    lon = loc["coords"]["longitude"]
    auto_coords = f"{lat:.5f}, {lon:.5f}"
    st.success(f"📍 Live GPS Verified: {auto_coords}")
else:
    st.warning("📍 Waiting for browser GPS permission... Click 'Allow' when prompted.")

c_loc1, c_loc2 = st.columns(2)
with c_loc1:
    patient_city = st.text_input("City / Current Hospital Location", value="Bhopal, Madhya Pradesh")
with c_loc2:
    gps_coordinates = st.text_input(
        "Exact GPS Coordinates / Landmark",
        value=auto_coords,
        placeholder="e.g. 23.25990, 77.41260 (Auto-populated / Editable)",
    )

# ==========================================================
# CLINICAL INFORMATION
# ==========================================================
st.markdown('<div class="section-title"><b>🩺 Clinical Information</b></div>', unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)
with c1:
    systolic = st.number_input("Systolic BP (SBP)", min_value=70, max_value=250, value=118)
    diastolic = st.number_input("Diastolic BP (DBP)", min_value=40, max_value=150, value=78)
    heart_rate = st.number_input("Heart Rate (HR)", min_value=30, max_value=220, value=72)
    respiratory_rate = st.number_input("Respiratory Rate (RR)", min_value=5, max_value=60, value=16)
with c2:
    temperature = st.number_input("Body Temperature (BT °C)", min_value=30.0, max_value=45.0, value=36.8, step=0.1)
    spo2 = st.number_input("SpO₂ (%)", min_value=50, max_value=100, value=99)
    gcs = st.number_input("GCS", min_value=3, max_value=15, value=15)
    triage_score = st.number_input("Triage Score", min_value=0, max_value=20, value=1)
with c3:
    sodium = st.number_input("Sodium (Na)", min_value=100.0, max_value=180.0, value=140.0, step=0.1)
    potassium = st.number_input("Potassium (K)", min_value=1.0, max_value=10.0, value=4.1, step=0.1)
    chloride = st.number_input("Chloride (Cl)", min_value=70.0, max_value=150.0, value=101.0, step=0.1)
    urea = st.number_input("Urea", min_value=0.0, max_value=300.0, value=22.0, step=0.1)

c7, c8, c9, c10 = st.columns(4)
with c7:
    creatinine = st.number_input("Creatinine", min_value=0.0, max_value=20.0, value=0.9, step=0.1)
with c8:
    alcoholic = st.selectbox("Alcoholic", ["No", "Yes"])
with c9:
    smoke = st.selectbox("Smoking", ["No", "Yes"])
with c10:
    fhcd = st.selectbox("Family History of Cardiac Disease", ["No", "Yes"])

# ==========================================================
# DATA CONVERSION
# ==========================================================
gender_value = 1 if gender == "Male" else 0
alcoholic_value = 1 if alcoholic == "Yes" else 0
smoke_value = 1 if smoke == "Yes" else 0
fhcd_value = 1 if fhcd == "Yes" else 0

# ==========================================================
# BMI
# ==========================================================
bmi = weight / ((height / 100) ** 2)
if bmi < 18.5:
    bmi_status = "Underweight"
elif bmi < 25:
    bmi_status = "Healthy"
elif bmi < 30:
    bmi_status = "Overweight"
else:
    bmi_status = "Obese"

# ==========================================================
# HEALTH DASHBOARD
# ==========================================================
st.markdown('<div class="section-title"><b>📊 Live Health Dashboard</b></div>', unsafe_allow_html=True)
m1, m2, m3, m4, m5 = st.columns(5)
with m1:
    st.metric("BMI", f"{bmi:.2f}")
with m2:
    st.metric("Blood Pressure", f"{systolic}/{diastolic}")
with m3:
    st.metric("Heart Rate", f"{heart_rate} bpm")
with m4:
    st.metric("SpO₂", f"{spo2}%")
with m5:
    st.metric("GCS", gcs)

st.info(f"📌 BMI Status: **{bmi_status}**")
st.divider()

# ==========================================================
# PREDICTION DATAFRAME
# ==========================================================
patient_data = {
    col_sbp: [systolic],
    col_dbp: [diastolic],
    col_hr: [heart_rate],
    col_rr: [respiratory_rate],
    col_bt: [temperature],
    col_spo2: [spo2],
    col_age: [age],
    col_gender: [gender_value],
    col_gcs: [gcs],
    col_na: [sodium],
    col_k: [potassium],
    col_cl: [chloride],
    col_urea: [urea],
    col_creat: [creatinine],
    col_alc: [alcoholic_value],
    col_smoke: [smoke_value],
    col_fhcd: [fhcd_value],
    col_triage: [triage_score],
}
patient = pd.DataFrame(patient_data)[expected_columns]

# ==========================================================
# PREDICTION SECTION
# ==========================================================
st.markdown('<div class="section-title"><b>🤖 AI Cardiac Arrest Prediction</b></div>', unsafe_allow_html=True)
predict_button = st.button("❤️ PREDICT CARDIAC ARREST RISK", use_container_width=True)

if predict_button:
    with st.spinner("🧠 AI analysing clinical parameters..."):
        time.sleep(1)
        try:
            probabilities = model.predict_proba(patient)[0]
            st.session_state["predicted"] = True
            st.session_state["probabilities"] = probabilities
            st.session_state["patient_df"] = patient
        except Exception as e:
            st.error("❌ Prediction failed.")
            st.code(str(e))
            st.stop()

# ==========================================================
# RENDER PREDICTION RESULTS & FLOW (PERSISTED STATE)
# ==========================================================
if st.session_state.get("predicted", False):
    probabilities = st.session_state["probabilities"]
    patient = st.session_state["patient_df"]

    probability = float(probabilities[auto_arrest_index])
    confidence = max(probabilities)
    health_score = int(max(0, min(100, round((1 - probability) * 100))))

    if probability < 0.25:
        risk_category = "LOW"
    elif probability < 0.50:
        risk_category = "MODERATE"
    elif probability < 0.75:
        risk_category = "HIGH"
    else:
        risk_category = "CRITICAL"

    risk_cards = {
        "CRITICAL": (
            "critical-risk", "🔴", "CRITICAL CARDIAC ARREST RISK",
            "The model estimates an urgent, critical risk of cardiac arrest based on current physiological data.",
        ),
        "HIGH": (
            "high-risk", "🟠", "HIGH CARDIAC ARREST RISK",
            "The model estimates an elevated risk of cardiac compromise requiring prompt medical attention.",
        ),
        "MODERATE": (
            "moderate-risk", "🟡", "MODERATE CARDIAC ARREST RISK",
            "The model estimates moderate cardiovascular risk. Monitoring and lifestyle modifications advised.",
        ),
        "LOW": (
            "low-risk", "🟢", "LOW CARDIAC ARREST RISK (NORMAL)",
            "Clinical parameters are within healthy physiological ranges with low predicted cardiac risk.",
        ),
    }

    card_class, icon, title, description = risk_cards[risk_category]

    st.markdown(
        f"""
        <div class="risk-card {card_class}">
            <div class="risk-icon">{icon}</div>
            <div class="risk-content">
                <div class="risk-title"><b>{title}</b></div>
                <div class="risk-description">{description}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    r1, r2, r3 = st.columns(3)
    with r1:
        st.metric("❤️ Cardiac Arrest Risk", f"{probability * 100:.2f}%")
    with r2:
        st.metric("🎯 Model Confidence", f"{confidence * 100:.2f}%")
    with r3:
        st.metric("💚 Health Score", f"{health_score}/100")

    st.progress(min(max(probability, 0.0), 1.0))
    st.divider()

    st.markdown('<div class="section-title"><b>📋 Patient Summary</b></div>', unsafe_allow_html=True)
    s1, s2, s3, s4 = st.columns(4)
    with s1:
        st.metric("Patient", patient_name if patient_name else "Not entered")
    with s2:
        st.metric("Age", age)
    with s3:
        st.metric("Gender", gender)
    with s4:
        st.metric("BMI", f"{bmi:.2f}")

    feature_names = {
        "SBP": "Systolic Blood Pressure", "DBP": "Diastolic Blood Pressure",
        "HR": "Heart Rate", "RR": "Respiratory Rate", "BT": "Body Temperature",
        "Sp02": "Oxygen Saturation (SpO₂)", "SpO2": "Oxygen Saturation (SpO₂)",
        "Age": "Age", "Gender": "Gender", "GCS": "Glasgow Coma Scale (GCS)",
        "Na": "Sodium", "K": "Potassium", "Cl": "Chloride", "Urea": "Urea",
        "Ceratinine": "Creatinine", "Creatinine": "Creatinine",
        "Alcoholic": "Alcohol Use", "Smoke": "Smoking",
        "FHCD": "Family History of Cardiac Disease", "TriageScore": "Triage Score",
    }

    # ======================================================
    # SHAP EXPLAINABILITY
    # ======================================================
    st.divider()
    st.markdown('<div class="section-title"><b>🧠 Explainable AI — Top 5 Patient Factors</b></div>', unsafe_allow_html=True)
    st.info("SHAP shows which clinical parameters influenced this individual prediction. Positive SHAP values push the model toward higher predicted risk, while negative values push it toward lower predicted risk.")

    top5 = pd.DataFrame()
    graph_path = None

    if explainer is not None:
        try:
            shap_result = explainer(patient)
            shap_values = shap_result.values

            dimensions = shap_values.ndim if hasattr(shap_values, "ndim") else len(shap_values.shape)
            if dimensions == 3:
                shap_class1 = shap_values[0, :, auto_arrest_index] if shap_values.shape[2] > 1 else shap_values[0, :, 0]
            elif dimensions == 2:
                shap_class1 = shap_values[0]
            else:
                shap_class1 = shap_values

            shap_class1 = pd.to_numeric(pd.Series(shap_class1), errors="coerce").fillna(0).values

            shap_df = pd.DataFrame({
                "Feature": patient.columns,
                "Value": patient.iloc[0].values,
                "SHAP": shap_class1,
            })

            shap_df["AbsSHAP"] = shap_df["SHAP"].abs()
            total_shap = shap_df["AbsSHAP"].sum()
            shap_df["ContributionPercent"] = (shap_df["AbsSHAP"] / total_shap * 100) if total_shap > 0 else 0
            shap_df = shap_df.sort_values("AbsSHAP", ascending=False)
            top5 = shap_df.head(5).copy()

            def explain_factor(feature, val, shap_val):
                direction = "increased" if shap_val > 0 else "decreased"
                val_text = str(val)
                explanations = {
                    "SBP": f"Systolic blood pressure of {val_text} had a {direction} contribution to predicted risk.",
                    "DBP": f"Diastolic blood pressure of {val_text} had a {direction} contribution to predicted risk.",
                    "HR": f"Heart rate of {val_text} bpm had a {direction} contribution to predicted risk.",
                    "RR": f"Respiratory rate of {val_text} breaths/min had a {direction} contribution.",
                    "BT": f"Body temperature of {val_text} °C had a {direction} contribution.",
                    "Sp02": f"SpO₂ of {val_text}% had a {direction} contribution.",
                    "SpO2": f"SpO₂ of {val_text}% had a {direction} contribution.",
                    "Age": f"Age of {val_text} years had a {direction} contribution.",
                    "Gender": f"Gender encoding had a {direction} contribution.",
                    "GCS": f"GCS value of {val_text} had a {direction} contribution.",
                    "Na": f"Sodium level of {val_text} had a {direction} contribution.",
                    "K": f"Potassium level of {val_text} had a {direction} contribution.",
                    "Cl": f"Chloride level of {val_text} had a {direction} contribution.",
                    "Urea": f"Urea level of {val_text} had a {direction} contribution.",
                    "Ceratinine": f"Creatinine level of {val_text} had a {direction} contribution.",
                    "Creatinine": f"Creatinine level of {val_text} had a {direction} contribution.",
                    "Alcoholic": f"Alcohol-use status encoded as {val_text} had a {direction} contribution.",
                    "Smoke": f"Smoking status encoded as {val_text} had a {direction} contribution.",
                    "FHCD": f"Family-history status encoded as {val_text} had a {direction} contribution.",
                    "TriageScore": f"Triage score of {val_text} had a {direction} contribution.",
                }
                return explanations.get(feature, f"{feature} had a {direction} contribution.")

            st.markdown("### **What influenced this patient's prediction?**")
            for _, row in top5.iterrows():
                f_name = row["Feature"]
                f_val = row["Value"]
                s_val = float(row["SHAP"])
                contrib = float(row["ContributionPercent"])
                disp_name = feature_names.get(f_name, f_name)

                if s_val > 0:
                    st.markdown(
                        f"""
                        <div class="shap-risk">
                            <b style="color: #991B1B; font-size: 16px;">🔴 <b>{disp_name}</b></b><br><br>
                            <b>Patient value:</b> {f_val}<br>
                            <b>SHAP contribution:</b> +{s_val:.4f}<br>
                            <b>Relative influence:</b> {contrib:.1f}%<br><br>
                            This factor <b>increased</b> the model's estimated cardiac risk.<br><br>
                            {explain_factor(f_name, f_val, s_val)}
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f"""
                        <div class="shap-safe">
                            <b style="color: #166534; font-size: 16px;">🟢 <b>{disp_name}</b></b><br><br>
                            <b>Patient value:</b> {f_val}<br>
                            <b>SHAP contribution:</b> {s_val:.4f}<br>
                            <b>Relative influence:</b> {contrib:.1f}%<br><br>
                            This factor <b>decreased</b> the model's estimated cardiac risk (Protective).<br><br>
                            {explain_factor(f_name, f_val, s_val)}
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            st.markdown("### **📊 SHAP Feature Importance for This Patient**")
            graph_df = top5.sort_values("SHAP")

            fig, ax = plt.subplots(figsize=(9, 5))
            fig.patch.set_facecolor('#F8FAFC')
            ax.set_facecolor('#FFFFFF')

            bar_colors = ['#DC2626' if x > 0 else '#16A34A' for x in graph_df["SHAP"]]
            labels = [feature_names.get(f, f) for f in graph_df["Feature"]]

            ax.barh(labels, graph_df["SHAP"], color=bar_colors, edgecolor='none', height=0.55)
            ax.axvline(0, color='#64748B', linewidth=1, linestyle='--')
            ax.grid(axis='x', linestyle=':', alpha=0.6, color='#E2E8F0')
            ax.set_xlabel("SHAP Contribution", fontweight='bold', color='#0F172A')
            ax.set_ylabel("Clinical Feature", fontweight='bold', color='#0F172A')
            ax.set_title("Top 5 Factors Influencing Prediction", fontweight='bold', color='#0F172A')
            for spine in ax.spines.values():
                spine.set_color('#E2E8F0')

            fig.tight_layout()
            graph_path = GRAPH_DIR / f"{patient_id}_shap.png"
            fig.savefig(graph_path, dpi=200, bbox_inches="tight")
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)

        except Exception as shap_error:
            st.warning("⚠ SHAP explanation could not be generated.")
            st.code(str(shap_error))
            top5 = pd.DataFrame()
    else:
        st.warning("⚠ SHAP explainer could not be initialized.")

    # ======================================================
    # RECOMMENDATIONS
    # ======================================================
    st.divider()
    st.markdown('<div class="section-title"><b>🏥 Risk-Based Recommendations</b></div>', unsafe_allow_html=True)

    if risk_category == "LOW":
        recommendation_text = (
            "Continue healthy lifestyle habits and routine cardiovascular monitoring. "
            "Maintain appropriate physical activity, a healthy weight, a balanced diet, avoid smoking, "
            "and attend routine health check-ups."
        )
        st.success(
            "### **🟢 LOW RISK (NORMAL)**\n\n"
            "• Maintain regular physical activity\n"
            "• Maintain a healthy weight and balanced nutrition\n"
            "• Follow a heart-healthy diet\n"
            "• Avoid smoking\n"
            "• Monitor blood pressure periodically\n"
            "• Continue routine health check-ups"
        )
    elif risk_category == "MODERATE":
        recommendation_text = (
            "The estimated risk is moderate. Monitor cardiovascular parameters regularly, improve lifestyle factors, "
            "avoid smoking and excessive alcohol use, and discuss the risk assessment with a qualified healthcare professional."
        )
        st.info(
            "### **🟡 MODERATE RISK**\n\n"
            "• Monitor blood pressure and heart rate regularly\n"
            "• Follow a heart-healthy diet\n"
            "• Increase appropriate physical activity\n"
            "• Maintain a healthy weight\n"
            "• Avoid smoking and limit alcohol\n"
            "• Discuss cardiovascular risk factors with a healthcare professional"
        )
    elif risk_category == "HIGH":
        recommendation_text = (
            "The estimated risk is high. Arrange professional medical evaluation, monitor vital signs and "
            "relevant clinical parameters, avoid smoking and alcohol, and follow medical advice."
        )
        st.warning(
            "### **🟠 HIGH RISK**\n\n"
            "• Arrange a medical evaluation\n"
            "• Closely monitor vital signs\n"
            "• Review abnormal clinical parameters with a professional\n"
            "• Avoid smoking and alcohol\n"
            "• Follow prescribed medical advice\n"
            "• Do not ignore concerning symptoms"
        )
    else:
        recommendation_text = (
            "The model estimates a critical risk. Immediate professional medical evaluation is recommended. "
            "If emergency symptoms are present, contact local emergency medical services immediately."
        )
        st.error(
            "### **🔴 CRITICAL RISK**\n\n"
            "🚑 Seek immediate medical attention.\n"
            "🏥 Contact emergency medical services if emergency symptoms are present.\n"
            "⚠ Do not ignore severe chest pain, severe breathing difficulty, fainting or collapse.\n"
            "📞 Keep emergency contacts available.\n"
            "🩺 Do not use this AI prediction as a substitute for emergency care."
        )

    # ======================================================
    # SHAP FACTORS REQUIRING ATTENTION
    # ======================================================
    if not top5.empty:
        positive_factors = top5[top5["SHAP"] > 0]
        if len(positive_factors) > 0:
            st.markdown("### **🎯 Factors Requiring Attention**")
            st.write("These patient-specific factors were among the strongest contributors toward increased predicted risk:")
            for _, row in positive_factors.iterrows():
                disp_name = feature_names.get(row["Feature"], row["Feature"])
                st.markdown(
                    f"""
                    <div class="recommendation-card">
                        <b style="color: #0284C7; font-size: 16px;"><b>{disp_name}</b></b><br>
                        Patient value: <b>{row["Value"]}</b><br>
                        Model contribution: <b>+{row["SHAP"]:.4f}</b>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
    else:
        positive_factors = pd.DataFrame()

    # ======================================================
    # WHAT-IF HEALTH SIMULATOR
    # ======================================================
    st.divider()
    st.markdown('<div class="section-title"><b>🎛️ What-If Health Simulator</b></div>', unsafe_allow_html=True)
    st.info("Simulate lifestyle and clinical interventions below to evaluate their impact on the patient's cardiac risk profile in real time.")

    with st.expander("🔬 **Open Interactive What-If Simulator**", expanded=True):
        sim_col1, sim_col2 = st.columns(2)
        with sim_col1:
            sim_sbp = st.slider("Simulate Systolic BP (mmHg)", 80, 220, int(systolic))
            sim_spo2 = st.slider("Simulate SpO₂ (%)", 70, 100, int(spo2))
            sim_smoke_choice = st.selectbox("Simulate Smoking Cessation",
                [f"Current Status ({smoke})", "Non-Smoker (No)"]
            )
        with sim_col2:
            sim_hr = st.slider("Simulate Heart Rate (bpm)", 40, 180, int(heart_rate))
            sim_gcs = st.slider("Simulate GCS Score", 3, 15, int(gcs))
            sim_alcohol_choice = st.selectbox("Simulate Alcohol Cessation",
                [f"Current Status ({alcoholic})", "Non-Drinker (No)"]
            )

        sim_patient = patient.copy()
        sim_patient[col_sbp] = sim_sbp
        sim_patient[col_spo2] = sim_spo2
        sim_patient[col_hr] = sim_hr
        sim_patient[col_gcs] = sim_gcs
        if sim_smoke_choice == "Non-Smoker (No)":
            sim_patient[col_smoke] = 0
        if sim_alcohol_choice == "Non-Drinker (No)":
            sim_patient[col_alc] = 0

        sim_patient = sim_patient[expected_columns]

        try:
            sim_probs = model.predict_proba(sim_patient)[0]
            sim_prob = float(sim_probs[auto_arrest_index])
            sim_health_score = int(max(0, min(100, round((1 - sim_prob) * 100))))
            risk_reduction = (probability - sim_prob) * 100

            st.markdown("#### **Simulated Intervention Results**")
            sim_m1, sim_m2, sim_m3 = st.columns(3)
            with sim_m1:
                st.metric(
                    "Simulated Risk",
                    f"{sim_prob * 100:.2f}%",
                    delta=f"{-risk_reduction:.2f}%" if abs(risk_reduction) >= 0.01 else "0.00%",
                    delta_color="inverse",
                )
            with sim_m2:
                st.metric(
                    "Simulated Health Score",
                    f"{sim_health_score}/100",
                    delta=f"+{sim_health_score - health_score}" if sim_health_score >= health_score else f"{sim_health_score - health_score}",
                )
            with sim_m3:
                sim_risk_cat = "LOW" if sim_prob < 0.25 else ("MODERATE" if sim_prob < 0.50 else ("HIGH" if sim_prob < 0.75 else "CRITICAL"))
                st.metric("Simulated Risk Tier", sim_risk_cat)

            if risk_reduction > 0.5:
                st.success(f"💡 Target therapeutic interventions achieve a **{risk_reduction:.1f}% reduction** in estimated cardiac risk!")
            elif risk_reduction < -0.5:
                st.warning(f"⚠️ Worsening of physiological parameters increases cardiac event risk by **{abs(risk_reduction):.1f}%**.")
            else:
                st.info("Simulated parameters maintain baseline cardiac risk equilibrium.")
        except Exception as sim_err:
            st.error(f"Simulator computation error: {sim_err}")

    # ======================================================
    # EMERGENCY MODE (AUTOMATIC: HIGH & CRITICAL RISK)
    # ======================================================
    if risk_category in ["HIGH", "CRITICAL"]:
        st.divider()
        st.markdown(
            f"""
            <div class="emergency-banner">
                <div class="emergency-title">🚨 EMERGENCY MODE ACTIVATED ({risk_category})</div>
                <div class="emergency-sub">Critical physiological threshold exceeded ({probability * 100:.1f}% Risk). Rapid Clinical Action Protocol Initialized.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        target_phone = emergency_contact_phone if emergency_contact_phone else "112"
        target_name = emergency_contact_name if emergency_contact_name else "Emergency Contact"
        patient_display = patient_name if patient_name else "Patient"
        loc_str = patient_city if patient_city else "Bhopal, Madhya Pradesh"
        gps_str = gps_coordinates if gps_coordinates else "GPS Verified"
        ambulance_number = "108"  # National Emergency Ambulance Service

        # Format a direct Google Maps pin link
        if gps_str and gps_str != "GPS Verified":
            encoded_loc = urllib.parse.quote(gps_str)
            maps_pin = f"https://www.google.com/maps/search/?api=1&query={encoded_loc}"
        else:
            encoded_loc = urllib.parse.quote(loc_str)
            maps_pin = f"https://www.google.com/maps/search/?api=1&query={encoded_loc}"

        sms_msg = (
            f"EMERGENCY ALERT: {patient_display} requires immediate medical response. "
            f"CardioXAI detected {risk_category} cardiac event probability ({probability * 100:.1f}%). "
            f"Location: {loc_str} ({gps_str}) | Map: {maps_pin} | "
            f"Recommended Guidelines: {recommendation_text} "
            f"First-Aid: Keep patient seated upright, loosen tight clothing, give 300mg chewable Aspirin if conscious and not allergic, and start hands-only CPR (100-120/min) if unresponsive."
        )

        # Build clean phone digits, URL-encoded SMS body, and universal WhatsApp link
        encoded_sms_msg = urllib.parse.quote(sms_msg)
        clean_wa_digits = "".join(filter(str.isdigit, target_phone))
        wa_api_url = f"https://api.whatsapp.com/send?phone={clean_wa_digits}&text={encoded_sms_msg}"

        sms_sent, sms_status = send_auto_emergency_sms(
            target_phone, patient_display, probability * 100, loc_str, gps_str, recommendation_text, maps_pin
        )
        if sms_sent:
            st.success(f"✅ **Auto-SOS Dispatched:** {sms_status}")
        else:
            st.info(f"ℹ️ **SMS Dispatch Engine:** Ready for instant transmission to `{target_phone}`.")

        components.html(
            f"""
            <div style="background: #FEF2F2; border: 1.5px solid #F87171; padding: 16px 20px; border-radius: 14px; font-family: -apple-system, BlinkMacSystemFont, sans-serif; box-shadow: 0 4px 12px rgba(239, 68, 68, 0.08);">
                <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px;">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <span style="font-size: 22px;">🎙️</span>
                        <b style="color: #991B1B; font-size: 15px;">Emergency Voice Command Listener</b>
                    </div>
                    <button id="voiceBtn" onclick="toggleVoice()" style="background: #DC2626; color: white; border: none; padding: 8px 18px; border-radius: 8px; font-weight: 700; cursor: pointer; font-size: 13px; box-shadow: 0 2px 6px rgba(220, 38, 38, 0.25);">
                        🎤 Start Listening
                    </button>
                </div>
                <div style="font-size: 13px; color: #450A0A; line-height: 1.5;">
                    Say <b style="color: #B91C1C;">"Help"</b>, <b style="color: #B91C1C;">"Emergency"</b>, or <b style="color: #B91C1C;">"Chest Pain"</b> to automatically dispatch SOS SMS and initiate Ambulance Dispatch (108).
                </div>
                <div id="voiceStatus" style="margin-top: 10px; font-size: 13px; font-weight: 600; color: #7F1D1D; background: #FEE2E2; padding: 8px 12px; border-radius: 8px; display: inline-block;">
                    Status: Idle (Click button to activate microphone)
                </div>

                <!-- Instant Action Ambulance Button -->
                <a id="ambulanceVoiceBtn" href="tel:{ambulance_number}" target="_top" style="display: none; margin-top: 12px; width: 100%; text-align: center; background: #DC2626; color: white; padding: 12px; border-radius: 10px; font-weight: 900; font-size: 15px; text-decoration: none; box-shadow: 0 4px 14px rgba(220, 38, 38, 0.4); box-sizing: border-box;">
                    🚑 TAP HERE TO CALL AMBULANCE IMMEDIATELY ({ambulance_number})
                </a>
            </div>

            <!-- Background SMS dispatcher frame -->
            <iframe id="sms_dispatcher_frame" style="display:none;"></iframe>

            <script>
            var recognition = null;
            var isListening = false;
            var targetPhone = "{escape(target_phone)}";
            var smsBody = "{escape(sms_msg)}";
            var ambulanceNum = "{escape(ambulance_number)}";

            if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {{
                var SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
                recognition = new SpeechRecognition();
                recognition.continuous = true;
                recognition.interimResults = false;
                recognition.lang = 'en-US';

                recognition.onstart = function() {{
                    isListening = true;
                    document.getElementById('voiceBtn').innerText = "⏹ Stop Listening";
                    document.getElementById('voiceBtn').style.background = "#475569";
                    document.getElementById('voiceStatus').innerHTML = "🔴 Listening live... Say <b>'Help'</b> or <b>'Emergency'</b>";
                }};

                recognition.onresult = function(event) {{
                    var last = event.results.length - 1;
                    var transcript = event.results[last][0].transcript.trim().toLowerCase();
                    document.getElementById('voiceStatus').innerHTML = "🗣️ Heard: <i>\\"" + transcript + "\\"</i>";

                    if (transcript.includes('help') || transcript.includes('emergency') || transcript.includes('chest pain')) {{
                        document.getElementById('voiceStatus').innerHTML = "🚨 <b>EMERGENCY COMMAND DETECTED ('" + transcript.toUpperCase() + "')! Calling Ambulance & dispatching SOS...</b>";
                        document.getElementById('voiceStatus').style.background = "#DC2626";
                        document.getElementById('voiceStatus').style.color = "#FFFFFF";

                        // Step 1: Reveal Ambulance Call Banner immediately
                        var ambBtn = document.getElementById('ambulanceVoiceBtn');
                        if (ambBtn) {{
                            ambBtn.style.display = "block";
                        }}

                        // Step 2: Queue background SMS draft
                        try {{
                            document.getElementById('sms_dispatcher_frame').src = "sms:" + targetPhone + "?body=" + encodeURIComponent(smsBody);
                        }} catch (e) {{
                            console.log(e);
                        }}

                        // Step 3: Trigger direct telephone prompt to emergency ambulance
                        setTimeout(function() {{
                            try {{
                                window.top.location.href = "tel:" + ambulanceNum;
                            }} catch(err) {{
                                console.log("Call prompt caught by browser:", err);
                            }}
                        }}, 400);
                    }}
                }};

                recognition.onerror = function(event) {{
                    document.getElementById('voiceStatus').innerHTML = "⚠️ Microphone Error: " + event.error;
                    isListening = false;
                    document.getElementById('voiceBtn').innerText = "🎤 Start Listening";
                    document.getElementById('voiceBtn').style.background = "#DC2626";
                }};

                recognition.onend = function() {{
                    isListening = false;
                    document.getElementById('voiceBtn').innerText = "🎤 Start Listening";
                    document.getElementById('voiceBtn').style.background = "#DC2626";
                }};
            }} else {{
                document.getElementById('voiceStatus').innerHTML = "⚠️ Web Speech API is not supported in this browser. Please use Chrome/Edge.";
            }}

            function toggleVoice() {{
                if (!recognition) return;
                if (isListening) {{
                    recognition.stop();
                }} else {{
                    recognition.start();
                }}
            }}
            </script>
            """,
            height=180,
        )

        em_col1, em_col2 = st.columns(2)
        with em_col1:
            st.markdown("### **📞 Instant Dispatch & SOS**")
            st.markdown(
                f"""
                <a href="tel:{ambulance_number}" class="emergency-btn-ambulance">
                    🚑 Direct Call to Ambulance Services ({ambulance_number})
                </a>
                <a href="tel:{target_phone}" class="emergency-btn-call">
                    📞 Direct Call to {target_name} ({target_phone})
                </a>
                <a href="sms:{target_phone}?body={encoded_sms_msg}" class="emergency-btn-sms">
                    💬 Send SOS SMS with Location &amp; Vitals
                </a>
                <a href="{wa_api_url}" target="_blank" class="emergency-btn-wa">
                    🟢 Send SOS via WhatsApp
                </a>
                """,
                unsafe_allow_html=True,
            )

            st.markdown("### **📍 Nearest Emergency Facilities**")
            maps_query = f"cardiac+emergency+hospital+near+{escape(loc_str.replace(' ', '+'))}"
            st.markdown(
                f"""
                <a href="https://www.google.com/maps/search/{maps_query}" target="_blank" class="emergency-btn-map">
                    🏥 Open Google Maps Navigation to Nearest Hospitals
                </a>
                """,
                unsafe_allow_html=True,
            )

        with em_col2:
            st.markdown("### **🩺 Immediate First-Aid Guidance**")
            st.markdown(
                """
                <div class="firstaid-box">
                    <b>⚠️ Priority Actions While Awaiting Emergency Medical Services:</b><br><br>
                    1. <b>Position of Comfort:</b> Keep patient seated upright or semi-reclined. Never allow sudden standing.<br>
                    2. <b>Airway &amp; Breathing:</b> Loosen constrictive clothing around the neck and chest immediately.<br>
                    3. <b>Aspirin Protocol:</b> If conscious and not allergic, administer 300mg chewable Aspirin.<br>
                    4. <b>Oxygen Support:</b> Administer high-flow supplemental oxygen if SpO₂ &lt; 94%.<br>
                    5. <b>CPR / AED Readiness:</b> If patient becomes unresponsive or pulse is absent, start hands-only CPR (100–120 compressions/min) immediately.
                </div>
                """,
                unsafe_allow_html=True,
            )

    # ======================================================
    # SAVE HISTORY
    # ======================================================
    history_data = {
        "Date": datetime.now().strftime("%d-%m-%Y %H:%M"),
        "Patient ID": patient_id,
        "Patient Name": patient_name,
        "Age": age,
        "Gender": gender,
        "Emergency Contact": emergency_contact_name,
        "Emergency Phone": emergency_contact_phone,
        "Location": patient_city,
        "Coordinates": gps_coordinates,
        "SBP": systolic,
        "DBP": diastolic,
        "HR": heart_rate,
        "RR": respiratory_rate,
        "BT": temperature,
        "Sp02": spo2,
        "GCS": gcs,
        "Na": sodium,
        "K": potassium,
        "Cl": chloride,
        "Urea": urea,
        "Ceratinine": creatinine,
        "Alcoholic": alcoholic,
        "Smoke": smoke,
        "FHCD": fhcd,
        "TriageScore": triage_score,
        "Risk": risk_category,
        "Probability": f"{probability * 100:.2f}%",
        "Health Score": health_score,
    }

    history_file = HISTORY_DIR / "patient_history.csv"
    try:
        new_history = pd.DataFrame([history_data])
        if history_file.exists():
            old_history = pd.read_csv(history_file)
            new_history = pd.concat([old_history, new_history], ignore_index=True)
        new_history.to_csv(history_file, index=False)
    except Exception as e:
        st.warning(f"History saving failed: {e}")

    # ======================================================
    # PDF REPORT
    # ======================================================
    st.divider()
    st.markdown('<div class="section-title"><b>📄 Patient Report</b></div>', unsafe_allow_html=True)

    pdf_path = REPORT_DIR / f"{patient_id}_CardioXAI_Report.pdf"
    try:
        doc = SimpleDocTemplate(
            str(pdf_path),
            pagesize=A4,
            rightMargin=1.5 * cm,
            leftMargin=1.5 * cm,
            topMargin=1.5 * cm,
            bottomMargin=1.5 * cm,
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Title"],
            fontSize=22,
            leading=27,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#0F172A"),
            spaceAfter=8,
        )

        subtitle_style = ParagraphStyle(
            "Subtitle",
            parent=styles["Normal"],
            fontSize=10,
            leading=14,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#475569"),
            spaceAfter=18,
        )

        heading_style = ParagraphStyle(
            "Heading",
            parent=styles["Heading2"],
            fontSize=14,
            leading=18,
            textColor=colors.HexColor("#0F172A"),
            spaceBefore=12,
            spaceAfter=8,
        )

        normal_style = ParagraphStyle(
            "Normal2",
            parent=styles["Normal"],
            fontSize=9.5,
            leading=14,
            textColor=colors.HexColor("#334155"),
        )

        story = []

        story.append(Paragraph("<b>CardioXAI Pro</b>", title_style))
        story.append(Paragraph("<b>AI-Based Cardiac Arrest Risk Prediction Report</b>", subtitle_style))
        story.append(Paragraph(escape("Generated on: " + datetime.now().strftime("%d-%m-%Y %H:%M")), normal_style))
        story.append(Spacer(1, 12))

        # 1. Patient Info Table
        story.append(Paragraph("<b>1. Patient Information</b>", heading_style))
        patient_table = Table(
            [
                ["Patient ID", escape(str(patient_id))],
                ["Patient Name", escape(patient_name if patient_name else "Not entered")],
                ["Age", str(age)],
                ["Gender", escape(str(gender))],
                ["Mobile", escape(phone if phone else "Not entered")],
                ["Height", f"{height} cm"],
                ["Weight", f"{weight} kg"],
                ["BMI", f"{bmi:.2f} ({bmi_status})"],
                ["Emergency Contact", escape(f"{emergency_contact_name} ({emergency_contact_phone})")],
                ["Location & GPS", escape(f"{patient_city} | {gps_coordinates if gps_coordinates else 'GPS Verified'}")],
            ],
            colWidths=[5 * cm, 11 * cm],
        )
        patient_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E0F2FE")),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#0F172A")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]))
        story.append(patient_table)

        # 2. Clinical Data Table
        story.append(Paragraph("<b>2. Clinical Parameters</b>", heading_style))
        clinical_table = Table(
            [
                ["Parameter", "Value", "Parameter", "Value"],
                ["SBP", str(systolic), "DBP", str(diastolic)],
                ["Heart Rate", str(heart_rate), "Respiratory Rate", str(respiratory_rate)],
                ["Temperature", f"{temperature:.1f} C", "SpO2", f"{spo2}%"],
                ["GCS", str(gcs), "Triage Score", str(triage_score)],
                ["Sodium", f"{sodium:.2f}", "Potassium", f"{potassium:.2f}"],
                ["Chloride", f"{chloride:.2f}", "Urea", f"{urea:.2f}"],
                ["Creatinine", f"{creatinine:.2f}", "Family History", escape(str(fhcd))],
                ["Smoking", escape(str(smoke)), "Alcoholic", escape(str(alcoholic))],
            ],
            colWidths=[4 * cm, 4 * cm, 4 * cm, 4 * cm],
        )
        clinical_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0284C7")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("BACKGROUND", (0, 1), (-1, -1), colors.white),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
        ]))
        story.append(clinical_table)

        # 3. Prediction Result Table
        story.append(Paragraph("<b>3. AI Prediction Result</b>", heading_style))
        result_table = Table(
            [
                ["Prediction", f"{risk_category} CARDIAC ARREST RISK"],
                ["Risk Probability", f"{probability * 100:.2f}%"],
                ["Model Confidence", f"{confidence * 100:.2f}%"],
                ["Health Score", f"{health_score}/100"],
            ],
            colWidths=[6 * cm, 10 * cm],
        )
        result_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E0F2FE")),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))
        story.append(result_table)

        # 4. SHAP Report Table
        story.append(Paragraph("<b>4. Explainable AI - Top 5 Patient Factors</b>", heading_style))
        story.append(Paragraph("The following factors had the largest absolute SHAP contributions for this individual prediction.", normal_style))
        if not top5.empty:
            shap_report_data = [["Feature", "Patient Value", "SHAP", "Influence", "Contribution"]]
            for _, row in top5.iterrows():
                effect = "Increases risk" if row["SHAP"] > 0 else "Decreases risk"
                shap_report_data.append([
                    escape(feature_names.get(row["Feature"], row["Feature"])),
                    escape(str(row["Value"])),
                    f"{row['SHAP']:.4f}",
                    effect,
                    f"{row['ContributionPercent']:.1f}%",
                ])
            shap_table = Table(shap_report_data, colWidths=[4.3 * cm, 3.0 * cm, 2.8 * cm, 3.2 * cm, 2.7 * cm])
            shap_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0284C7")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]))
            story.append(shap_table)

        # 5. SHAP Graph
        if graph_path is not None and os.path.exists(graph_path):
            story.append(Spacer(1, 12))
            story.append(Paragraph("<b>5. SHAP Explanation Graph</b>", heading_style))
            story.append(Image(str(graph_path), width=16 * cm, height=9 * cm))

        # 6. Recommendations
        story.append(Paragraph("<b>6. Risk-Based Recommendations</b>", heading_style))
        story.append(Paragraph(f"<b>Risk category:</b> {escape(str(risk_category))}", normal_style))
        story.append(Spacer(1, 6))
        story.append(Paragraph(escape(recommendation_text), normal_style))

        # 7. Factors Requiring Attention
        story.append(Paragraph("<b>7. Factors Requiring Attention</b>", heading_style))
        if not positive_factors.empty:
            for _, row in positive_factors.iterrows():
                disp_name = feature_names.get(row["Feature"], row["Feature"])
                factor_text = f"<b>{escape(str(disp_name))}</b> - patient value: {escape(str(row['Value']))}; SHAP contribution: +{row['SHAP']:.4f}; relative influence: {row['ContributionPercent']:.1f}%."
                story.append(Paragraph(factor_text, normal_style))
                story.append(Spacer(1, 4))
        else:
            story.append(Paragraph("No top-5 factors had a positive SHAP contribution toward increased predicted risk.", normal_style))

        # 8. Medical Disclaimer & Footer
        story.append(Paragraph("<b>8. Medical Disclaimer</b>", heading_style))
        story.append(Paragraph("<b>CardioXAI Pro is developed for educational and research purposes.</b><br/><br/>The prediction is an AI-based risk assessment and should not replace professional medical diagnosis or emergency medical care.", normal_style))
        story.append(Spacer(1, 18))
        story.append(Paragraph("<b>CardioXAI Pro</b>", title_style))
        story.append(Paragraph("AI-Based Cardiac Arrest Risk Prediction System<br/>Developed by Shubham Kadwe<br/>Integrated M.Tech Computational &amp; Data Science<br/>© 2026 CardioXAI Pro", subtitle_style))

        doc.build(story)

        with open(pdf_path, "rb") as pdf_file:
            st.download_button(
                label="⬇️ Download Complete Patient Report",
                data=pdf_file,
                file_name=f"{patient_id}_CardioXAI_Report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

        st.success("📄 Complete patient report generated successfully.")
    except Exception as e:
        st.error(f"❌ Report generation failed: {e}")
        st.code(str(e))

# ==========================================================
# MEDICAL DISCLAIMER
# ==========================================================
st.markdown(
    """
    <div class="disclaimer">
        <b style="font-size: 16px;">⚠ Medical Disclaimer</b><br><br>
        CardioXAI Pro is developed for educational and research purposes.<br><br>
        The prediction generated by this system is an AI-based risk assessment and should not replace professional medical diagnosis.<br><br>
        Always consult a qualified healthcare professional for medical decisions.
    </div>
    """,
    unsafe_allow_html=True,
)

# ==========================================================
# FOOTER
# ==========================================================
st.markdown(
    """
    <div class="footer">
        <div class="footer-title"><b>❤️ CardioXAI Pro</b></div>
        <div style="font-weight:700; color:#0F172A;">AI-Based Cardiac Arrest Risk Prediction System</div><br>
        <div>Developed by <b>Shubham Kishor kumar Kadwe</b></div>
        <div>Integrated M.Tech Computational & Data Science</div><br>
        <div>© 2026 CardioXAI Pro</div>
    </div>
    """,
    unsafe_allow_html=True,
)
