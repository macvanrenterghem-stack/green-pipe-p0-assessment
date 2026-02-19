"""
New Assessment Page - Main workflow for running merchant data quality assessments
"""
import streamlit as st
import pandas as pd
from datetime import datetime
import uuid
from pathlib import Path

from core.csv_processor import CSVProcessor
from core.database import AssessmentDatabase
from core.models import (
    Assessment, AssessmentConfig, IntegrationType,
    ValidationStatus, OverallResult
)
from mappers.column_mapper import ColumnMapper
from validators.validation_engine import ValidationEngine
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
        background-color: #FF3008 !important;
        color: white !important;
        border: none !important;
        border-radius: 1000px !important;
        font-weight: 600 !important;
        padding: 0.75rem 1.5rem !important;
    }
    .stButton>button[kind="primary"]:hover {
        background-color: #E02900 !important;
        box-shadow: 0 4px 12px rgba(255, 48, 8, 0.3) !important;
    }

    .stButton>button {
        background-color: #FFFFFF !important;
        color: #191919 !important;
        border: 2px solid #E8E8E8 !important;
        border-radius: 1000px !important;
        font-weight: 600 !important;
        padding: 0.75rem 1.5rem !important;
    }
    .stButton>button:hover {
        border-color: #FF3008 !important;
        color: #FF3008 !important;
    }

    .success-badge {
        background-color: #E7F6EC;
        color: #108043;
        padding: 0.75rem 2rem;
        border-radius: 1000px;
        font-weight: 700;
        display: inline-block;
        font-size: 1.2rem;
        margin: 1rem 0;
    }
    .fail-badge {
        background-color: #FDECEB;
        color: #E02900;
        padding: 0.75rem 2rem;
        border-radius: 1000px;
        font-weight: 700;
        display: inline-block;
        font-size: 1.2rem;
        margin: 1rem 0;
    }
    .warning-badge {
        background-color: #FFF4E5;
        color: #DC6803;
        padding: 0.75rem 2rem;
        border-radius: 1000px;
        font-weight: 700;
        display: inline-block;
        font-size: 1.2rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize database
db = AssessmentDatabase()

# Initialize session state
if 'step' not in st.session_state:
    st.session_state.step = 1
if 'merchant_data' not in st.session_state:
    st.session_state.merchant_data = None
if 'uploaded_df' not in st.session_state:
    st.session_state.uploaded_df = None
if 'assessment_results' not in st.session_state:
    st.session_state.assessment_results = None


def reset_assessment():
    """Reset the assessment workflow"""
    st.session_state.step = 1
    st.session_state.merchant_data = None
    st.session_state.uploaded_df = None
    st.session_state.column_mappings = None
    st.session_state.assessment_results = None


def main():
    st.title("📝 New Assessment")
    st.markdown("Run a data quality assessment for a new merchant")

    # Progress indicator
    progress_labels = [
        "Merchant Info",
        "Upload File",
        "Map Columns",
        "Run Assessment",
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
        render_step_3_map_columns()
    elif current_step == 4:
        render_step_4_run_assessment()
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
            integration_type = st.selectbox(
                "Integration Type *",
                options=config.INTEGRATION_TYPES,
                help="How the merchant integrates with DoorDash"
            )

        with col2:
            vertical = st.selectbox(
                "Business Vertical",
                options=[""] + config.VERTICALS,
                help="Product category/vertical"
            )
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
            if not integration_type:
                errors.append("Integration Type is required")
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
                    "integration_type": integration_type,
                    "vertical": vertical if vertical else None,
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
            st.write(f"**Integration Type:** {merchant_data['integration_type']}")
        with col2:
            st.write(f"**Vertical:** {merchant_data['vertical'] or 'Not specified'}")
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

            # Validate structure
            validation_result = CSVProcessor.validate_csv_structure(df)

            if not validation_result['is_valid']:
                st.warning("⚠️ CSV file has some structural issues (you can still proceed):")
                for issue in validation_result['issues']:
                    st.warning(f"- {issue}")
                st.info("💡 These issues won't affect the assessment if the columns aren't used.")

            # Show file statistics
            stats = CSVProcessor.get_basic_stats(df)

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total SKUs", stats['total_rows'])
            with col2:
                st.metric("Total Columns", stats['total_columns'])
            with col3:
                st.metric("File Size", f"{stats['memory_usage_mb']:.2f} MB")
            with col4:
                if stats['has_duplicates']:
                    st.metric("Duplicates", stats['duplicate_count'], delta="Warning", delta_color="off")
                else:
                    st.metric("Duplicates", "None")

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
                if st.button("Continue to Mapping ➡️", use_container_width=True, type="primary"):
                    # Store uploaded data
                    st.session_state.uploaded_df = df
                    st.session_state.upload_filename = uploaded_file.name
                    st.session_state.step = 3
                    st.rerun()

        except Exception as e:
            st.error(f"Error reading CSV file: {str(e)}")
            st.info("Please ensure the file is a valid CSV format with proper encoding (UTF-8)")


def render_step_3_map_columns():
    """Step 3: Map columns"""
    st.header("Step 3: Column Mapping")

    merchant_data = st.session_state.merchant_data
    df = st.session_state.uploaded_df

    # Initialize column mapper
    column_mapper = ColumnMapper(
        integration_type=merchant_data['integration_type'],
        vertical=merchant_data['vertical']
    )

    # Get merchant columns
    merchant_columns = CSVProcessor.get_column_names(df)
    data_preview = CSVProcessor.get_preview(df, max_rows=100)

    # Render mapping interface
    mappings = column_mapper.render_mapping_interface(merchant_columns, data_preview)

    # Show mapping summary
    summary = column_mapper.get_mapping_summary(mappings)
    st.markdown("---")
    st.markdown("### 📊 Mapping Summary")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            "Required Fields Mapped",
            f"{summary['required_mapped']}/{summary['total_required']}"
        )
    with col2:
        st.metric(
            "Optional Fields Mapped",
            f"{summary['optional_mapped']}/{summary['total_optional']}"
        )
    with col3:
        if summary['all_required_mapped']:
            st.success("✅ All required fields mapped!")
        else:
            st.warning(f"⚠️ {summary['total_required'] - summary['required_mapped']} required fields missing")

    # Action buttons
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("⬅️ Back", use_container_width=True):
            st.session_state.step = 2
            st.rerun()
    with col2:
        # Validate mappings
        is_valid, errors = column_mapper.validate_mappings(mappings)

        if not is_valid:
            st.error("Cannot proceed - required fields are missing:")
            for error in errors:
                st.error(f"- {error}")
        else:
            if st.button("Run Assessment ➡️", use_container_width=True, type="primary"):
                # Store mappings and proceed
                st.session_state.final_mappings = {k: v for k, v in mappings.items() if v is not None}
                st.session_state.step = 4
                st.rerun()


def render_step_4_run_assessment():
    """Step 4: Run the assessment"""
    st.header("Step 4: Running Assessment")

    merchant_data = st.session_state.merchant_data
    df = st.session_state.uploaded_df
    mappings = st.session_state.final_mappings

    # Initialize validation engine
    validation_engine = ValidationEngine(
        integration_type=merchant_data['integration_type'],
        vertical=merchant_data['vertical']
    )

    # Run validation
    with st.spinner("Running quality checks..."):
        progress_bar = st.progress(0)
        status_text = st.empty()

        status_text.text("Validating data quality...")
        progress_bar.progress(25)

        # Run all validations
        validation_results = validation_engine.run_all_validations(df, mappings)
        progress_bar.progress(75)

        # Calculate overall result
        overall_result = validation_engine.calculate_overall_result(validation_results)
        progress_bar.progress(90)

        # Create assessment record
        assessment_id = str(uuid.uuid4())
        assessment = Assessment(
            assessment_id=assessment_id,
            merchant_name=merchant_data['merchant_name'],
            merchant_id=merchant_data.get('merchant_id'),
            integration_type=IntegrationType(merchant_data['integration_type']),
            vertical=merchant_data.get('vertical'),
            epm_name=merchant_data['epm_name'],
            epm_email=merchant_data['epm_email'],
            upload_filename=st.session_state.upload_filename,
            total_skus=len(df),
            overall_result=overall_result,
            column_mappings=mappings,
            validation_results=validation_results
        )

        # Save to database
        status_text.text("Saving results to database...")
        db.create_assessment(assessment)
        progress_bar.progress(100)

        status_text.text("✅ Assessment complete!")

    # Store results and proceed
    st.session_state.assessment_results = assessment
    st.session_state.step = 5
    st.success("Assessment completed successfully!")
    st.balloons()

    # Auto-advance after 2 seconds
    import time
    time.sleep(2)
    st.rerun()


def render_step_5_view_results():
    """Step 5: View results"""
    st.header("Step 5: Assessment Results")

    assessment = st.session_state.assessment_results

    # Overall result badge
    if assessment.overall_result == OverallResult.PASS:
        st.markdown('<div class="success-badge">✅ PASS - Data Quality Meets Standards</div>', unsafe_allow_html=True)
    elif assessment.overall_result == OverallResult.FAIL:
        st.markdown('<div class="fail-badge">❌ FAIL - Data Quality Issues Found</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="warning-badge">⚠️ NEEDS REVIEW - Some Issues Found</div>', unsafe_allow_html=True)

    st.markdown("---")

    # Summary metrics
    st.markdown("### 📊 Assessment Summary")
    col1, col2, col3, col4 = st.columns(4)

    passed = sum(1 for r in assessment.validation_results if r.validation_status == ValidationStatus.PASS)
    failed = sum(1 for r in assessment.validation_results if r.validation_status == ValidationStatus.FAIL)
    warnings = sum(1 for r in assessment.validation_results if r.validation_status == ValidationStatus.WARNING)
    total = len(assessment.validation_results)

    with col1:
        st.metric("Total Checks", total)
    with col2:
        st.metric("Passed", passed, delta=f"{passed/total*100:.0f}%" if total > 0 else "0%")
    with col3:
        st.metric("Failed", failed)
    with col4:
        st.metric("Warnings", warnings)

    # Detailed results table
    st.markdown("---")
    st.markdown("### 📋 Detailed Validation Results")

    results_data = []
    for result in assessment.validation_results:
        status_emoji = {
            ValidationStatus.PASS: "✅",
            ValidationStatus.FAIL: "❌",
            ValidationStatus.WARNING: "⚠️"
        }

        results_data.append({
            "Status": f"{status_emoji[result.validation_status]} {result.validation_status.value}",
            "Attribute": result.attribute_display_name,
            "Coverage": f"{result.actual_coverage_pct:.1f}%",
            "SKUs with Data": result.skus_with_data,
            "SKUs Missing": result.skus_missing_data,
            "Duplicates": result.duplicate_count,
            "Issues": len(result.issues_found)
        })

    results_df = pd.DataFrame(results_data)
    st.dataframe(results_df, use_container_width=True, hide_index=True)

    # Detailed issues
    failed_results = [r for r in assessment.validation_results if r.validation_status in [ValidationStatus.FAIL, ValidationStatus.WARNING]]

    if failed_results:
        st.markdown("---")
        st.markdown("### ⚠️ Issues & Recommendations")

        for result in failed_results:
            with st.expander(f"{'❌' if result.validation_status == ValidationStatus.FAIL else '⚠️'} {result.attribute_display_name}"):
                st.markdown(f"**Coverage:** {result.actual_coverage_pct:.1f}%")
                if result.min_coverage_pct:
                    st.markdown(f"**Required:** {result.min_coverage_pct}%")

                if result.issues_found:
                    st.markdown("**Issues Found:**")
                    for issue in result.issues_found:
                        st.markdown(f"- {issue}")

                if result.recommendations:
                    st.markdown("**Recommendations:**")
                    for rec in result.recommendations:
                        st.info(rec)

                if result.sample_bad_data:
                    st.markdown("**Examples of Bad Data:**")
                    for sample in result.sample_bad_data[:3]:
                        st.code(sample)

                if result.sample_good_data:
                    st.markdown("**Examples of Good Data:**")
                    for sample in result.sample_good_data[:3]:
                        st.code(sample)

    # Action buttons
    st.markdown("---")
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📥 Download Report", use_container_width=True):
            st.info("Excel report generation coming soon!")

    with col2:
        if st.button("📧 Email Report", use_container_width=True):
            st.info("Email functionality coming soon!")

    with col3:
        if st.button("🔄 New Assessment", use_container_width=True, type="primary"):
            reset_assessment()
            st.rerun()


if __name__ == "__main__":
    main()
