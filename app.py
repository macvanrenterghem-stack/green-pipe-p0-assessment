"""
DoorDash Merchant Data Quality Assessment Application

Main Streamlit application entry point
"""
import streamlit as st
from pathlib import Path
import config

# Page configuration
st.set_page_config(
    page_title=config.APP_TITLE,
    page_icon=config.APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# DoorDash Custom Styling
st.markdown("""
<style>
    /* Import DoorDash-like fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* Global Styles */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }

    /* Main container background */
    .main {
        background-color: #FFFFFF;
    }

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #191919;
    }
    [data-testid="stSidebar"] .css-1d391kg, [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }
    [data-testid="stSidebar"] hr {
        border-color: #3D3D3D;
    }

    /* Headers */
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #191919;
        margin-bottom: 0.5rem;
        letter-spacing: -0.02em;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #6B6B6B;
        margin-bottom: 2rem;
        font-weight: 400;
    }

    h1, h2, h3 {
        font-weight: 700;
        color: #191919;
        letter-spacing: -0.02em;
    }

    /* DoorDash Red accent */
    .doordash-accent {
        color: #eb1700;
    }

    /* Buttons - Primary (DoorDash Red) */
    .stButton>button[kind="primary"],
    .stButton>button[data-baseweb="button"][kind="primary"] {
        background-color: #eb1700 !important;
        color: white !important;
        border: none !important;
        border-radius: 1000px !important;
        font-weight: 600 !important;
        padding: 0.75rem 1.5rem !important;
        transition: all 0.2s ease !important;
    }
    .stButton>button[kind="primary"]:hover {
        background-color: #d91400 !important;
        box-shadow: 0 4px 12px rgba(235, 23, 0, 0.3) !important;
        transform: translateY(-1px) !important;
    }
    .stButton>button[kind="primary"]:active {
        background-color: #b71000 !important;
        transform: scale(0.98) !important;
    }

    /* Buttons - Secondary */
    .stButton>button {
        background-color: #FFFFFF !important;
        color: #191919 !important;
        border: 2px solid #E8E8E8 !important;
        border-radius: 1000px !important;
        font-weight: 600 !important;
        padding: 0.75rem 1.5rem !important;
        transition: all 0.2s ease !important;
    }
    .stButton>button:hover {
        border-color: #eb1700 !important;
        color: #eb1700 !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1) !important;
    }

    /* Status Badges */
    .success-badge {
        background-color: #e6f4ea;
        color: #00832d;
        padding: 0.5rem 1.5rem;
        border-radius: 1000px;
        font-weight: 700;
        display: inline-block;
        font-size: 1.1rem;
    }
    .fail-badge {
        background-color: #fce8e6;
        color: #eb1700;
        padding: 0.5rem 1.5rem;
        border-radius: 1000px;
        font-weight: 700;
        display: inline-block;
        font-size: 1.1rem;
    }
    .warning-badge {
        background-color: #fef7e0;
        color: #d49400;
        padding: 0.5rem 1.5rem;
        border-radius: 1000px;
        font-weight: 700;
        display: inline-block;
        font-size: 1.1rem;
    }

    /* Metric cards */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #191919;
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.875rem;
        font-weight: 600;
        color: #6B6B6B;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* Info boxes */
    .stAlert {
        border-radius: 12px;
        border-left: 4px solid #eb1700;
        font-weight: 500;
    }

    /* Dataframes */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    }

    /* Expanders */
    .streamlit-expanderHeader {
        font-weight: 600;
        color: #191919;
        background-color: #F7F7F7;
        border-radius: 8px;
    }

    /* Progress indicators */
    .stProgress > div > div > div > div {
        background-color: #eb1700;
    }

    /* File uploader */
    [data-testid="stFileUploader"] {
        border: 2px dashed #E8E8E8;
        border-radius: 12px;
        padding: 2rem;
        background-color: #FAFAFA;
        transition: all 0.2s ease;
    }
    [data-testid="stFileUploader"]:hover {
        border-color: #eb1700;
        background-color: #FFF5F4;
    }

    /* Select boxes */
    .stSelectbox > div > div {
        border-radius: 8px;
        border-color: #E8E8E8;
    }

    /* Text inputs */
    .stTextInput > div > div > input {
        border-radius: 8px;
        border: 2px solid #E8E8E8;
        padding: 0.75rem;
        font-weight: 500;
    }
    .stTextInput > div > div > input:focus {
        border-color: #eb1700;
        box-shadow: 0 0 0 2px rgba(235, 23, 0, 0.1);
    }

    /* Cards */
    .metric-card {
        background-color: #FAFAFA;
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 1rem;
        border: 1px solid #E8E8E8;
    }

    /* Dividers */
    hr {
        border: none;
        border-top: 1px solid #E8E8E8;
        margin: 2rem 0;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application home page"""

    # Sidebar navigation
    st.sidebar.markdown(f"""
    <div style='text-align: center; padding: 1rem 0; margin-bottom: 1rem;'>
        <div style='font-size: 2.5rem; margin-bottom: 0.5rem;'>{config.APP_ICON}</div>
        <div style='font-weight: 700; font-size: 1.1rem; color: #FFFFFF;'>Green Pipeline</div>
        <div style='font-weight: 500; font-size: 0.9rem; color: #eb1700;'>Quality Assessment</div>
    </div>
    """, unsafe_allow_html=True)

    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    <div style='padding: 0.5rem 0;'>
        <p style='font-weight: 600; margin-bottom: 0.75rem; color: #FFFFFF;'>Quick Navigation</p>
        <ul style='list-style: none; padding: 0; color: #CCCCCC;'>
            <li style='margin-bottom: 0.5rem;'>📝 New Assessment</li>
            <li style='margin-bottom: 0.5rem;'>🗺️ Attribute Mapping</li>
            <li style='margin-bottom: 0.5rem;'>📚 Assessment History</li>
            <li style='margin-bottom: 0.5rem;'>📊 Manager Dashboard</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    st.sidebar.markdown("---")
    st.sidebar.caption(f"v{config.VERSION} • Built for DoorDash")

    # Main content
    st.markdown('<div class="main-header">Merchant Data Quality Assessment</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Automated quality checks for <span class="doordash-accent">DoorDash Green Pipeline</span> eligibility</div>', unsafe_allow_html=True)

    # Welcome section
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("### 👋 Welcome!")
        st.markdown("""
        This tool automates the manual process of assessing merchant catalog data quality.
        It evaluates merchant data against DoorDash standards and provides actionable feedback
        for improving data quality.

        **What you can do:**
        - ✅ Upload merchant catalog CSV files
        - ✅ Map merchant columns to Green Pipe attributes (P0/P1)
        - ✅ Run automated quality assessments
        - ✅ Download detailed Excel reports
        - ✅ Track assessment history
        """)

        st.markdown("### 🚀 Quick Start")
        st.markdown("""
        1. Click **"New Assessment"** in the navigation
        2. Enter merchant information
        3. Upload catalog CSV file
        4. Map columns to DoorDash fields
        5. Run assessment and review results
        """)

    with col2:
        st.info("""
        **For EPMs:**
        Run assessments for new merchants
        requesting Green Pipeline access.

        **For Managers:**
        View team metrics and
        assessment history on the
        Manager Dashboard.
        """)

    # Feature highlights
    st.markdown("---")
    st.markdown("### 🎯 What We Validate")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("#### 🔍 Required Fields (100%)")
        st.markdown("""
        - **MSID** - Unique product IDs
        - **Item Name** - Customer-facing names
        """)

    with col2:
        st.markdown("#### 📋 Required Fields (80%)")
        st.markdown("""
        - **UPC** - Product codes
        - **Brand** - Brand names
        - **Photos** - Product images
        - **Size & Units** - Measurements
        - **Categories** - Taxonomy
        """)

    with col3:
        st.markdown("#### ⚠️ Critical Checks")
        st.markdown("""
        - **Age-Restricted Items** - Alcohol/CBD marking
        - **Prohibited Items** - Restricted categories
        - **Vertical-Specific** - Product Groups, Variants
        """)

    # Help section
    st.markdown("---")
    st.markdown("### 📚 Resources")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        **Validation Rules:**
        - Based on the DoorDash Assessment Excel template
        - Tailored to merchant integration type and vertical
        - Provides specific, actionable feedback
        """)

    with col2:
        st.markdown("""
        **Need Help?**
        - Check the assessment example in `GP Asessments` folder
        - Review the README.md file
        - Contact your Green Pipeline manager
        """)

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; padding: 2rem 0 1rem 0; color: #6B6B6B;'>
        <p style='font-weight: 600; margin-bottom: 0.5rem;'>Built for DoorDash Green Pipeline Team</p>
        <p style='font-size: 0.875rem;'>Powered by Streamlit • <span style='color: #eb1700;'>❤️</span> Made with Claude Code</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
