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

# Missing value sentinel
MISSING_SENTINEL = "— Missing (Mx does not have this) —"

# Fixed DoorDash attributes (hardcoded)
DD_ATTRIBUTES = [
    {"key": "MSID",          "label": "MSID (Merchant Supplied ID)",  "required": True,  "threshold": 100},
    {"key": "UPC",           "label": "UPC",                          "required": False, "threshold": 80},
    {"key": "Photo URL",     "label": "Photo URL",                    "required": True,  "threshold": 80},
    {"key": "Aux Photo URLs","label": "Aux Photo URLs",               "required": False, "threshold": 80},
    {"key": "Brand",         "label": "Brand",                        "required": True,  "threshold": 80},
    {"key": "Item Name",     "label": "Item Name",                    "required": True,  "threshold": 100},
    {"key": "Size",          "label": "Size",                         "required": True,  "threshold": 80},
    {"key": "Mx Taxonomy",   "label": "Mx Taxonomy",                  "required": True,  "threshold": 80},
    {"key": "Product Group", "label": "Product Group",                "required": False, "threshold": 80},
    {"key": "Variant",       "label": "Variant",                      "required": False, "threshold": 80},
    {"key": "Details",       "label": "Details",                      "required": False, "threshold": 80},
]

# Initialize session state
if 'step' not in st.session_state:
    st.session_state.step = 1
if 'merchant_data' not in st.session_state:
    st.session_state.merchant_data = None
if 'uploaded_df' not in st.session_state:
    st.session_state.uploaded_df = None
if 'p0_mappings' not in st.session_state:
    st.session_state.p0_mappings = {}
if 'assessment_results' not in st.session_state:
    st.session_state.assessment_results = None
if 'item_name_quality' not in st.session_state:
    st.session_state.item_name_quality = None
if 'dd_mappings' not in st.session_state:
    st.session_state.dd_mappings = {}
if 'dupe_results' not in st.session_state:
    st.session_state.dupe_results = None
if 'qualitative_notes' not in st.session_state:
    st.session_state.qualitative_notes = ""


def reset_assessment():
    """Reset the assessment workflow"""
    for key in ['step', 'merchant_data', 'uploaded_df',
                'p0_mappings', 'assessment_results', 'item_name_quality',
                'dd_mappings', 'dupe_results', 'qualitative_notes']:
        if key in st.session_state:
            if key == 'step':
                st.session_state[key] = 1
            elif key in ['p0_mappings', 'dd_mappings']:
                st.session_state[key] = {}
            elif key == 'qualitative_notes':
                st.session_state[key] = ""
            else:
                st.session_state[key] = None


def main():
    st.title("📝 New Assessment")
    st.markdown("P0 Attribute Coverage Assessment for Green Pipeline")

    # Progress indicator
    progress_labels = [
        "Merchant Info",
        "Map Attributes",
        "Coverage Results",
        "Item Name Quality",
        "Duplicate Detection",
        "Compose Message"
    ]
    current_step = st.session_state.step
    cols = st.columns(6)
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
        render_step_3_map_attributes()
    elif current_step == 3:
        render_step_4_view_results()
    elif current_step == 4:
        render_step_5_item_name_quality()
    elif current_step == 5:
        render_step_6_duplicate_detection()
    elif current_step == 6:
        render_step_6_compose_message()


def render_step_1_merchant_info():
    """Step 1: Collect merchant information"""
    st.markdown('<div class="dd-step-header">Start a New Assessment</div>', unsafe_allow_html=True)
    st.markdown('<p style="color:#666;font-size:0.9rem;margin-bottom:2rem;">Fill in the merchant details and upload their catalog CSV to begin.</p>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        merchant_name = st.text_input(
            "Merchant Name",
            placeholder="e.g. Timberland"
        )
    with col2:
        merchant_biz_id = st.text_input(
            "Merchant Business ID",
            placeholder="e.g. 15627355  (TBD if unknown)"
        )

    epm_name = st.text_input(
        "EPM Name",
        placeholder="e.g. Jane Smith"
    )

    uploaded_file = st.file_uploader(
        "Merchant Catalog CSV",
        type=["csv"],
        help="Upload the merchant's product catalog in CSV format"
    )

    if uploaded_file:
        try:
            df = CSVProcessor.read_csv_from_upload(uploaded_file)
            stats = CSVProcessor.get_basic_stats(df)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("SKUs", f"{stats['total_rows']:,}")
            with col2:
                st.metric("Columns", stats['total_columns'])
            with col3:
                st.metric("File Size", f"{stats['memory_usage_mb']:.1f} MB")

            with st.expander("Preview (first 5 rows)", expanded=False):
                st.dataframe(df.head(5), use_container_width=True, hide_index=True)

        except Exception as e:
            st.error(f"Could not read CSV: {e}")
            uploaded_file = None
            df = None

    st.markdown("---")

    ready = (
        uploaded_file is not None
        and merchant_name.strip()
        and epm_name.strip()
    )

    if st.button("Start Assessment →", type="primary", disabled=not ready):
        st.session_state.merchant_data = {
            "merchant_name":    merchant_name.strip(),
            "merchant_biz_id":  merchant_biz_id.strip() if merchant_biz_id.strip() else "TBD",
            "epm_name":         epm_name.strip(),
        }
        st.session_state.uploaded_df = df
        st.session_state.upload_filename = uploaded_file.name
        st.session_state.step = 2
        st.rerun()

    if not ready:
        missing = []
        if not merchant_name.strip():  missing.append("Merchant Name")
        if not epm_name.strip():       missing.append("EPM Name")
        if not uploaded_file:          missing.append("CSV file")
        if missing:
            st.caption(f"Still needed: {', '.join(missing)}")


def render_step_3_map_attributes():
    """Step 3: Map DoorDash attributes to merchant columns"""
    st.header("Step 3: Map DoorDash Attributes")

    md = st.session_state.merchant_data
    st.markdown(
        f'<p style="color:#666;font-size:0.9rem;margin-bottom:1rem;">'
        f'<strong>{md["merchant_name"]}</strong>'
        f' &nbsp;·&nbsp; Biz ID: <strong>{md["merchant_biz_id"]}</strong>'
        f' &nbsp;·&nbsp; {st.session_state.uploaded_df.shape[0]:,} SKUs'
        f'</p>',
        unsafe_allow_html=True
    )

    st.markdown(f"""
    <div class="warning-box">
        <strong>⚠️ CRITICAL:</strong> Required attributes must have good coverage for the pipeline to build.
        <br>Select "{MISSING_SENTINEL}" only if the merchant truly lacks this data.
    </div>
    """, unsafe_allow_html=True)

    # Get merchant columns
    df = st.session_state.uploaded_df
    merchant_column_names = CSVProcessor.get_column_names(df)
    merchant_columns = [MISSING_SENTINEL] + sorted(merchant_column_names)

    st.markdown(f"### {len(DD_ATTRIBUTES)} DoorDash Attributes")

    # Create mapping interface
    missing_required_count = 0

    for attr in DD_ATTRIBUTES:
        attr_key = attr['key']
        attr_label = attr['label']
        is_required = attr['required']
        threshold = attr['threshold']

        st.markdown(f'<div class="attribute-card">', unsafe_allow_html=True)
        col1, col2 = st.columns([3, 2])

        with col1:
            if is_required:
                st.markdown(f"**{attr_label}** <span class='p0-badge'>REQUIRED</span>", unsafe_allow_html=True)
            else:
                st.markdown(f"**{attr_label}**", unsafe_allow_html=True)
            st.caption(f"Minimum coverage threshold: **{threshold}%**")

        with col2:
            current_mapping = st.session_state.p0_mappings.get(attr_key, MISSING_SENTINEL)
            selected_col = st.selectbox(
                "Map to merchant column:",
                options=merchant_columns,
                index=merchant_columns.index(current_mapping) if current_mapping in merchant_columns else 0,
                key=f"dd_{attr_key}",
                label_visibility="collapsed"
            )
            st.session_state.p0_mappings[attr_key] = selected_col

            # Show sample values
            if selected_col != MISSING_SENTINEL and selected_col in df.columns:
                samples = df[selected_col].dropna().head(3).tolist()
                if samples:
                    st.caption("Sample values:")
                    for sample in samples:
                        st.caption(f"  • {str(sample)[:50]}")

            if selected_col == MISSING_SENTINEL and is_required:
                missing_required_count += 1

        st.markdown('</div>', unsafe_allow_html=True)

    # Show warning for missing required attributes
    if missing_required_count > 0:
        st.markdown(f"""
        <div class="warning-box">
            <strong>⚠️ {missing_required_count} required attribute(s) marked as missing</strong>
            <br>These will be marked as FAIL in the assessment.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="success-box">
            <strong>✅ All required attributes mapped!</strong>
        </div>
        """, unsafe_allow_html=True)

    # Navigation
    st.markdown("---")
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("⬅️ Back", use_container_width=True):
            st.session_state.step = 1
            st.rerun()
    with col2:
        if st.button("Run Coverage Assessment ➡️", use_container_width=True, type="primary"):
            # Run assessment and move to results
            run_assessment()
            st.session_state.step = 3
            st.rerun()


def run_assessment():
    """Run attribute coverage assessment"""
    df = st.session_state.uploaded_df
    mappings = st.session_state.p0_mappings

    # Attributes that require duplicate checking
    duplicate_check_attrs = ['MSID', 'UPC', 'Item Name']

    # Calculate coverage for each attribute
    results = []

    for attr_config in DD_ATTRIBUTES:
        attr_key = attr_config['key']
        attr_label = attr_config['label']
        is_required = attr_config['required']
        threshold = attr_config['threshold']

        merchant_col = mappings.get(attr_key, MISSING_SENTINEL)

        if merchant_col == MISSING_SENTINEL:
            # Merchant doesn't have this column
            if is_required:
                # Required but missing - FAIL
                results.append({
                    'attribute': attr_key,
                    'label': attr_label,
                    'merchant_column': None,
                    'status': 'FAIL',
                    'coverage_pct': 0.0,
                    'total_skus': len(df),
                    'skus_with_data': 0,
                    'skus_missing': len(df),
                    'duplicate_count': 0 if attr_key in duplicate_check_attrs else None,
                    'threshold': threshold,
                    'issues': ['Merchant does not have this column'],
                    'recommendation': 'Required attribute - merchant must provide this data'
                })
            else:
                # Not required and missing - N/A
                results.append({
                    'attribute': attr_key,
                    'label': attr_label,
                    'merchant_column': None,
                    'status': 'N/A',
                    'coverage_pct': 0.0,
                    'total_skus': len(df),
                    'skus_with_data': 0,
                    'skus_missing': len(df),
                    'duplicate_count': None,
                    'threshold': threshold,
                    'issues': [],
                    'recommendation': 'Optional attribute - not provided by merchant'
                })
        elif merchant_col not in df.columns:
            # Mapped but column doesn't exist
            results.append({
                'attribute': attr_key,
                'label': attr_label,
                'merchant_column': merchant_col,
                'status': 'FAIL',
                'coverage_pct': 0.0,
                'total_skus': len(df),
                'skus_with_data': 0,
                'skus_missing': len(df),
                'duplicate_count': 0 if attr_key in duplicate_check_attrs else None,
                'threshold': threshold,
                'issues': [f'Mapped column "{merchant_col}" not found in data'],
                'recommendation': 'Verify the column name is correct'
            })
        else:
            # Calculate coverage using the coverage function
            coverage = CSVProcessor.calculate_attribute_coverage(df, merchant_col)

            skus_with_data = coverage['coverage_count']
            skus_missing = coverage['missing_count']
            coverage_pct = coverage['coverage_pct'] * 100  # Convert to percentage
            duplicate_count = coverage['duplicate_count']

            # Determine status based on thresholds
            if coverage_pct >= threshold:
                status = 'PASS'
                issues = []
                recommendation = 'Good coverage - no action needed'
            elif coverage_pct >= 60:
                status = 'WARNING'
                issues = [f'{skus_missing:,} SKUs missing data ({threshold - coverage_pct:.1f}% gap from threshold)']
                recommendation = f'Increase coverage to at least {threshold}%'
            else:
                status = 'FAIL'
                issues = [f'Only {coverage_pct:.1f}% coverage - well below {threshold}% threshold']
                recommendation = f'Critical: Improve data coverage to at least {threshold}%'

            # Add duplicate warning if applicable
            if attr_key in duplicate_check_attrs and duplicate_count > 0:
                issues.append(f'Found {duplicate_count} duplicate values - may cause issues')

            results.append({
                'attribute': attr_key,
                'label': attr_label,
                'merchant_column': merchant_col,
                'status': status,
                'coverage_pct': coverage_pct,
                'total_skus': len(df),
                'skus_with_data': int(skus_with_data),
                'skus_missing': int(skus_missing),
                'duplicate_count': int(duplicate_count) if attr_key in duplicate_check_attrs else None,
                'threshold': threshold,
                'issues': issues,
                'recommendation': recommendation
            })

    # Store results
    st.session_state.assessment_results = {
        'results': results,
        'merchant_name': st.session_state.merchant_data['merchant_name'],
        'timestamp': datetime.now().isoformat()
    }


def render_step_4_view_results():
    """Step 4: View attribute coverage results"""
    st.header("Step 4: Attribute Coverage Results")

    results = st.session_state.assessment_results['results']

    # Calculate overall status (exclude N/A from counts)
    failed = sum(1 for r in results if r['status'] == 'FAIL')
    warning = sum(1 for r in results if r['status'] == 'WARNING')
    passed = sum(1 for r in results if r['status'] == 'PASS')
    na_count = sum(1 for r in results if r['status'] == 'N/A')

    # Overall badge
    if failed > 0:
        st.markdown('<div style="background-color: #fce8e6; color: #eb1700; padding: 1rem 2rem; border-radius: 1000px; font-weight: 700; font-size: 1.2rem; text-align: center; margin: 1rem 0;">❌ PIPELINE WILL FAIL - Attributes Missing or Poorly Covered</div>', unsafe_allow_html=True)
    elif warning > 0:
        st.markdown('<div style="background-color: #fef7e0; color: #d49400; padding: 1rem 2rem; border-radius: 1000px; font-weight: 700; font-size: 1.2rem; text-align: center; margin: 1rem 0;">⚠️ WARNING - Some Attributes Need Improvement</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div style="background-color: #e6f4ea; color: #00832d; padding: 1rem 2rem; border-radius: 1000px; font-weight: 700; font-size: 1.2rem; text-align: center; margin: 1rem 0;">✅ PASS - All Required Attributes Properly Covered</div>', unsafe_allow_html=True)

    st.markdown("---")

    # Summary metrics
    st.markdown("### 📊 Coverage Summary")
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("Total Attributes", len(results))
    with col2:
        st.metric("Passed", passed)
    with col3:
        st.metric("Warnings", warning)
    with col4:
        st.metric("Failed", failed)
    with col5:
        st.metric("N/A", na_count)

    # Detailed results
    st.markdown("---")
    st.markdown("### 📋 Detailed Attribute Coverage")

    results_data = []
    for r in results:
        status_emoji = {'PASS': '✅', 'WARNING': '⚠️', 'FAIL': '❌', 'N/A': '➖'}
        row = {
            'Status': f"{status_emoji[r['status']]} {r['status']}",
            'Attribute': r['label'],
            'Mapped Column': r['merchant_column'] or '[MISSING]',
            'SKUs w/ Coverage': r['skus_with_data'],
            'SKUs Missing': r['skus_missing'],
            'Coverage %': f"{r['coverage_pct']:.1f}%",
            'Threshold': f"{r['threshold']}%"
        }

        # Add duplicate count for MSID, UPC, and Item Name
        if r['duplicate_count'] is not None:
            row['Duplicate Count'] = r['duplicate_count']

        results_data.append(row)

    results_df = pd.DataFrame(results_data)
    st.dataframe(results_df, use_container_width=True, hide_index=True)

    # Issues and recommendations
    failed_or_warning = [r for r in results if r['status'] in ['FAIL', 'WARNING']]

    if failed_or_warning:
        st.markdown("---")
        st.markdown("### ⚠️ Issues & Recommendations")

        for r in failed_or_warning:
            emoji = '❌' if r['status'] == 'FAIL' else '⚠️'
            with st.expander(f"{emoji} {r['label']} - {r['status']}"):
                st.markdown(f"**Merchant Column:** {r['merchant_column'] or '[MISSING]'}")
                st.markdown(f"**Coverage:** {r['coverage_pct']:.1f}% (Threshold: {r['threshold']}%)")
                st.markdown(f"**SKUs with Valid Data:** {r['skus_with_data']:,} / {r['total_skus']:,}")

                # Show duplicate count if applicable
                if r['duplicate_count'] is not None and r['duplicate_count'] > 0:
                    st.markdown(f"**Duplicate Values Found:** {r['duplicate_count']}")

                if r['issues']:
                    st.markdown("**Issues:**")
                    for issue in r['issues']:
                        st.error(issue)

                st.markdown("**Recommendation:**")
                st.info(r['recommendation'])

    # Export options
    st.markdown("---")
    st.markdown("### 💾 Export Results")

    col1, col2 = st.columns(2)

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

    # Navigation
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 3, 1])
    with col1:
        if st.button("⬅️ Back", use_container_width=True):
            st.session_state.step = 2
            st.rerun()
    with col2:
        if st.button("Next: Item Name Quality ➡️", use_container_width=True, type="primary"):
            st.session_state.step = 4
            st.rerun()
    with col3:
        if st.button("🔄 New Assessment", use_container_width=True):
            reset_assessment()
            st.rerun()


def render_step_5_item_name_quality():
    """Step 5: Item Name Quality Analysis"""
    st.header("Step 5: Item Name Quality")

    st.markdown("""
    This step analyzes whether attribute values (Brand, Variant, Size) are embedded
    in your item names, or kept in separate columns. This determines the uniqueness
    key for duplicate detection in Step 6.
    """)

    df = st.session_state.uploaded_df
    mappings = st.session_state.p0_mappings

    # Check which attributes are mapped
    item_name_col = mappings.get("Item Name")
    brand_col = mappings.get("Brand")
    variant_col = mappings.get("Variant")
    size_col = mappings.get("Size")

    def is_mapped(col):
        return col and col != MISSING_SENTINEL and col in df.columns

    if not is_mapped(item_name_col):
        st.markdown("""
        <div class="warning-box">
            <strong>⚠️ Item Name not mapped</strong><br>
            Cannot analyze item name quality without Item Name column.
        </div>
        """, unsafe_allow_html=True)
        col1, _ = st.columns([1, 4])
        with col1:
            if st.button("⬅️ Back", use_container_width=True):
                st.session_state.step = 3
                st.rerun()
        return

    st.markdown("---")

    # Analyze attribute embedding
    st.markdown("### 🔍 Attribute Embedding Analysis")

    def analyze_embedding(attribute_name, attribute_col):
        """Check if attribute values appear embedded in item names"""
        if not is_mapped(attribute_col):
            return {
                "embedded": False,
                "in_formula": False,
                "reason": "Attribute not mapped",
                "sample_count": 0,
                "total_count": 0,
            }

        # Sample first 100 rows with usable values
        def is_usable(val):
            if pd.isna(val):
                return False
            s = str(val).strip()
            if s == "" or s.lower() in ("n/a", "none"):
                return False
            if s.lower().startswith("default_"):
                return False
            return True

        sample_df = df[[item_name_col, attribute_col]].copy()
        sample_df = sample_df[sample_df[attribute_col].apply(is_usable)].head(100)

        if len(sample_df) == 0:
            return {
                "embedded": False,
                "in_formula": False,
                "reason": "No usable values found",
                "sample_count": 0,
                "total_count": 0,
            }

        # Count how many attribute values appear in item names
        embedded_count = 0
        for _, row in sample_df.iterrows():
            item_name = str(row[item_name_col]).lower()
            attr_value = str(row[attribute_col]).strip()

            if attr_value.lower() in item_name:
                embedded_count += 1

        total_count = len(sample_df)
        embedded_pct = embedded_count / total_count if total_count > 0 else 0

        # If >50% of values are found in item names, consider it embedded
        is_embedded = embedded_pct > 0.5

        return {
            "embedded": is_embedded,
            "in_formula": is_embedded,  # Use in uniqueness formula
            "reason": f"{embedded_count}/{total_count} ({embedded_pct*100:.0f}%) values found in item names",
            "sample_count": embedded_count,
            "total_count": total_count,
        }

    # Analyze each attribute
    brand_analysis = analyze_embedding("Brand", brand_col)
    variant_analysis = analyze_embedding("Variant", variant_col)
    size_analysis = analyze_embedding("Size", size_col)

    # Display results
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("#### 🏷️ Brand")
        if brand_analysis["embedded"]:
            st.markdown('<div style="background-color:#fef7e0;padding:1rem;border-radius:8px;"><strong>✅ EMBEDDED</strong><br>Brand values found in item names</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div style="background-color:#e6f4ea;padding:1rem;border-radius:8px;"><strong>📍 SEPARATE</strong><br>Brand kept in separate column</div>', unsafe_allow_html=True)
        st.caption(brand_analysis["reason"])

    with col2:
        st.markdown("#### 🎨 Variant")
        if variant_analysis["embedded"]:
            st.markdown('<div style="background-color:#fef7e0;padding:1rem;border-radius:8px;"><strong>✅ EMBEDDED</strong><br>Variant values found in item names</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div style="background-color:#e6f4ea;padding:1rem;border-radius:8px;"><strong>📍 SEPARATE</strong><br>Variant kept in separate column</div>', unsafe_allow_html=True)
        st.caption(variant_analysis["reason"])

    with col3:
        st.markdown("#### 📏 Size")
        if size_analysis["embedded"]:
            st.markdown('<div style="background-color:#fef7e0;padding:1rem;border-radius:8px;"><strong>✅ EMBEDDED</strong><br>Size values found in item names</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div style="background-color:#e6f4ea;padding:1rem;border-radius:8px;"><strong>📍 SEPARATE</strong><br>Size kept in separate column</div>', unsafe_allow_html=True)
        st.caption(size_analysis["reason"])

    st.markdown("---")

    # Uniqueness formula explanation
    st.markdown("### 🔑 Uniqueness Formula for Duplicate Detection")

    key_parts = ["Item Name (normalized)"]
    if brand_analysis["in_formula"]:
        key_parts.append("Brand")
    if variant_analysis["in_formula"]:
        key_parts.append("Variant")
    if size_analysis["in_formula"]:
        key_parts.append("Size")

    st.markdown(
        "**Uniqueness Key:** " + " **+** ".join([f"`{p}`" for p in key_parts])
    )

    if brand_analysis["in_formula"] or variant_analysis["in_formula"] or size_analysis["in_formula"]:
        st.info(
            "✨ **Embedded attributes will be stripped from item names** during normalization "
            "to ensure fair comparison. For example, 'Nike Air Max (Black)' will be normalized "
            "to 'Nike Air Max' before checking for duplicates."
        )
    else:
        st.info(
            "📍 **All attributes are separate** - item names will be compared as-is. "
            "Make sure item names don't contain redundant attribute information."
        )

    # Store results
    st.session_state.item_name_quality = {
        "brand_in_formula": brand_analysis["in_formula"],
        "variant_in_formula": variant_analysis["in_formula"],
        "size_in_formula": size_analysis["in_formula"],
        "brand_analysis": brand_analysis,
        "variant_analysis": variant_analysis,
        "size_analysis": size_analysis,
    }

    # Store mappings in dd_mappings for Step 6
    st.session_state.dd_mappings = mappings.copy()

    # Navigation
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 3, 1])
    with col1:
        if st.button("⬅️ Back", use_container_width=True):
            st.session_state.step = 3
            st.rerun()
    with col2:
        if st.button("Next: Duplicate Detection ➡️", use_container_width=True, type="primary"):
            # Run duplicate detection
            qc = st.session_state.item_name_quality

            if is_mapped(item_name_col):
                st.session_state.dupe_results = CSVProcessor.detect_true_duplicates(
                    df=df,
                    item_name_col=item_name_col,
                    brand_col=brand_col if is_mapped(brand_col) else None,
                    variant_col=variant_col if is_mapped(variant_col) else None,
                    size_col=size_col if is_mapped(size_col) else None,
                    msid_col=mappings.get("MSID") if is_mapped(mappings.get("MSID")) else None,
                    brand_in_formula=qc.get("brand_in_formula", False),
                    variant_in_formula=qc.get("variant_in_formula", False),
                    size_in_formula=qc.get("size_in_formula", False),
                )
            else:
                st.session_state.dupe_results = None

            st.session_state.step = 5
            st.rerun()
    with col3:
        if st.button("🔄 New Assessment", use_container_width=True):
            reset_assessment()
            st.rerun()


def render_step_6_duplicate_detection():
    """Step 6: True Duplicate Detection"""
    st.header("Step 6: True Duplicate Detection")

    dupes = st.session_state.dupe_results
    qc = st.session_state.item_name_quality

    if dupes is None:
        st.markdown("""
        <div class="warning-box">
            <strong>⚠️ Duplicate detection could not run.</strong><br>
            This step requires Item Name to be mapped and Item Name Quality
            (Step 5) to have completed first.
        </div>
        """, unsafe_allow_html=True)
        col1, _ = st.columns([1, 4])
        with col1:
            if st.button("⬅️ Back", use_container_width=True):
                st.session_state.step = 4
                st.rerun()
        return

    total = dupes["total_skus"]
    n_dupe_skus = dupes["duplicate_skus"]
    n_groups = dupes["duplicate_groups"]
    dupe_pct = dupes["duplicate_pct"]

    # --- What attributes formed the uniqueness key ---
    st.markdown("### 🔑 Uniqueness Key Used")
    key_parts = ["Item Name (normalized)"]
    if qc and qc.get("brand_in_formula"):
        key_parts.append("Brand")
    if qc and qc.get("variant_in_formula"):
        key_parts.append("Variant")
    if qc and qc.get("size_in_formula"):
        key_parts.append("Size")

    st.markdown(
        " **+** ".join([f"`{p}`" for p in key_parts]) +
        "\n\n*Attribute values embedded in item names are stripped before comparison.*"
    )

    st.markdown("---")

    # --- Overall status badge ---
    if n_dupe_skus == 0:
        st.markdown('<div style="background-color:#e6f4ea;color:#00832d;padding:1rem 2rem;border-radius:1000px;font-weight:700;font-size:1.1rem;text-align:center;margin:1rem 0;">✅ NO TRUE DUPLICATES FOUND</div>', unsafe_allow_html=True)
    elif dupe_pct < 0.02:
        st.markdown('<div style="background-color:#fef7e0;color:#d49400;padding:1rem 2rem;border-radius:1000px;font-weight:700;font-size:1.1rem;text-align:center;margin:1rem 0;">⚠️ FEW DUPLICATES — Minor issue, review recommended</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div style="background-color:#fce8e6;color:#eb1700;padding:1rem 2rem;border-radius:1000px;font-weight:700;font-size:1.1rem;text-align:center;margin:1rem 0;">❌ DUPLICATES FOUND — Merchant data has true duplicate SKUs</div>', unsafe_allow_html=True)

    st.markdown("---")

    # --- Summary metrics ---
    st.markdown("### 📊 Summary")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total SKUs", total)
    with col2:
        st.metric("Duplicate SKUs", n_dupe_skus)
    with col3:
        st.metric("Duplicate Groups", n_groups)
    with col4:
        st.metric("Duplicate Rate", f"{dupe_pct*100:.1f}%")

    # --- Duplicate groups table ---
    if dupes["groups"]:
        st.markdown("---")
        st.markdown("### 📋 Duplicate Groups")
        st.caption(
            f"{n_groups} group(s) where multiple SKUs resolve to the same "
            f"product. Showing up to 30 groups."
        )

        for group in dupes["groups"][:30]:
            with st.expander(
                f"🔴 {group['sku_count']} SKUs — key: `{group['composite_key']}`",
                expanded=group["sku_count"] >= 3
            ):
                group_df = pd.DataFrame([
                    {
                        "MSID":         s["msid"],
                        "Item Name":    s["item_name"],
                        "Brand":        s["brand_value"],
                        "Variant":      s["variant_value"],
                        "Size":         s["size_value"],
                        "Normalized To": s["normalized_name"],
                    }
                    for s in group["skus"]
                ])
                st.dataframe(group_df, use_container_width=True, hide_index=True)

        # Download full dupe list
        all_rows = []
        for group in dupes["groups"]:
            for s in group["skus"]:
                all_rows.append({
                    "Group Key":       group["composite_key"],
                    "SKUs in Group":   group["sku_count"],
                    "MSID":            s["msid"],
                    "Item Name":       s["item_name"],
                    "Brand":           s["brand_value"],
                    "Variant":         s["variant_value"],
                    "Size":            s["size_value"],
                    "Normalized Name": s["normalized_name"],
                })
        full_df = pd.DataFrame(all_rows)
        st.download_button(
            label="📥 Download Full Duplicates List (CSV)",
            data=full_df.to_csv(index=False),
            file_name=f"true_duplicates_{st.session_state.merchant_data['merchant_name']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
        )

    # --- Navigation ---
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 3, 1])
    with col1:
        if st.button("⬅️ Back", use_container_width=True):
            st.session_state.step = 4
            st.rerun()
    with col2:
        if st.button("Next: Compose Message ➡️", use_container_width=True, type="primary"):
            st.session_state.step = 6
            st.rerun()
    with col3:
        if st.button("🔄 New Assessment", use_container_width=True):
            reset_assessment()
            st.rerun()


def render_step_6_compose_message():
    """Step 6: Compose Slack Message"""
    st.header("Step 6: Compose Message")

    md = st.session_state.merchant_data
    st.markdown(
        f'<p style="color:#666;font-size:0.9rem;margin-bottom:1rem;">'
        f'<strong>{md["merchant_name"]}</strong>'
        f' &nbsp;·&nbsp; Biz ID: <strong>{md["merchant_biz_id"]}</strong>'
        f' &nbsp;·&nbsp; EPM: <strong>{md["epm_name"]}</strong>'
        f'</p>',
        unsafe_allow_html=True
    )

    st.markdown("""
    Review the auto-generated assessment summary below, add your qualitative notes,
    and copy the final message to share with the team.
    """)

    st.markdown("---")

    # Qualitative notes section
    st.markdown("### ✍️ Your Notes (Optional)")
    st.caption("Add any qualitative observations, concerns, or context about this merchant's data quality.")

    qualitative_notes = st.text_area(
        "Qualitative Notes",
        value=st.session_state.qualitative_notes,
        height=120,
        placeholder="E.g., Merchant has good coverage overall but some taxonomy inconsistencies...",
        label_visibility="collapsed"
    )
    st.session_state.qualitative_notes = qualitative_notes

    st.markdown("---")

    # Auto-generate message content
    st.markdown("### 📋 Assessment Summary")

    # Gather data
    results = st.session_state.assessment_results['results']
    iq = st.session_state.item_name_quality
    dupes = st.session_state.dupe_results
    notes = qualitative_notes

    # --- Verdict line ---
    failed  = [r for r in results if r["status"] == "FAIL"]
    warning = [r for r in results if r["status"] == "WARNING"]

    if failed:
        verdict = "❌ Not Eligible — Critical P0 gaps must be resolved before resubmitting"
    elif warning:
        verdict = "⚠️ Needs Work — Some attributes are below the required threshold"
    else:
        verdict = "✅ Eligible — All P0 attributes meet coverage requirements"

    # --- Attribute coverage summary ---
    passed_attrs  = [r for r in results if r["status"] == "PASS"]
    warning_attrs = [r for r in results if r["status"] == "WARNING"]
    failed_attrs  = [r for r in results if r["status"] == "FAIL"]

    coverage_lines = []
    for r in failed_attrs:
        if r["merchant_column"] is None:
            coverage_lines.append(f"   • {r['attribute']}: Merchant does not have this column")
        else:
            coverage_lines.append(
                f"   • {r['attribute']}: {r['coverage_pct']:.1f}% coverage "
                f"({r['skus_missing']:,} SKUs missing, need {r['threshold']}%)"
            )
    for r in warning_attrs:
        coverage_lines.append(
            f"   • {r['attribute']}: {r['coverage_pct']:.1f}% coverage "
            f"({r['skus_missing']:,} SKUs missing, need {r['threshold']}%)"
        )

    # UPC soft flag — note separately regardless of pass/fail status
    upc_result = next((r for r in results if r["attribute"] == "UPC"), None)
    if upc_result and upc_result["status"] not in ("PASS", "N/A"):
        upc_coverage = upc_result["coverage_pct"]
        upc_missing  = upc_result["skus_missing"]
        coverage_lines.append(
            f"   • UPC: {upc_coverage:.1f}% coverage ({upc_missing:,} SKUs missing) — "
            f"please confirm if this coverage rate is expected for this merchant"
        )

    # --- Item name quality lines ---
    iq_lines = []
    if iq and iq.get("skus_with_issues", 0) > 0:
        iq_lines.append(
            f"   • {iq['skus_with_issues']:,} of {iq['total_skus']:,} SKUs "
            f"have item name issues ({iq['issue_pct']*100:.1f}%)"
        )
        issue_label_map = {
            "variant_in_parentheses":       "variant/color in trailing parentheses",
            "brand_missing_from_name":      "SKUs missing brand from item name",
            "variant_missing_from_name":    "SKUs missing variant from item name",
            "size_missing_from_name":       "SKUs missing size from item name",
        }
        for issue_type, count in sorted(
            iq.get("issue_type_counts", {}).items(), key=lambda x: -x[1]
        ):
            label = issue_label_map.get(issue_type, issue_type.replace("_", " "))
            iq_lines.append(f"      • {count:,} {label}")
    elif iq:
        iq_lines.append("   • No item name issues detected")

    # --- Duplicate lines ---
    dupe_lines = []
    if dupes and dupes.get("duplicate_skus", 0) > 0:
        dupe_lines.append(
            f"   • {dupes['duplicate_skus']:,} true duplicate SKUs across "
            f"{dupes['duplicate_groups']:,} groups"
        )
    else:
        dupe_lines.append("   • No true duplicates detected")

    # --- Qualitative notes lines ---
    notes_lines = []
    if notes.strip():
        for line in notes.strip().splitlines():
            notes_lines.append(line)

    # --- Assemble message ---
    message_parts = []

    # Greeting
    message_parts.append(f"Hi {md['epm_name']},")
    message_parts.append(
        f"Thank you for submitting {md['merchant_name']} "
        f"(Biz ID: {md['merchant_biz_id']}) for Green Pipeline review. "
        f"Below is a summary of the call-outs I found within the data file. "
        f"Please see the GP Doc for examples of all call-outs."
    )

    # Overall status
    message_parts.append(f"Overall Status: {verdict}")

    # Coverage
    message_parts.append("Attribute Coverage:")
    if coverage_lines:
        message_parts.extend(coverage_lines)
    else:
        message_parts.append(f"   • All {len(passed_attrs)} P0 attributes at or above threshold")

    # Item name quality
    if iq is not None:
        message_parts.append("Item Name Quality:")
        message_parts.extend(iq_lines)

    # Duplicates
    if dupes is not None:
        message_parts.append("Duplicate Detection:")
        message_parts.extend(dupe_lines)

    # Additional notes
    if notes_lines:
        message_parts.append("Additional Observations:")
        message_parts.extend(notes_lines)

    full_message = "\n\n".join(message_parts)

    # Display the message
    st.markdown("#### Preview:")
    st.markdown(
        f'<div style="background-color:#f8f8f8;padding:1.5rem;border-radius:8px;border:1px solid #e0e0e0;font-family:monospace;white-space:pre-wrap;">'
        f'{full_message}'
        f'</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    # Copy button
    st.markdown("#### 📋 Copy to Clipboard")
    st.text_area(
        "Message (click to select all, then copy)",
        value=full_message,
        height=300,
        label_visibility="collapsed"
    )

    # Navigation
    st.markdown("---")
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("⬅️ Back", use_container_width=True):
            st.session_state.step = 5
            st.rerun()
    with col2:
        if st.button("🔄 Start New Assessment", use_container_width=True, type="primary"):
            reset_assessment()
            st.rerun()


if __name__ == "__main__":
    main()
