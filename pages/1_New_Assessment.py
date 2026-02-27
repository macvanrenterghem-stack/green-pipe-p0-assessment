"""
New Assessment Page - Main workflow for running merchant data quality assessments
Integrated with P0/P1 Attribute Mapping
"""
import streamlit as st
import pandas as pd
from datetime import datetime
import uuid
from pathlib import Path
import json

from core.csv_processor import CSVProcessor
from core.database import AssessmentDatabase
from core.models import (
    Assessment, AssessmentConfig, IntegrationType,
    ValidationStatus, OverallResult
)
from utils.attribute_loader import AttributeLoader
import config

# Page configuration
st.set_page_config(
    page_title="New Assessment",
    page_icon="📝",
    layout="wide"
)

# Apply DoorDash styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }

    [data-testid="stSidebar"] {
        background-color: #191919;
    }

    h1, h2, h3 {
        font-weight: 700;
        color: #191919;
        letter-spacing: -0.02em;
    }

    .stButton>button[kind="primary"] {
        background-color: #eb1700 !important;
        color: white !important;
        border: none !important;
        border-radius: 1000px !important;
        font-weight: 600 !important;
        padding: 0.75rem 1.5rem !important;
    }
    .stButton>button[kind="primary"]:hover {
        background-color: #d91400 !important;
        box-shadow: 0 4px 12px rgba(235, 23, 0, 0.3) !important;
    }

    .p0-badge {
        background-color: #eb1700;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 1000px;
        font-weight: 600;
        font-size: 0.75rem;
        display: inline-block;
        margin-left: 0.5rem;
    }

    .warning-box {
        background-color: #fef7e0;
        border-left: 4px solid #d49400;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }

    .success-box {
        background-color: #e6f4ea;
        border-left: 4px solid #00832d;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }

    .attribute-card {
        background-color: #FAFAFA;
        border: 2px solid #E8E8E8;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize database
db = AssessmentDatabase()

# Load attribute SOT
SOT_PATH = Path(__file__).parent.parent / "data" / "Green Pipe Attribute SOT.xlsx"
try:
    loader = AttributeLoader(str(SOT_PATH))
except FileNotFoundError:
    st.error(f"⚠️ Green Pipe Attribute SOT.xlsx not found at: {SOT_PATH}")
    st.info("Please ensure the Excel file is in the 'data' folder.")
    st.stop()

# Initialize session state
if 'step' not in st.session_state:
    st.session_state.step = 1
if 'merchant_data' not in st.session_state:
    st.session_state.merchant_data = None
if 'uploaded_df' not in st.session_state:
    st.session_state.uploaded_df = None
if 'selected_category' not in st.session_state:
    st.session_state.selected_category = None
if 'p0_mappings' not in st.session_state:
    st.session_state.p0_mappings = {}
if 'assessment_results' not in st.session_state:
    st.session_state.assessment_results = None


def reset_assessment():
    """Reset the assessment workflow"""
    for key in ['step', 'merchant_data', 'uploaded_df', 'selected_category',
                'p0_mappings', 'assessment_results']:
        if key in st.session_state:
            st.session_state[key] = 1 if key == 'step' else (None if key != 'p0_mappings' else {})


def main():
    st.title("📝 New Assessment")
    st.markdown("P0 Attribute Coverage Assessment for Green Pipeline")

    # Progress indicator
    progress_labels = [
        "Merchant Info",
        "Upload File",
        "Select Category",
        "Map P0 Attributes",
        "View Results"
    ]
    current_step = st.session_state.step
    cols = st.columns(5)
    for idx, (col, label) in enumerate(zip(cols, progress_labels), 1):
        with col:
            if idx < current_step:
                st.success(f"✅ {label}")
            elif idx == current_step:
                st.info(f"▶️ {label}")
            else:
                st.text(f"⚪ {label}")

    st.markdown("---")

    # Render current step
    if current_step == 1:
        render_step_1_merchant_info()
    elif current_step == 2:
        render_step_2_upload_file()
    elif current_step == 3:
        render_step_3_select_category()
    elif current_step == 4:
        render_step_4_map_p0_attributes()
    elif current_step == 5:
        render_step_5_view_results()


def render_step_1_merchant_info():
    """Step 1: Collect merchant information"""
    st.header("Step 1: Merchant Information")

    with st.form("merchant_info_form"):
        col1, col2 = st.columns(2)

        with col1:
            merchant_name = st.text_input(
                "Merchant Name *",
                help="Name of the merchant/brand"
            )
            merchant_id = st.text_input(
                "Merchant ID (optional)",
                help="Internal merchant ID if available"
            )

        with col2:
            epm_name = st.text_input(
                "Your Name (EPM) *",
                help="Your name for tracking purposes"
            )
            epm_email = st.text_input(
                "Your Email *",
                help="Your email address"
            )

        submitted = st.form_submit_button("Continue to Upload ➡️", use_container_width=True)

        if submitted:
            # Validate inputs
            errors = []
            if not merchant_name:
                errors.append("Merchant Name is required")
            if not epm_name:
                errors.append("EPM Name is required")
            if not epm_email:
                errors.append("EPM Email is required")
            elif "@" not in epm_email:
                errors.append("Invalid email address")

            if errors:
                for error in errors:
                    st.error(error)
            else:
                # Store merchant data in session state
                st.session_state.merchant_data = {
                    "merchant_name": merchant_name,
                    "merchant_id": merchant_id if merchant_id else None,
                    "epm_name": epm_name,
                    "epm_email": epm_email
                }
                st.session_state.step = 2
                st.rerun()


def render_step_2_upload_file():
    """Step 2: Upload CSV file"""
    st.header("Step 2: Upload Merchant Catalog")

    # Show merchant info
    with st.expander("📋 Merchant Information", expanded=False):
        merchant_data = st.session_state.merchant_data
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Merchant:** {merchant_data['merchant_name']}")
        with col2:
            st.write(f"**EPM:** {merchant_data['epm_name']}")

    st.markdown("---")

    # File upload
    uploaded_file = st.file_uploader(
        "Upload Merchant Catalog CSV",
        type=['csv'],
        help="Upload the merchant's product catalog in CSV format"
    )

    if uploaded_file is not None:
        try:
            # Read CSV
            with st.spinner("Reading CSV file..."):
                df = CSVProcessor.read_csv_from_upload(uploaded_file)

            # Show file statistics
            stats = CSVProcessor.get_basic_stats(df)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total SKUs", stats['total_rows'])
            with col2:
                st.metric("Total Columns", stats['total_columns'])
            with col3:
                st.metric("File Size", f"{stats['memory_usage_mb']:.2f} MB")

            # Show preview
            st.markdown("### 📊 Data Preview (First 10 Rows)")
            preview_df = CSVProcessor.get_preview(df, max_rows=10)
            st.dataframe(preview_df, use_container_width=True)

            # Show columns
            with st.expander("📝 All Columns", expanded=False):
                cols = CSVProcessor.get_column_names(df)
                st.write(f"Found {len(cols)} columns:")
                for i, col in enumerate(cols, 1):
                    st.text(f"{i}. {col}")

            # Action buttons
            col1, col2 = st.columns([1, 4])
            with col1:
                if st.button("⬅️ Back", use_container_width=True):
                    st.session_state.step = 1
                    st.rerun()
            with col2:
                if st.button("Continue to Category Selection ➡️", use_container_width=True, type="primary"):
                    # Store uploaded data
                    st.session_state.uploaded_df = df
                    st.session_state.upload_filename = uploaded_file.name
                    st.session_state.step = 3
                    st.rerun()

        except Exception as e:
            st.error(f"Error reading CSV file: {str(e)}")
            st.info("Please ensure the file is a valid CSV format with proper encoding (UTF-8)")


def render_step_3_select_category():
    """Step 3: Select product category"""
    st.header("Step 3: Select Product Category")

    st.markdown("""
    Select the category that best matches this merchant's products.
    This determines which P0 (required) attributes will be validated.
    """)

    categories = loader.get_categories()
    category_options = sorted(categories) + ["Other / New Category"]

    selected = st.selectbox(
        "Choose the category",
        options=category_options,
        index=None,
        placeholder="Select a category..."
    )

    if selected == "Other / New Category":
        st.warning("⚠️ Custom category selected. You will need to manually specify P0 attributes.")
        custom_category = st.text_input("Enter custom category name:")
        if custom_category:
            st.session_state.selected_category = custom_category
    elif selected:
        st.session_state.selected_category = selected

        # Show P0 attributes preview
        with st.expander(f"ℹ️ P0 Attributes for {selected}", expanded=True):
            p0_attrs = loader.get_p0_attributes(selected)
            st.markdown(f"**{len(p0_attrs)} Required P0 Attributes:**")
            st.markdown("These attributes are required for the pipeline to build successfully.")
            st.markdown("")
            for attr in p0_attrs:
                st.markdown(f"- `{attr}`")

    # Navigation
    st.markdown("---")
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("⬅️ Back", use_container_width=True):
            st.session_state.step = 2
            st.rerun()
    with col2:
        if st.session_state.selected_category:
            if st.button("Next: Map P0 Attributes ➡️", use_container_width=True, type="primary"):
                st.session_state.step = 4
                st.rerun()


def render_step_4_map_p0_attributes():
    """Step 4: Map P0 attributes to merchant columns"""
    st.header(f"Step 4: Map P0 Attributes for {st.session_state.selected_category}")

    st.markdown("""
    <div class="warning-box">
        <strong>⚠️ CRITICAL:</strong> P0 attributes are <strong>REQUIRED</strong> for the pipeline to build.
        <br>Unmapped or poorly covered P0 attributes will cause pipeline failure.
    </div>
    """, unsafe_allow_html=True)

    # Get P0 attributes and merchant columns
    p0_attrs = loader.get_p0_attributes(st.session_state.selected_category)
    df = st.session_state.uploaded_df
    merchant_columns = ['[Do Not Map]'] + CSVProcessor.get_column_names(df)

    st.markdown(f"### {len(p0_attrs)} Required P0 Attributes")

    # Create mapping interface
    unmapped_count = 0

    for attr in p0_attrs:
        details = loader.get_attribute_details(attr)

        st.markdown(f'<div class="attribute-card">', unsafe_allow_html=True)
        col1, col2 = st.columns([3, 2])

        with col1:
            st.markdown(f"**{details['catalog_name']}** <span class='p0-badge'>P0 - REQUIRED</span>", unsafe_allow_html=True)
            if details['definition'] != 'No definition available':
                st.caption(details['definition'][:200] + ('...' if len(details['definition']) > 200 else ''))
            st.caption(f"Data Type: **{details['data_type']}**")

        with col2:
            current_mapping = st.session_state.p0_mappings.get(attr, '[Do Not Map]')
            selected_col = st.selectbox(
                "Map to merchant column:",
                options=merchant_columns,
                index=merchant_columns.index(current_mapping) if current_mapping in merchant_columns else 0,
                key=f"p0_{attr}",
                label_visibility="collapsed"
            )
            st.session_state.p0_mappings[attr] = selected_col

            # Show sample values
            if selected_col != '[Do Not Map]' and selected_col in df.columns:
                samples = df[selected_col].dropna().head(3).tolist()
                if samples:
                    st.caption("Sample values:")
                    for sample in samples:
                        st.caption(f"  • {str(sample)[:50]}")

            if selected_col == '[Do Not Map]':
                unmapped_count += 1

        st.markdown('</div>', unsafe_allow_html=True)

    # Show warning for unmapped attributes
    if unmapped_count > 0:
        st.markdown(f"""
        <div class="warning-box">
            <strong>⚠️ {unmapped_count} P0 attribute(s) unmapped</strong>
            <br>Pipeline will fail without these required attributes.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="success-box">
            <strong>✅ All P0 attributes mapped!</strong>
        </div>
        """, unsafe_allow_html=True)

    # Navigation
    st.markdown("---")
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("⬅️ Back", use_container_width=True):
            st.session_state.step = 3
            st.rerun()
    with col2:
        if st.button("Run P0 Coverage Assessment ➡️", use_container_width=True, type="primary"):
            # Run assessment and move to results
            run_p0_assessment()
            st.session_state.step = 5
            st.rerun()


def run_p0_assessment():
    """Run P0 attribute coverage assessment"""
    df = st.session_state.uploaded_df
    p0_mappings = st.session_state.p0_mappings

    # Calculate coverage for each P0 attribute
    results = []

    for attr, merchant_col in p0_mappings.items():
        if merchant_col == '[Do Not Map]':
            # Unmapped P0 attribute - critical failure
            results.append({
                'attribute': attr,
                'merchant_column': None,
                'status': 'FAIL',
                'coverage_pct': 0.0,
                'total_skus': len(df),
                'skus_with_data': 0,
                'skus_missing': len(df),
                'issues': ['P0 attribute not mapped - will cause pipeline failure'],
                'recommendation': 'Map this P0 attribute to a merchant column'
            })
        elif merchant_col not in df.columns:
            # Mapped but column doesn't exist
            results.append({
                'attribute': attr,
                'merchant_column': merchant_col,
                'status': 'FAIL',
                'coverage_pct': 0.0,
                'total_skus': len(df),
                'skus_with_data': 0,
                'skus_missing': len(df),
                'issues': [f'Mapped column "{merchant_col}" not found in data'],
                'recommendation': 'Verify the column name is correct'
            })
        else:
            # Calculate coverage
            column_data = df[merchant_col]
            skus_with_data = column_data.notna().sum()
            skus_missing = column_data.isna().sum()
            coverage_pct = (skus_with_data / len(df)) * 100 if len(df) > 0 else 0

            # Determine status
            if coverage_pct == 100:
                status = 'PASS'
                issues = []
                recommendation = 'Good coverage - no action needed'
            elif coverage_pct >= 80:
                status = 'WARNING'
                issues = [f'{skus_missing} SKUs missing data ({100-coverage_pct:.1f}% gap)']
                recommendation = 'Consider filling in missing values to reach 100% coverage'
            else:
                status = 'FAIL'
                issues = [f'Only {coverage_pct:.1f}% coverage - below minimum threshold']
                recommendation = 'Critical: Improve data coverage to at least 80%'

            results.append({
                'attribute': attr,
                'merchant_column': merchant_col,
                'status': status,
                'coverage_pct': coverage_pct,
                'total_skus': len(df),
                'skus_with_data': int(skus_with_data),
                'skus_missing': int(skus_missing),
                'issues': issues,
                'recommendation': recommendation
            })

    # Store results
    st.session_state.assessment_results = {
        'results': results,
        'category': st.session_state.selected_category,
        'merchant_name': st.session_state.merchant_data['merchant_name'],
        'timestamp': datetime.now().isoformat()
    }


def render_step_5_view_results():
    """Step 5: View P0 coverage results"""
    st.header("Step 5: P0 Attribute Coverage Results")

    results = st.session_state.assessment_results['results']

    # Calculate overall status
    failed = sum(1 for r in results if r['status'] == 'FAIL')
    warning = sum(1 for r in results if r['status'] == 'WARNING')
    passed = sum(1 for r in results if r['status'] == 'PASS')

    # Overall badge
    if failed > 0:
        st.markdown('<div style="background-color: #fce8e6; color: #eb1700; padding: 1rem 2rem; border-radius: 1000px; font-weight: 700; font-size: 1.2rem; text-align: center; margin: 1rem 0;">❌ PIPELINE WILL FAIL - P0 Attributes Missing or Poorly Covered</div>', unsafe_allow_html=True)
    elif warning > 0:
        st.markdown('<div style="background-color: #fef7e0; color: #d49400; padding: 1rem 2rem; border-radius: 1000px; font-weight: 700; font-size: 1.2rem; text-align: center; margin: 1rem 0;">⚠️ WARNING - Some P0 Attributes Need Improvement</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div style="background-color: #e6f4ea; color: #00832d; padding: 1rem 2rem; border-radius: 1000px; font-weight: 700; font-size: 1.2rem; text-align: center; margin: 1rem 0;">✅ PASS - All P0 Attributes Properly Covered</div>', unsafe_allow_html=True)

    st.markdown("---")

    # Summary metrics
    st.markdown("### 📊 P0 Coverage Summary")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total P0 Attributes", len(results))
    with col2:
        st.metric("Passed", passed, delta=f"{passed/len(results)*100:.0f}%" if results else "0%")
    with col3:
        st.metric("Warnings", warning)
    with col4:
        st.metric("Failed", failed)

    # Detailed results
    st.markdown("---")
    st.markdown("### 📋 Detailed P0 Attribute Coverage")

    results_data = []
    for r in results:
        status_emoji = {'PASS': '✅', 'WARNING': '⚠️', 'FAIL': '❌'}
        results_data.append({
            'Status': f"{status_emoji[r['status']]} {r['status']}",
            'P0 Attribute': r['attribute'],
            'Mapped To': r['merchant_column'] or '[NOT MAPPED]',
            'Coverage': f"{r['coverage_pct']:.1f}%",
            'SKUs with Data': r['skus_with_data'],
            'SKUs Missing': r['skus_missing']
        })

    results_df = pd.DataFrame(results_data)
    st.dataframe(results_df, use_container_width=True, hide_index=True)

    # Issues and recommendations
    failed_or_warning = [r for r in results if r['status'] in ['FAIL', 'WARNING']]

    if failed_or_warning:
        st.markdown("---")
        st.markdown("### ⚠️ Issues & Recommendations")

        for r in failed_or_warning:
            emoji = '❌' if r['status'] == 'FAIL' else '⚠️'
            with st.expander(f"{emoji} {r['attribute']} - {r['status']}"):
                st.markdown(f"**Merchant Column:** {r['merchant_column'] or '[NOT MAPPED]'}")
                st.markdown(f"**Coverage:** {r['coverage_pct']:.1f}%")

                if r['issues']:
                    st.markdown("**Issues:**")
                    for issue in r['issues']:
                        st.error(issue)

                st.markdown("**Recommendation:**")
                st.info(r['recommendation'])

    # Export options
    st.markdown("---")
    st.markdown("### 💾 Export Results")

    col1, col2, col3 = st.columns(3)

    with col1:
        # Download JSON
        if st.button("📥 Download JSON Report", use_container_width=True):
            json_data = json.dumps(st.session_state.assessment_results, indent=2)
            st.download_button(
                label="Download JSON",
                data=json_data,
                file_name=f"p0_assessment_{st.session_state.merchant_data['merchant_name']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )

    with col2:
        # Download CSV
        if st.button("📊 Download CSV Report", use_container_width=True):
            csv_data = results_df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv_data,
                file_name=f"p0_assessment_{st.session_state.merchant_data['merchant_name']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )

    with col3:
        if st.button("🔄 New Assessment", use_container_width=True, type="primary"):
            reset_assessment()
            st.rerun()


if __name__ == "__main__":
    main()
