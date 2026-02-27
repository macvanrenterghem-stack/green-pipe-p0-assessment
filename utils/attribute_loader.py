"""
Attribute Loader - Loads and processes Green Pipe Attribute SOT data
"""
import pandas as pd
from pathlib import Path
from typing import Dict, List, Tuple


class AttributeLoader:
    """Loads and provides access to P0 and P1 attributes from the SOT Excel file"""

    def __init__(self, excel_path: str):
        """
        Initialize the loader with the Excel file path

        Args:
            excel_path: Path to the Green Pipe Attribute SOT.xlsx file
        """
        self.excel_path = Path(excel_path)
        if not self.excel_path.exists():
            raise FileNotFoundError(f"Excel file not found: {excel_path}")

        self._load_data()

    def _load_data(self):
        """Load both tabs from the Excel file"""
        # Load P0A SOT by Category tab
        self.p0_df = pd.read_excel(self.excel_path, sheet_name='P0A SOT by Category', header=0)

        # Load Attribute Data tab (header is on row 3, 0-indexed)
        self.attr_df = pd.read_excel(self.excel_path, sheet_name='Attribute Data', header=3)

    def get_categories(self) -> List[str]:
        """
        Get list of all categories from P0A SOT tab

        Returns:
            List of category names
        """
        # Column C (index 2) contains L1 categories
        categories = self.p0_df.iloc[:, 2].dropna().unique().tolist()
        # Remove 'L1' header if present
        return [cat for cat in categories if cat != 'L1']

    def get_p0_attributes(self, category: str) -> List[str]:
        """
        Get P0 attributes for a specific category

        Args:
            category: The category name (e.g., 'Alcohol', 'Bakery')

        Returns:
            List of P0 attribute names
        """
        # Filter for the category
        category_rows = self.p0_df[self.p0_df.iloc[:, 2] == category]

        if category_rows.empty:
            return []

        # Get P0 attributes from Column E (index 4)
        p0_string = category_rows.iloc[0, 4]

        if pd.isna(p0_string):
            return []

        # Split by comma and clean
        return [attr.strip() for attr in str(p0_string).split(',')]

    def get_enabled_attributes(self) -> pd.DataFrame:
        """
        Get all enabled attributes from Attribute Data tab

        Returns:
            DataFrame with columns: catalog_name, data_type, attribute_type
        """
        # Filter for enabled attributes (Column H, index 7)
        enabled = self.attr_df[self.attr_df.iloc[:, 7] == 'Enabled'].copy()

        # Extract relevant columns
        result = pd.DataFrame({
            'catalog_name': enabled.iloc[:, 1],  # Column B - Catalog Attribute Name
            'nexla_name': enabled.iloc[:, 3],    # Column D - Nexla Attribute Name
            'data_type': enabled.iloc[:, 5],     # Column F - Data Type
            'attribute_type': enabled.iloc[:, 6], # Column G - Attribute Type
            'definition': enabled.iloc[:, 4],    # Column E - Attribute Definition
        })

        return result.reset_index(drop=True)

    def get_p1_attributes(self, category: str) -> pd.DataFrame:
        """
        Get P1 attributes for a category (enabled but not P0)

        Args:
            category: The category name

        Returns:
            DataFrame with P1 attributes and their metadata
        """
        # Get P0 attributes for this category
        p0_attrs = set(self.get_p0_attributes(category))

        # Get all enabled attributes
        enabled_attrs = self.get_enabled_attributes()

        # Filter out P0 attributes to get P1s
        # Match on catalog_name or nexla_name
        p1_attrs = enabled_attrs[
            ~enabled_attrs['catalog_name'].isin(p0_attrs) &
            ~enabled_attrs['nexla_name'].isin(p0_attrs)
        ].copy()

        return p1_attrs

    def get_attribute_details(self, attribute_name: str) -> Dict[str, str]:
        """
        Get detailed information about a specific attribute

        Args:
            attribute_name: The attribute name to look up

        Returns:
            Dictionary with attribute details
        """
        # Try to find in enabled attributes
        enabled = self.get_enabled_attributes()

        # Match on either catalog_name or nexla_name
        match = enabled[
            (enabled['catalog_name'] == attribute_name) |
            (enabled['nexla_name'] == attribute_name)
        ]

        if match.empty:
            return {
                'catalog_name': attribute_name,
                'data_type': 'Unknown',
                'attribute_type': 'Unknown',
                'definition': 'No definition available'
            }

        row = match.iloc[0]
        return {
            'catalog_name': row['catalog_name'] if pd.notna(row['catalog_name']) else attribute_name,
            'nexla_name': row['nexla_name'] if pd.notna(row['nexla_name']) else '',
            'data_type': row['data_type'] if pd.notna(row['data_type']) else 'String',
            'attribute_type': row['attribute_type'] if pd.notna(row['attribute_type']) else 'N/A',
            'definition': row['definition'] if pd.notna(row['definition']) else 'No definition available'
        }
