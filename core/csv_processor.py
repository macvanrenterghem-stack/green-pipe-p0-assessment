"""
CSV processing utilities for reading and validating merchant catalog data
"""
import csv
import io
from typing import List, Dict, Any, Optional, BinaryIO
import pandas as pd
from pathlib import Path

import config


class CSVProcessor:
    """Handles CSV file reading, validation, and preview"""

    @staticmethod
    def read_csv_from_upload(uploaded_file) -> pd.DataFrame:
        """
        Read CSV from Streamlit uploaded file object

        Args:
            uploaded_file: Streamlit UploadedFile object

        Returns:
            pandas DataFrame
        """
        try:
            # Try reading with utf-8-sig to handle BOM
            df = pd.read_csv(uploaded_file, encoding='utf-8-sig')
            return df
        except UnicodeDecodeError:
            # Fallback to latin-1 if utf-8 fails
            uploaded_file.seek(0)
            df = pd.read_csv(uploaded_file, encoding='latin-1')
            return df
        except Exception as e:
            raise ValueError(f"Error reading CSV file: {str(e)}")

    @staticmethod
    def read_csv_from_path(file_path: Path) -> pd.DataFrame:
        """
        Read CSV from file path

        Args:
            file_path: Path to CSV file

        Returns:
            pandas DataFrame
        """
        try:
            df = pd.read_csv(file_path, encoding='utf-8-sig')
            return df
        except UnicodeDecodeError:
            df = pd.read_csv(file_path, encoding='latin-1')
            return df
        except Exception as e:
            raise ValueError(f"Error reading CSV file: {str(e)}")

    @staticmethod
    def get_preview(df: pd.DataFrame, max_rows: int = config.MAX_PREVIEW_ROWS) -> pd.DataFrame:
        """
        Get a preview of the dataframe

        Args:
            df: Input DataFrame
            max_rows: Maximum number of rows to return

        Returns:
            DataFrame with limited rows
        """
        return df.head(max_rows)

    @staticmethod
    def get_column_names(df: pd.DataFrame) -> List[str]:
        """
        Get list of column names from DataFrame

        Args:
            df: Input DataFrame

        Returns:
            List of column names
        """
        return df.columns.tolist()

    @staticmethod
    def get_basic_stats(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Get basic statistics about the DataFrame

        Args:
            df: Input DataFrame

        Returns:
            Dictionary with stats
        """
        return {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "column_names": df.columns.tolist(),
            "memory_usage_mb": df.memory_usage(deep=True).sum() / 1024 / 1024,
            "has_duplicates": df.duplicated().any(),
            "duplicate_count": df.duplicated().sum()
        }

    @staticmethod
    def validate_csv_structure(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate basic CSV structure

        Args:
            df: Input DataFrame

        Returns:
            Dictionary with validation results
        """
        issues = []

        # Check if DataFrame is empty
        if df.empty:
            issues.append("CSV file is empty")

        # Check for unnamed columns
        unnamed_cols = [col for col in df.columns if 'Unnamed' in str(col)]
        if unnamed_cols:
            issues.append(f"Found unnamed columns: {unnamed_cols}")

        # Check for duplicate column names
        if df.columns.duplicated().any():
            duplicate_cols = df.columns[df.columns.duplicated()].tolist()
            issues.append(f"Found duplicate column names: {duplicate_cols}")

        # Check for completely empty columns
        empty_cols = df.columns[df.isnull().all()].tolist()
        if empty_cols:
            issues.append(f"Found completely empty columns: {empty_cols}")

        return {
            "is_valid": len(issues) == 0,
            "issues": issues,
            "total_rows": len(df),
            "total_columns": len(df.columns)
        }

    @staticmethod
    def clean_column_name(column_name: str) -> str:
        """
        Clean a column name for consistent matching

        Args:
            column_name: Original column name

        Returns:
            Cleaned column name (lowercase, trimmed)
        """
        return column_name.strip().lower()

    @staticmethod
    def suggest_column_mapping(
        merchant_columns: List[str],
        doordash_fields: List[str]
    ) -> Dict[str, Optional[str]]:
        """
        Suggest column mappings using fuzzy matching

        Args:
            merchant_columns: List of merchant column names
            doordash_fields: List of DoorDash field names

        Returns:
            Dictionary mapping DoorDash fields to suggested merchant columns
        """
        from difflib import SequenceMatcher

        def similarity(a: str, b: str) -> float:
            """Calculate similarity score between two strings"""
            return SequenceMatcher(None, a.lower(), b.lower()).ratio()

        suggestions = {}

        # Common mappings (exact or partial matches)
        common_mappings = {
            "MERCHANT_SUPPLIED_ITEM_ID": ["sku", "item_id", "product_id", "msid", "id", "merchant_supplied_item_id"],
            "UPC": ["upc", "barcode", "gtin", "ean"],
            "IMAGE_URL": ["image", "photo", "picture", "img", "image_url", "photo_url"],
            "BRAND_NAME": ["brand", "manufacturer", "brand_name"],
            "CONSUMER_FACING_ITEM_NAME": ["name", "title", "item_name", "product_name", "consumer_facing_item_name"],
            "SIZE": ["size", "dimensions", "capacity"],
            "UNIT_OF_MEASUREMENT": ["unit", "uom", "measurement", "unit_of_measure"],
            "L1_CATEGORY": ["category", "l1", "taxonomy", "department", "l1_category"],
            "PRODUCT_GROUP": ["product_group", "group", "family", "product_family"],
            "VARIANT": ["variant", "variation", "color", "style"],
            "IS_ALCOHOL": ["alcohol", "is_alcohol", "age_restricted"],
            "ADDITIONAL_IMAGE_URLS": ["additional_images", "aux_images", "image_links"],
            "SHORT_DESCRIPTION": ["description", "details", "summary", "short_description"]
        }

        for doordash_field in doordash_fields:
            best_match = None
            best_score = 0.0

            # First, try exact or common mappings
            if doordash_field in common_mappings:
                for pattern in common_mappings[doordash_field]:
                    for merchant_col in merchant_columns:
                        if pattern in merchant_col.lower():
                            suggestions[doordash_field] = merchant_col
                            break
                    if doordash_field in suggestions:
                        break

            # If no match found, try fuzzy matching
            if doordash_field not in suggestions:
                for merchant_col in merchant_columns:
                    score = similarity(doordash_field, merchant_col)
                    if score > best_score and score > 0.6:  # Threshold for fuzzy match
                        best_score = score
                        best_match = merchant_col

                if best_match:
                    suggestions[doordash_field] = best_match
                else:
                    suggestions[doordash_field] = None

        return suggestions

    @staticmethod
    def get_column_sample_values(df: pd.DataFrame, column_name: str, limit: int = 5) -> List[Any]:
        """
        Get sample values from a column (non-null)

        Args:
            df: Input DataFrame
            column_name: Column to sample
            limit: Maximum number of samples

        Returns:
            List of sample values
        """
        non_null_values = df[column_name].dropna()
        if len(non_null_values) == 0:
            return []

        return non_null_values.head(limit).tolist()

    @staticmethod
    def calculate_attribute_coverage(df: pd.DataFrame, column_name: str) -> Dict[str, Any]:
        """
        Calculate attribute coverage for a mapped column, excluding placeholder values.

        A value is considered valid (has coverage) if it is:
        - NOT null/NaN
        - NOT empty string
        - NOT starting with "default_" (case-insensitive)
        - NOT "N/A" or "none" (case-insensitive)

        Args:
            df: Input DataFrame
            column_name: Column to calculate coverage for

        Returns:
            Dictionary with:
                - coverage_count: number of rows with valid data
                - missing_count: number of rows without valid data
                - coverage_pct: coverage percentage (0.0-1.0)
                - duplicate_count: number of duplicate values (for MSID, UPC, Item Name)
        """
        total_rows = len(df)

        if column_name not in df.columns:
            return {
                'coverage_count': 0,
                'missing_count': total_rows,
                'coverage_pct': 0.0,
                'duplicate_count': 0
            }

        # Get the column data
        column_data = df[column_name].copy()

        # Convert to string for consistent checking
        column_data = column_data.astype(str)

        # Define placeholder values to exclude
        placeholder_values = ['nan', 'n/a', 'none', '']

        # Check for valid values
        def is_valid_value(value):
            """Check if a value is valid (not a placeholder)"""
            value_str = str(value).strip().lower()

            # Exclude NaN/None
            if value_str in placeholder_values:
                return False

            # Exclude values starting with "default_"
            if value_str.startswith('default_'):
                return False

            return True

        # Count valid values
        valid_mask = column_data.apply(is_valid_value)
        coverage_count = valid_mask.sum()
        missing_count = total_rows - coverage_count
        coverage_pct = coverage_count / total_rows if total_rows > 0 else 0.0

        # Calculate duplicates (only for valid values)
        valid_values = column_data[valid_mask]
        duplicate_count = 0
        if len(valid_values) > 0:
            value_counts = valid_values.value_counts()
            duplicate_count = (value_counts > 1).sum()

        return {
            'coverage_count': int(coverage_count),
            'missing_count': int(missing_count),
            'coverage_pct': float(coverage_pct),
            'duplicate_count': int(duplicate_count)
        }

    @staticmethod
    def detect_true_duplicates(
        df: pd.DataFrame,
        item_name_col: str,
        brand_col: str = None,
        variant_col: str = None,
        size_col: str = None,
        msid_col: str = None,
        brand_in_formula: bool = False,
        variant_in_formula: bool = False,
        size_in_formula: bool = False,
    ) -> dict:
        """
        Detects true duplicate SKUs by comparing a normalized uniqueness key.

        The uniqueness key is: normalized_item_name + variant_value + size_value

        normalized_item_name is the raw item name with any embedded attribute
        values stripped out (since some SKUs embed color/size in the name and
        others don't — we need to compare apples to apples).

        Stripping logic:
          - For each formula attribute (brand, variant, size) where this SKU
            has a usable value, remove that value from the item name
            (case-insensitive)
          - Strip trailing parenthetical content e.g. "(Black)" or "(Size 8)"
          - Collapse extra whitespace, commas, and punctuation artifacts
          - Lowercase and strip for comparison only (display keeps original)

        Key construction:
          - Always includes normalized_item_name
          - Includes variant column value if variant_in_formula (null → "__NULL__")
          - Includes size column value if size_in_formula (null → "__NULL__")
          - Includes brand column value if brand_in_formula (null → "__NULL__")

        Two SKUs with the same key are true duplicates.
        SKUs where item name is blank/null are excluded from dupe detection.
        """
        import re

        def is_usable(val):
            if pd.isna(val):
                return False
            s = str(val).strip()
            if s == "" or s.lower() in ("n/a", "none"):
                return False
            if s.lower().startswith("default_"):
                return False
            return True

        def normalize_name(name, brand_val, variant_val, size_val):
            """
            Strip embedded attribute values from item name for comparison.
            Returns lowercased, whitespace-collapsed string.
            """
            n = str(name).strip()

            # Strip trailing parenthetical content
            n = re.sub(r'\s*\([^)]*\)\s*', '', n)

            # Strip each attribute value if usable (case-insensitive)
            for val in [brand_val, variant_val, size_val]:
                if val and is_usable(val):
                    escaped = re.escape(str(val).strip())
                    n = re.sub(escaped, '', n, flags=re.IGNORECASE)

            # Clean up punctuation artifacts and collapse whitespace
            n = re.sub(r'[,\-/]+\s*', '', n)   # trailing punctuation
            n = re.sub(r'^\s*[,\-/]+', '', n)    # leading punctuation
            n = re.sub(r'\s{2,}', ' ', n)         # multiple spaces
            return n.strip().lower()

        def key_val(val):
            """Return the value for keying, or __NULL__ if not usable."""
            return str(val).strip().lower() if is_usable(val) else "__NULL__"

        # Filter to rows with usable item names
        mask = df[item_name_col].apply(is_usable)
        working = df[mask].copy()
        total_skus = len(working)

        if total_skus == 0:
            return {
                "total_skus": 0,
                "duplicate_skus": 0,
                "duplicate_groups": 0,
                "duplicate_pct": 0.0,
                "groups": [],
            }

        # Build uniqueness key for each SKU
        keys = []
        for _, row in working.iterrows():
            b_val = row[brand_col]   if brand_col   and brand_col   in working.columns else None
            v_val = row[variant_col] if variant_col and variant_col in working.columns else None
            s_val = row[size_col]    if size_col    and size_col    in working.columns else None
            msid  = str(row[msid_col]).strip() if msid_col and msid_col in working.columns else "N/A"

            norm_name = normalize_name(
                row[item_name_col],
                b_val if brand_in_formula else None,
                v_val if variant_in_formula else None,
                s_val if size_in_formula else None,
            )

            key_parts = [norm_name]
            if brand_in_formula:
                key_parts.append(f"brand={key_val(b_val)}")
            if variant_in_formula:
                key_parts.append(f"variant={key_val(v_val)}")
            if size_in_formula:
                key_parts.append(f"size={key_val(s_val)}")

            composite_key = " | ".join(key_parts)

            keys.append({
                "msid":           msid,
                "item_name":      str(row[item_name_col]).strip(),
                "brand_value":    str(b_val).strip() if is_usable(b_val) else "",
                "variant_value":  str(v_val).strip() if is_usable(v_val) else "",
                "size_value":     str(s_val).strip() if is_usable(s_val) else "",
                "composite_key":  composite_key,
                "normalized_name": norm_name,
            })

        keys_df = pd.DataFrame(keys)

        # Find groups with more than 1 SKU sharing the same key
        group_counts = keys_df.groupby("composite_key").size()
        dupe_keys = group_counts[group_counts > 1].index

        groups = []
        for key in dupe_keys:
            group_rows = keys_df[keys_df["composite_key"] == key].to_dict("records")
            groups.append({
                "composite_key": key,
                "sku_count": len(group_rows),
                "skus": group_rows,
            })

        # Sort by group size descending so worst offenders appear first
        groups.sort(key=lambda g: g["sku_count"], reverse=True)

        duplicate_skus = sum(g["sku_count"] for g in groups)

        return {
            "total_skus":      total_skus,
            "duplicate_skus":  duplicate_skus,
            "duplicate_groups": len(groups),
            "duplicate_pct":   duplicate_skus / total_skus if total_skus > 0 else 0.0,
            "groups":          groups,
        }
