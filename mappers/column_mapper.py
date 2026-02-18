"""
Column mapping utilities for interactive merchant-to-DoorDash field mapping
"""
import streamlit as st
from typing import List, Dict, Optional
import pandas as pd

from core.csv_processor import CSVProcessor
from validators.validation_engine import ValidationEngine
import config


class ColumnMapper:
    """Handles interactive column mapping in Streamlit"""

    def __init__(self, integration_type: str, vertical: Optional[str] = None):
        """
        Initialize column mapper

        Args:
            integration_type: Merchant integration type
            vertical: Business vertical (optional)
        """
        self.integration_type = integration_type
        self.vertical = vertical
        self.validation_engine = ValidationEngine(integration_type, vertical)

    def render_mapping_interface(
        self,
        merchant_columns: List[str],
        data_preview: pd.DataFrame
    ) -> Dict[str, str]:
        """
        Render interactive column mapping interface in Streamlit

        Args:
            merchant_columns: List of column names from merchant CSV
            data_preview: Preview of data for showing sample values

        Returns:
            Dictionary mapping DoorDash fields to merchant columns
        """
        st.markdown("### 🔗 Column Mapping")
        st.markdown(
            "Map your merchant columns to DoorDash fields. "
            "**Required fields** are marked with ⭐. "
            "The system will suggest matches, but please verify they are correct."
        )

        # Get suggested mappings
        required_fields = self.validation_engine.get_required_fields()
        optional_fields = self.validation_engine.get_optional_fields()

        # Get suggestions from CSV processor
        all_doordash_fields = required_fields + optional_fields
        suggestions = CSVProcessor.suggest_column_mapping(
            merchant_columns,
            all_doordash_fields
        )

        # Store mappings in session state
        if 'column_mappings' not in st.session_state:
            st.session_state.column_mappings = suggestions.copy()

        # Render mapping interface
        mappings = {}

        st.markdown("#### Required Fields ⭐")
        for field_name in required_fields:
            field_config = config.DOORDASH_FIELDS[field_name]
            mappings[field_name] = self._render_field_mapping(
                field_name=field_name,
                field_display_name=field_config["display_name"],
                field_description=field_config["description"],
                merchant_columns=merchant_columns,
                suggested_column=st.session_state.column_mappings.get(field_name),
                data_preview=data_preview,
                is_required=True
            )

        st.markdown("---")
        st.markdown("#### Optional Fields")
        with st.expander("📋 Map Optional Fields (Recommended)", expanded=False):
            for field_name in optional_fields:
                if field_name in config.DOORDASH_FIELDS:
                    field_config = config.DOORDASH_FIELDS[field_name]
                    mappings[field_name] = self._render_field_mapping(
                        field_name=field_name,
                        field_display_name=field_config["display_name"],
                        field_description=field_config["description"],
                        merchant_columns=merchant_columns,
                        suggested_column=st.session_state.column_mappings.get(field_name),
                        data_preview=data_preview,
                        is_required=False
                    )

        return mappings

    def _render_field_mapping(
        self,
        field_name: str,
        field_display_name: str,
        field_description: str,
        merchant_columns: List[str],
        suggested_column: Optional[str],
        data_preview: pd.DataFrame,
        is_required: bool
    ) -> Optional[str]:
        """
        Render a single field mapping selector

        Args:
            field_name: DoorDash field name
            field_display_name: Display name
            field_description: Field description
            merchant_columns: Available merchant columns
            suggested_column: Suggested mapping
            data_preview: Preview data
            is_required: Whether field is required

        Returns:
            Selected merchant column or None
        """
        col1, col2, col3 = st.columns([2, 2, 1])

        with col1:
            # Field label
            label = f"{'⭐ ' if is_required else ''}{field_display_name}"
            st.markdown(f"**{label}**")
            st.caption(field_description)

        with col2:
            # Dropdown for merchant column selection
            options = ["(Skip this field)"] + merchant_columns

            # Set default index based on suggestion
            default_index = 0
            if suggested_column and suggested_column in merchant_columns:
                default_index = options.index(suggested_column)

            selected = st.selectbox(
                label=f"Map to merchant column:",
                options=options,
                index=default_index,
                key=f"mapping_{field_name}",
                label_visibility="collapsed"
            )

            # Update session state
            if selected != "(Skip this field)":
                st.session_state.column_mappings[field_name] = selected
                result = selected
            else:
                if field_name in st.session_state.column_mappings:
                    del st.session_state.column_mappings[field_name]
                result = None

        with col3:
            # Show sample values
            if result and result in data_preview.columns:
                samples = CSVProcessor.get_column_sample_values(data_preview, result, limit=3)
                if samples:
                    sample_text = "\n".join([f"• {s}" for s in samples[:3]])
                    st.caption(f"Samples:\n{sample_text}")

        return result

    def validate_mappings(self, mappings: Dict[str, str]) -> tuple[bool, List[str]]:
        """
        Validate that all required fields are mapped

        Args:
            mappings: Current column mappings

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        required_fields = self.validation_engine.get_required_fields()

        for field_name in required_fields:
            if field_name not in mappings or mappings[field_name] is None:
                field_config = config.DOORDASH_FIELDS[field_name]
                errors.append(
                    f"Required field **{field_config['display_name']}** is not mapped"
                )

        is_valid = len(errors) == 0
        return is_valid, errors

    def get_mapping_summary(self, mappings: Dict[str, str]) -> Dict:
        """
        Get summary of column mappings

        Args:
            mappings: Column mappings

        Returns:
            Dictionary with mapping statistics
        """
        required_fields = self.validation_engine.get_required_fields()
        optional_fields = self.validation_engine.get_optional_fields()

        required_mapped = sum(1 for f in required_fields if f in mappings and mappings[f] is not None)
        optional_mapped = sum(1 for f in optional_fields if f in mappings and mappings[f] is not None)

        return {
            "total_required": len(required_fields),
            "required_mapped": required_mapped,
            "total_optional": len(optional_fields),
            "optional_mapped": optional_mapped,
            "all_required_mapped": required_mapped == len(required_fields)
        }
