import streamlit as st
import pickle
import pandas as pd

# ---------------------------------------------------------
# 1. PAGE SETUP & CUSTOM COLORFUL THEME
# ---------------------------------------------------------
st.set_page_config(
    page_title="Loan Equity App - BUS 458 Final",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for colorful gradients, cards, and buttons
st.markdown("""
<style>
    .main-banner {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #ff758c 100%);
        padding: 2rem;
        border-radius: 16px;
        color: white;
        text-align: center;
        box-shadow: 0 8px 20px rgba(118, 75, 162, 0.25);
        margin-bottom: 1.5rem;
    }
    .main-banner h1 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: 800;
    }
    .main-banner p {
        margin: 0.5rem 0 0 0;
        font-size: 1.1rem;
        opacity: 0.95;
    }
    div.stButton > button:first-child {
        background: linear-gradient(90deg, #00c6ff 0%, #0072ff 100%);
        color: white;
        font-size: 1.2rem;
        font-weight: 700;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 2rem;
        width: 100%;
        box-shadow: 0 4px 14px rgba(0, 114, 255, 0.35);
        transition: transform 0.2s ease;
    }
    div.stButton > button:first-child:hover {
        transform: scale(1.01);
        color: #ffffff;
    }
    .approved-box {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
        padding: 1.8rem;
        border-radius: 16px;
        text-align: center;
        font-size: 1.4rem;
        font-weight: bold;
        box-shadow: 0 6px 18px rgba(56, 239, 125, 0.3);
        margin-top: 1rem;
    }
    .denied-box {
        background: linear-gradient(135deg, #ff416c 0%, #ff4b2b 100%);
        color: white;
        padding: 1.8rem;
        border-radius: 16px;
        text-align: center;
        font-size: 1.4rem;
        font-weight: bold;
        box-shadow: 0 6px 18px rgba(255, 75, 43, 0.3);
        margin-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Load the trained DecisionTreeClassifier
MODEL_PATH = "final_model.pkl"

@st.cache_resource
def load_model(path):
    with open(path, "rb") as file:
        return pickle.load(file)

model = load_model(MODEL_PATH)

# ---------------------------------------------------------
# 2. HEADER BANNER
# ---------------------------------------------------------
st.markdown("""
<div class="main-banner">
    <h1>✨ Loan Equity App - BUS 458 Final ✨</h1>
    <p>Interactive Loan Eligibility App</p>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 3. SINGLE-PAGE UNIFIED INPUT LAYOUT (3 COLUMNS)
# ---------------------------------------------------------
st.subheader("📋 Applicant Profile & Loan Details")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("#### 💰 Loan & Income")
    requested_loan = st.number_input(
        "💵 Requested Loan Amount ($)",
        min_value=500,
        max_value=500000,
        value=25000,
        step=500
    )
    monthly_income = st.number_input(
        "📈 Monthly Gross Income ($)",
        min_value=500.0,
        max_value=200000.0,
        value=6500.0,
        step=250.0
    )
    monthly_housing = st.number_input(
        "🏠 Monthly Housing Payment ($)",
        min_value=0.0,
        max_value=50000.0,
        value=1500.0,
        step=100.0
    )

with col2:
    st.markdown("#### 🌟 Credit History")
    fico_score = st.slider(
        "📊 FICO Credit Score",
        min_value=300,
        max_value=850,
        value=710,
        step=5
    )
    bankrupt_choice = st.radio(
        "⚠️ Prior Bankruptcy or Foreclosure?",
        options=["No ✅", "Yes 🚨"],
        horizontal=True
    )
    ever_bankrupt = 1 if "Yes" in bankrupt_choice else 0

with col3:
    st.markdown("#### 🏦 Purpose, Sector & Lender")
    reason_map = {
        "💳 Credit Card Refinancing": "Reason_credit_card_refinancing",
        "🔄 Debt Consolidation": "Reason_debt_conslidation",
        "🔨 Home Improvement": "Reason_home_improvement",
        "🛍️ Major Purchase": "Reason_major_purchase",
        "✨ Other Purpose": "Reason_other"
    }
    selected_reason_label = st.selectbox("🎯 Loan Purpose", list(reason_map.keys()))

    sector_map = {
        "📡 Communication Services": "Employment_Sector_communication_services",
        "🎭 Consumer Discretionary": "Employment_Sector_consumer_discretionary",
        "🛒 Consumer Staples": "Employment_Sector_consumer_staples",
        "⚡ Energy": "Employment_Sector_energy",
        "🏦 Financials": "Employment_Sector_financials",
        "🏥 Health Care": "Employment_Sector_health_care",
        "🏗️ Industrials": "Employment_Sector_industrials",
        "💻 Information Technology": "Employment_Sector_information_technology",
        "⛏️ Materials": "Employment_Sector_materials",
        "🏘️ Real Estate": "Employment_Sector_real_estate",
        "💡 Utilities": "Employment_Sector_utilities",
        "🌐 Other / Unlisted Sector": None
    }
    selected_sector_label = st.selectbox("🏭 Employment Sector", list(sector_map.keys()))

    lender_choice = st.selectbox(
        "🏛️ Evaluating Lender",
        ["Lender A (Baseline)", "Lender B", "Lender C"]
    )

# ---------------------------------------------------------
# 4. FEATURE ALIGNMENT
# ---------------------------------------------------------
feature_dict = {
    "Requested_Loan_Amount": requested_loan,
    "FICO_score": fico_score,
    "Monthly_Gross_Income": monthly_income,
    "Monthly_Housing_Payment": monthly_housing,
    "Ever_Bankrupt_or_Foreclose": ever_bankrupt,
    "Reason_credit_card_refinancing": 0,
    "Reason_debt_conslidation": 0,
    "Reason_home_improvement": 0,
    "Reason_major_purchase": 0,
    "Reason_other": 0,
    "Employment_Sector_communication_services": 0,
    "Employment_Sector_consumer_discretionary": 0,
    "Employment_Sector_consumer_staples": 0,
    "Employment_Sector_energy": 0,
    "Employment_Sector_financials": 0,
    "Employment_Sector_health_care": 0,
    "Employment_Sector_industrials": 0,
    "Employment_Sector_information_technology": 0,
    "Employment_Sector_materials": 0,
    "Employment_Sector_real_estate": 0,
    "Employment_Sector_utilities": 0,
    "Lender_B": 1 if lender_choice == "Lender B" else 0,
    "Lender_C": 1 if lender_choice == "Lender C" else 0,
}

feature_dict[reason_map[selected_reason_label]] = 1
if sector_map[selected_sector_label] is not None:
    feature_dict[sector_map[selected_sector_label]] = 1

input_df = pd.DataFrame([feature_dict])

if hasattr(model, "feature_names_in_"):
    input_df = input_df[model.feature_names_in_]

# ---------------------------------------------------------
# 5. FINAL UNDERWRITING DECISION
# ---------------------------------------------------------
st.markdown("---")
if st.button("🔮 Evaluate Loan Application"):
    prediction = model.predict(input_df)[0]
    probabilities = model.predict_proba(input_df)[0]

    if prediction == 1:
        st.balloons()
        st.markdown(f"""
        <div class="approved-box">
            🎉 APPLICATION APPROVED! 🎉<br>
            <span style="font-size: 1rem; font-weight: 400;">
                Model Confidence: {probabilities[1]*100:.1f}%
            </span>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="denied-box">
            🚫 APPLICATION DENIED 🚫<br>
            <span style="font-size: 1rem; font-weight: 400;">
                Risk Threshold Exceeded (Confidence: {probabilities[0]*100:.1f}%) 📉
            </span>
        </div>
        """, unsafe_allow_html=True)
