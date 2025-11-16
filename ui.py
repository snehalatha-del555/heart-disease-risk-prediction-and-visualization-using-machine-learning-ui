import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from io import StringIO, BytesIO
from datetime import datetime

# -------------------------
# Page config & simple CSS
# -------------------------
st.set_page_config(page_title="HealthGuard AI", layout="wide", page_icon="🫀")
CSS = """
<style>
.block-container { padding: 1rem 2rem; max-width:1400px; }
h1 { font-family: Inter, sans-serif; }
.card {
  background: #ffffff;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 6px 18px rgba(20,30,60,0.08);
  margin-bottom: 12px;
}
.header-hero {
  background: linear-gradient(90deg, #f0f7ff 0%, #ffffff 100%);
  border-radius: 12px;
  padding: 24px;
}
.small-muted { color: #6b7280; font-size: 0.95rem; }
.kpi { font-size: 1.5rem; font-weight:700; color:#0b5ed7; }
.footer { color:#6b7280; font-size:0.9rem; text-align:center; padding-top:12px; }
@media (max-width: 600px) {
  .block-container { padding: 0.6rem; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# -------------------------
# Sidebar / Navigation
# -------------------------
with st.sidebar:
    st.markdown("## 🩺 HealthGuard AI")
    page = st.radio("Navigate to", ("Home", "Patient View", "Doctor View"), index=0)
    st.markdown("---")
    st.markdown("*Quick actions*")
    if st.button("New patient demo"):
        st.session_state['demo_fill'] = True
    st.markdown(" ")
# ensure demo flag exists
if 'demo_fill' not in st.session_state:
    st.session_state['demo_fill'] = False

# -------------------------
# Helpers
# -------------------------
def simulate_prediction(inputs: dict):
    """Return a simulated risk label & probability (UI placeholder)."""
    # simple scoring (demo only)
    score = (inputs['age']/100)*0.3 + (inputs['blood_pressure']/200)*0.3 + (inputs['cholesterol']/300)*0.2 + (inputs['st_depression']/6)*0.2
    prob = min(max(score, 0.03), 0.98)
    label = "High" if prob > 0.6 else ("Moderate" if prob > 0.35 else "Low")
    return label, prob

def download_txt_report(patient_info, label, prob):
    txt = StringIO()
    txt.write("HealthGuard AI — Patient Risk Report\n")
    txt.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
    for k,v in patient_info.items():
        txt.write(f"{k}: {v}\n")
    txt.write("\nPrediction:\n")
    txt.write(f"Risk level: {label}\nProbability (simulated): {prob*100:.2f}%\n\n")
    txt.write("Disclaimer: This is a front-end demo for presentation only.\n")
    return txt.getvalue().encode('utf-8')

# -------------------------
# HOME PAGE
# -------------------------
if page == "Home":
    st.markdown('<div class="header-hero card">', unsafe_allow_html=True)
    st.markdown("### 🫀 HealthGuard AI")
    st.markdown("Welcome")
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("### Overview")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="small-muted">Total Patients (demo)</div>', unsafe_allow_html=True)
        st.markdown('<div class="kpi">320</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="small-muted">Average Risk</div>', unsafe_allow_html=True)
        st.markdown('<div class="kpi">42%</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="small-muted">Avg Age</div>', unsafe_allow_html=True)
        st.markdown('<div class="kpi">52 yrs</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("### Dashboard Previews")
    left, right = st.columns([2,1])
    # risk distribution pie
    with left:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        df = pd.DataFrame({"Risk":["Low","Moderate","High"], "Count":[160, 110, 50]})
        fig = px.pie(df, names='Risk', values='Count', hole=.4,
                     color_discrete_map={"Low":"#10B981","Moderate":"#F59E0B","High":"#EF4444"})
        fig.update_layout(margin=dict(t=25,b=10,l=10,r=10))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    with right:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("### Sample Age Groups")
        df2 = pd.DataFrame({"AgeGroup":["20-30","31-40","41-50","51-60","61+"],"Patients":[30,60,80,100,50]})
        fig2 = px.bar(df2, x='AgeGroup', y='Patients', color='Patients', color_continuous_scale='Blues')
        fig2.update_layout(margin=dict(t=10,b=10,l=10,r=10), height=300)
        st.plotly_chart(fig2, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")

# -------------------------
# PATIENT VIEW
# -------------------------
elif page == "Patient View":
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.header("Patient View — Clinical Input & ECG Upload")
    st.markdown("</div>", unsafe_allow_html=True)

    # form layout
    with st.form("patient_form", clear_on_submit=False):
        colA, colB, colC = st.columns([1,1,1])
        with colA:
            age = st.number_input("Age (years)", min_value=18, max_value=100, value=45)
            blood_pressure = st.number_input("Resting Blood Pressure (mmHg)", min_value=60, max_value=240, value=130)
        with colB:
            cholesterol = st.number_input("Cholesterol (mg/dl)", min_value=100, max_value=500, value=240)
            blood_sugar_flag = st.selectbox("Fasting blood sugar > 120 mg/dl", options=["No","Yes"])
        with colC:
            st_depression = st.slider("ST Depression (mm)", 0.0, 6.0, 1.5, 0.1)
            role = st.selectbox("Role (for display)", ["Patient","Self-test","Demo"])

        st.markdown("### ECG Upload (CSV: Time,Amplitude or image)")
        ecg_file = st.file_uploader("Upload ECG (csv/png/jpg)", type=["csv","png","jpg","jpeg"])
        st.markdown("Tip: Upload a CSV with two columns (time, amplitude) to see waveform.")

        submit = st.form_submit_button("Predict Risk")

    # allow demo auto-fill
    if st.session_state.get('demo_fill', False):
        age = 54; blood_pressure = 150; cholesterol = 280; blood_sugar_flag = "Yes"; st_depression = 2.8
        st.session_state['demo_fill'] = False
        st.success("Demo values filled — press Predict Risk")

    # when user submits - simulate prediction
    if submit:
        inputs = {"age": age, "blood_pressure": blood_pressure, "cholesterol": cholesterol, "st_depression": st_depression}
        label, prob = simulate_prediction(inputs)
        # top quick cards
        c1, c2, c3 = st.columns(3)
        c1.metric("Predicted Risk", label)
        c2.metric("Probability", f"{prob*100:.1f}%")
        c3.metric("Used Role", role)

        st.markdown("---")
        # gauge
        figg = go.Figure(go.Indicator(mode="gauge+number", value=prob*100,
                                      gauge={'axis': {'range': [0,100]},
                                             'bar': {'color': '#EF4444' if prob>0.6 else '#10B981'}}))
        figg.update_layout(height=260, margin=dict(t=10,b=10))
        st.plotly_chart(figg, use_container_width=True)

        # lifestyle tips
        st.markdown("### Lifestyle Recommendations")
        if label == "Low":
            st.success("Low risk — maintain healthy lifestyle: balanced diet, 150 min exercise/week.")
        elif label == "Moderate":
            st.warning("Moderate risk — reduce salt & sugar, increase cardio, monitor BP.")
        else:
            st.error("High risk — consult a doctor. Avoid smoking, follow prescribed medication.")

        # ECG visualization
        if ecg_file is not None:
            ext = ecg_file.name.split('.')[-1].lower()
            if ext == "csv":
                try:
                    df_ecg = pd.read_csv(ecg_file)
                    if df_ecg.shape[1] >= 2:
                        xcol, ycol = df_ecg.columns[:2]
                        fig_ecg = px.line(df_ecg, x=xcol, y=ycol, title="Uploaded ECG waveform")
                        fig_ecg.update_layout(height=300)
                        st.plotly_chart(fig_ecg, use_container_width=True)
                    else:
                        st.warning("CSV must have at least two columns: time, amplitude")
                except Exception as e:
                    st.error(f"Could not read CSV: {e}")
            else:
                st.image(ecg_file, caption="Uploaded ECG image", use_container_width=True)
        else:
            st.info("No ECG uploaded — optional for better demo.")

        # download report
        report_bytes = download_txt_report(
            {"Age": age, "BP": blood_pressure, "Cholesterol": cholesterol, "ST_Dep": st_depression},
            label, prob
        )
        st.download_button("Download report (TXT)", data=report_bytes, file_name="health_report.txt", mime="text/plain")

# -------------------------
# DOCTOR VIEW
# -------------------------
elif page == "Doctor View":
    st.header("Doctor View — Analytics & ECG Comparison")
    st.markdown("Use this screen to review ECG, feature importance, and sample patients.")

    left, right = st.columns([2,1])

    with left:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("ECG Comparison / Upload")
        ecg_file_doc = st.file_uploader("Upload ECG for Doctor analysis (csv or image)", key="doc_ecg", type=["csv","png","jpg","jpeg"])
        if ecg_file_doc is not None:
            ext = ecg_file_doc.name.split('.')[-1].lower()
            if ext == "csv":
                try:
                    df_ecg2 = pd.read_csv(ecg_file_doc)
                    if df_ecg2.shape[1] >= 2:
                        xcol, ycol = df_ecg2.columns[:2]
                        fig = px.line(df_ecg2, x=xcol, y=ycol, title="ECG Trace (Doctor view)")
                        fig.update_layout(height=360)
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.warning("CSV must have at least two columns.")
                except Exception as e:
                    st.error("Could not parse CSV: " + str(e))
            else:
                st.image(ecg_file_doc, caption="Uploaded ECG image (Doctor)", use_container_width=True)
        else:
            st.info("Upload an ECG to visualize it here.")

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Feature Importance (Demo)")
        features = ["age","blood_pressure","cholesterol","blood_sugar","st_depression"]
        importances = np.array([0.28,0.33,0.18,0.07,0.14])
        fig_imp = px.bar(x=features, y=importances, labels={'x':'Feature','y':'Importance'}, title="Feature Importances (demo)")
        fig_imp.update_layout(yaxis=dict(range=[0,0.6]), height=320)
        st.plotly_chart(fig_imp, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Patients (sample)")
        sample = pd.DataFrame({
            "PatientID":[1001,1002,1003,1004,1005],
            "Age":[45,56,38,62,50],
            "BP":[120,150,110,160,140],
            "Chol":[200,280,190,300,240],
            "Risk":["Low","High","Low","High","Moderate"]
        })
        st.dataframe(sample, use_container_width=True, height=300)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Model Validation (demo)")
        cm = np.array([[30,5],[6,9]])
        fig_cm = px.imshow(cm, text_auto=True, labels=dict(x="Predicted", y="Actual"), title="Confusion Matrix (demo)")
        st.plotly_chart(fig_cm, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

