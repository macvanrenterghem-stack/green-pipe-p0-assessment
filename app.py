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

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF3008;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .success-badge {
        background-color: #d4edda;
        color: #155724;
        padding: 0.5rem 1rem;
        border-radius: 0.25rem;
        font-weight: bold;
        display: inline-block;
    }
    .fail-badge {
        background-color: #f8d7da;
        color: #721c24;
        padding: 0.5rem 1rem;
        border-radius: 0.25rem;
        font-weight: bold;
        display: inline-block;
    }
    .warning-badge {
        background-color: #fff3cd;
        color: #856404;
        padding: 0.5rem 1rem;
        border-radius: 0.25rem;
        font-weight: bold;
        display: inline-block;
    }
    .stButton>button {
        background-color: #FF3008;
        color: white;
    }
    .stButton>button:hover {
        background-color: #E02900;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application home page"""

    # Sidebar navigation
    st.sidebar.title(f"{config.APP_ICON} Navigation")
    st.sidebar.markdown("---")
    st.sidebar.info(
        "**Welcome to the DoorDash Merchant Data Quality Assessment Tool!**\n\n"
        "Use the navigation above to:\n"
        "- **New Assessment**: Evaluate merchant data\n"
        "- **Assessment History**: View past assessments\n"
        "- **Manager Dashboard**: See team metrics"
    )

    st.sidebar.markdown("---")
    st.sidebar.caption(f"Version {config.VERSION}")

    # Main content
    st.markdown('<div class="main-header">🏪 Merchant Data Quality Assessment</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Automated quality checks for DoorDash Green Pipeline eligibility</div>', unsafe_allow_html=True)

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
        - ✅ Map merchant columns to DoorDash fields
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
    st.caption("Built for DoorDash Green Pipeline Team • Powered by Streamlit")


if __name__ == "__main__":
    main()
