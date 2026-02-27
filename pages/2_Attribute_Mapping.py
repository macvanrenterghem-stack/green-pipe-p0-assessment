"""
Attribute Mapping Page - Interactive flow for EPMs to map merchant data columns to Green Pipe attributes
"""
import streamlit as st
import pandas as pd
from pathlib import Path
import json
from datetime import datetime

from utils.attribute_loader import AttributeLoader

# Page configuration
st.set_page_config(
    page_title="Attribute Mapping",
    page_icon="🗺️",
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

    .stButton>button {
        background-color: #FFFFFF !important;
        color: #191919 !important;
        border: 2px solid #E8E8E8 !important;
        border-radius: 1000px !important;
        font-weight: 600 !important;
        padding: 0.75rem 1.5rem !important;
    }
    .stButton>button:hover {
        border-color: #eb1700 !important;
        color: #eb1700 !important;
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

    .p1-badge {
        background-color: #6B6B6B;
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

    .info-box {
        background-color: #e3f2fd;
        border-left: 4px solid #1976d2;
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

    .step-indicator {
        background-color: #eb1700;
        color: white;
        width: 2rem;
        height: 2rem;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        margin-right: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'mapping_step' not in st.session_state:
    st.session_state.mapping_step = 1
if 'selected_category' not in st.session_state:
    st.session_state.selected_category = None
if 'p0_mappings' not in st.session_state:
    st.session_state.p0_mappings = {}
if 'p1_mappings' not in st.session_state:
    st.session_state.p1_mappings = {}
if 'mx_columns' not in st.session_state:
    st.session_state.mx_columns = []
if 'uploaded_data' not in st.session_state:
    st.session_state.uploaded_data = None

# Load attribute data
SOT_PATH = Path(__file__).parent.parent / "data" / "Green Pipe Attribute SOT.xlsx"

try:
    loader = AttributeLoader(str(SOT_PATH))
except FileNotFoundError:
    st.error(f"⚠️ Green Pipe Attribute SOT.xlsx not found at: {SOT_PATH}")
    st.info("Please ensure the Excel file is in the 'data' folder.")
    st.stop()


def main():
    """Main application flow"""

    # Header
    st.markdown("# 🗺️ Attribute Mapping Flow")
    st.markdown("Map merchant catalog columns to Green Pipe attributes")
    st.markdown("---")

    # Progress indicator
    col1, col2, col3 = st.columns(3)
    with col1:
        step_class = "step-indicator" if st.session_state.mapping_step >= 1 else "step-indicator-inactive"
        st.markdown(f'<div style="text-align: center;"><span class="{step_class}">1</span><br><strong>Category</strong></div>', unsafe_allow_html=True)
    with col2:
        step_class = "step-indicator" if st.session_state.mapping_step >= 2 else "step-indicator-inactive"
        st.markdown(f'<div style="text-align: center;"><span class="{step_class}">2</span><br><strong>P0 Attributes</strong></div>', unsafe_allow_html=True)
    with col3:
        step_class = "step-indicator" if st.session_state.mapping_step >= 3 else "step-indicator-inactive"
        st.markdown(f'<div style="text-align: center;"><span class="{step_class}">3</span><br><strong>P1 Attributes</strong></div>', unsafe_allow_html=True)

    st.markdown("---")

    # Step routing
    if st.session_state.mapping_step == 1:
        step_1_category_selection()
    elif st.session_state.mapping_step == 2:
        step_2_p0_mapping()
    elif st.session_state.mapping_step == 3:
        step_3_p1_mapping()


def step_1_category_selection():
    """Step 1: Ask EPM to select category"""

    st.markdown("## Step 1: Select Category")
    st.markdown("What category does this merchant's data likely fall into?")

    # File upload first
    st.markdown("### Upload Merchant Data")
    uploaded_file = st.file_uploader(
        "Upload merchant catalog CSV file",
        type=['csv'],
        help="Upload the merchant's data file to preview columns"
    )

    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.session_state.uploaded_data = df
            st.session_state.mx_columns = ['[Do Not Map]'] + df.columns.tolist()

            st.success(f"✅ Loaded {len(df)} rows with {len(df.columns)} columns")

            with st.expander("📋 Preview Data"):
                st.dataframe(df.head(10), use_container_width=True)

        except Exception as e:
            st.error(f"Error loading file: {str(e)}")
            return

    # Category selection
    st.markdown("### Select Product Category")

    categories = loader.get_categories()
    category_options = sorted(categories) + ["Other / New Category"]

    selected = st.selectbox(
        "Choose the category",
        options=category_options,
        index=None,
        placeholder="Select a category..."
    )

    if selected == "Other / New Category":
        st.warning("⚠️ Custom category selected. You will need to manually specify attributes.")
        custom_category = st.text_input("Enter custom category name:")
        if custom_category:
            st.session_state.selected_category = custom_category
    elif selected:
        st.session_state.selected_category = selected

    # Show info about selected category
    if st.session_state.selected_category and st.session_state.selected_category != "Other / New Category":
        with st.expander(f"ℹ️ About {st.session_state.selected_category} Category"):
            p0_attrs = loader.get_p0_attributes(st.session_state.selected_category)
            st.markdown(f"**P0 Attributes (Required):** {len(p0_attrs)}")
            st.markdown("These attributes are required for the pipeline to build successfully.")

    # Navigation
    st.markdown("---")
    if st.session_state.selected_category and uploaded_file is not None:
        if st.button("Next: Map P0 Attributes →", type="primary"):
            st.session_state.mapping_step = 2
            st.rerun()
    else:
        st.info("📌 Please upload a file and select a category to continue.")


def step_2_p0_mapping():
    """Step 2: Map P0 attributes"""

    st.markdown(f"## Step 2: Map P0 Attributes for {st.session_state.selected_category}")

    st.markdown("""
    <div class="warning-box">
        <strong>⚠️ IMPORTANT:</strong> P0 attributes are <strong>REQUIRED</strong> for the pipeline to build.
        <br>Unmapped P0 attributes will cause a pipeline failure.
    </div>
    """, unsafe_allow_html=True)

    # Get P0 attributes for selected category
    p0_attrs = loader.get_p0_attributes(st.session_state.selected_category)

    if not p0_attrs:
        st.warning("No P0 attributes found for this category.")
        p0_attrs = []

    st.markdown(f"### {len(p0_attrs)} Required Attributes")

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
            st.caption(f"Data Type: **{details['data_type']}** | Type: **{details['attribute_type']}**")

        with col2:
            current_mapping = st.session_state.p0_mappings.get(attr, '[Do Not Map]')
            selected_col = st.selectbox(
                "Map to merchant column:",
                options=st.session_state.mx_columns,
                index=st.session_state.mx_columns.index(current_mapping) if current_mapping in st.session_state.mx_columns else 0,
                key=f"p0_{attr}",
                label_visibility="collapsed"
            )
            st.session_state.p0_mappings[attr] = selected_col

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
        if st.button("← Back"):
            st.session_state.mapping_step = 1
            st.rerun()
    with col2:
        if st.button("Next: Map P1 Attributes (Optional) →", type="primary"):
            st.session_state.mapping_step = 3
            st.rerun()


def step_3_p1_mapping():
    """Step 3: Map P1 attributes (optional)"""

    st.markdown(f"## Step 3: Map P1 Attributes for {st.session_state.selected_category}")

    st.markdown("""
    <div class="info-box">
        <strong>ℹ️ Optional Attributes:</strong> P1 attributes are <strong>not required</strong> but improve data quality.
        <br>These help enhance the merchant's catalog and user experience.
    </div>
    """, unsafe_allow_html=True)

    # Get P1 attributes
    p1_attrs_df = loader.get_p1_attributes(st.session_state.selected_category)

    st.markdown(f"### {len(p1_attrs_df)} Optional Attributes Available")

    # Search/filter
    search = st.text_input("🔍 Search attributes", placeholder="Type to filter...")

    if search:
        p1_attrs_df = p1_attrs_df[
            p1_attrs_df['catalog_name'].str.contains(search, case=False, na=False) |
            p1_attrs_df['definition'].str.contains(search, case=False, na=False)
        ]

    st.markdown(f"Showing {len(p1_attrs_df)} attributes")

    # Create mapping interface
    mapped_count = 0

    for idx, row in p1_attrs_df.iterrows():
        attr_name = row['catalog_name'] if pd.notna(row['catalog_name']) else row['nexla_name']

        st.markdown(f'<div class="attribute-card">', unsafe_allow_html=True)
        col1, col2 = st.columns([3, 2])

        with col1:
            st.markdown(f"**{attr_name}** <span class='p1-badge'>P1 - OPTIONAL</span>", unsafe_allow_html=True)
            if pd.notna(row['definition']) and row['definition'] != 'No definition available':
                st.caption(str(row['definition'])[:200] + ('...' if len(str(row['definition'])) > 200 else ''))
            data_type = row['data_type'] if pd.notna(row['data_type']) else 'String'
            attr_type = row['attribute_type'] if pd.notna(row['attribute_type']) else 'N/A'
            st.caption(f"Data Type: **{data_type}** | Type: **{attr_type}**")

        with col2:
            current_mapping = st.session_state.p1_mappings.get(attr_name, '[Do Not Map]')
            selected_col = st.selectbox(
                "Map to merchant column:",
                options=st.session_state.mx_columns,
                index=st.session_state.mx_columns.index(current_mapping) if current_mapping in st.session_state.mx_columns else 0,
                key=f"p1_{attr_name}",
                label_visibility="collapsed"
            )
            st.session_state.p1_mappings[attr_name] = selected_col

            if selected_col != '[Do Not Map]':
                mapped_count += 1

        st.markdown('</div>', unsafe_allow_html=True)

    # Summary
    st.markdown("---")
    st.markdown("### 📊 Mapping Summary")

    col1, col2, col3 = st.columns(3)
    with col1:
        p0_mapped = sum(1 for v in st.session_state.p0_mappings.values() if v != '[Do Not Map]')
        p0_total = len(st.session_state.p0_mappings)
        st.metric("P0 Attributes Mapped", f"{p0_mapped}/{p0_total}")
    with col2:
        st.metric("P1 Attributes Mapped", f"{mapped_count}/{len(p1_attrs_df)}")
    with col3:
        total_mapped = p0_mapped + mapped_count
        st.metric("Total Mapped", total_mapped)

    # Export mapping
    st.markdown("---")
    st.markdown("### 💾 Export Mapping Configuration")

    if st.button("📥 Download Mapping JSON", type="primary"):
        mapping_config = {
            "metadata": {
                "category": st.session_state.selected_category,
                "created_at": datetime.now().isoformat(),
                "total_p0_mapped": p0_mapped,
                "total_p1_mapped": mapped_count
            },
            "p0_mappings": {k: v for k, v in st.session_state.p0_mappings.items() if v != '[Do Not Map]'},
            "p1_mappings": {k: v for k, v in st.session_state.p1_mappings.items() if v != '[Do Not Map]'}
        }

        json_str = json.dumps(mapping_config, indent=2)
        st.download_button(
            label="Download JSON",
            data=json_str,
            file_name=f"attribute_mapping_{st.session_state.selected_category}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )

    # Navigation
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 3])
    with col1:
        if st.button("← Back"):
            st.session_state.mapping_step = 2
            st.rerun()
    with col2:
        if st.button("🔄 Start Over"):
            for key in ['mapping_step', 'selected_category', 'p0_mappings', 'p1_mappings', 'mx_columns', 'uploaded_data']:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()


if __name__ == "__main__":
    main()
