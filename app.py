"""
DoorDash Green Pipeline Assessment Tool — Home
"""
import streamlit as st
import config

st.set_page_config(
    page_title="Green Pipe Assessment",
    page_icon="🚦",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

#MainMenu, footer, header { visibility: hidden; }

[data-testid="stSidebar"] { background-color: #1a1a1a; }
[data-testid="stSidebar"] * { color: #ffffff !important; }

.hero-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    padding: 4rem 2rem 2rem 2rem;
}
.hero-logo {
    font-size: 3rem;
    margin-bottom: 1rem;
}
.hero-eyebrow {
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #eb1700;
    margin-bottom: 0.6rem;
}
.hero-title {
    font-size: 2.4rem;
    font-weight: 700;
    color: #191919;
    letter-spacing: -0.03em;
    line-height: 1.15;
    margin-bottom: 1rem;
}
.hero-subtitle {
    font-size: 1.05rem;
    color: #666666;
    max-width: 480px;
    line-height: 1.6;
    margin-bottom: 2.5rem;
}

.stButton > button[kind="primary"] {
    background-color: #eb1700 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 1000px !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    padding: 0.75rem 2.5rem !important;
    transition: background-color 0.15s ease, box-shadow 0.15s ease !important;
}
.stButton > button[kind="primary"]:hover {
    background-color: #c91200 !important;
    box-shadow: 0 4px 16px rgba(235,23,0,0.35) !important;
}

.divider {
    border: none;
    border-top: 1.5px solid #ebebeb;
    margin: 2.5rem auto;
    max-width: 520px;
}

.steps-wrap {
    display: flex;
    justify-content: center;
    gap: 2rem;
    flex-wrap: wrap;
    max-width: 560px;
    margin: 0 auto 2rem auto;
}
.step-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.4rem;
    width: 90px;
}
.step-icon {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: #fce8e6;
    color: #eb1700;
    font-size: 1.1rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
}
.step-label {
    font-size: 0.75rem;
    font-weight: 600;
    color: #444;
    text-align: center;
    line-height: 1.3;
}

.footer {
    text-align: center;
    padding: 2rem 0 1rem 0;
    color: #aaaaaa;
    font-size: 0.8rem;
}
</style>
""", unsafe_allow_html=True)


def main():
    # Hero
    st.markdown("""
    <div class="hero-wrap">
        <div class="hero-logo">🚦</div>
        <div class="hero-eyebrow">DoorDash · Green Pipeline</div>
        <div class="hero-title">Merchant Data<br>Quality Assessment</div>
        <div class="hero-subtitle">
            Upload a merchant's catalog, map their columns to DoorDash attributes,
            and get a full quality report in minutes.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # CTA button — centered
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("Start Assessment →", type="primary", use_container_width=True):
            st.switch_page("pages/1_New_Assessment.py")

    # Divider + steps
    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    st.markdown("""
    <div class="steps-wrap">
        <div class="step-item">
            <div class="step-icon">1</div>
            <div class="step-label">Upload catalog CSV</div>
        </div>
        <div class="step-item">
            <div class="step-icon">2</div>
            <div class="step-label">Map attributes</div>
        </div>
        <div class="step-item">
            <div class="step-icon">3</div>
            <div class="step-label">Coverage check</div>
        </div>
        <div class="step-item">
            <div class="step-icon">4</div>
            <div class="step-label">Item name quality</div>
        </div>
        <div class="step-item">
            <div class="step-icon">5</div>
            <div class="step-label">Duplicate detection</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Footer
    st.markdown("""
    <div class="footer">
        Built for the DoorDash Green Pipeline team
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
