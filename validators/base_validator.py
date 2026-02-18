"""
Base validator class - abstract interface for all validators
"""
from abc import ABC, abstractmethod
from typing import Tuple, List
import pandas as pd

from core.models import ValidationResult, ValidationStatus, DoorDashField
import config


class BaseValidator(ABC):
    """Abstract base class for all validators"""

    def __init__(self, field_config: DoorDashField):
        """
        Initialize validator with field configuration

        Args:
            field_config: DoorDashField configuration
        """
        self.field_config = field_config

    @abstractmethod
    def validate(self, data: pd.DataFrame, column_name: str) -> ValidationResult:
        """
        Validate a column in the data

        Args:
            data: Full DataFrame
            column_name: Name of column to validate

        Returns:
            ValidationResult with coverage, status, issues, recommendations
        """
        pass

    def calculate_coverage(self, data: pd.Series) -> Tuple[float, int, int]:
        """
        Calculate coverage percentage for a column

        Args:
            data: Pandas Series (column data)

        Returns:
            Tuple of (coverage_pct, skus_with_data, skus_missing_data)
        """
        total = len(data)
        if total == 0:
            return 0.0, 0, 0

        # Count non-null and non-empty values
        non_null = data.notna().sum()
        non_empty = (data.astype(str).str.strip() != "").sum()

        # Count as "with data" only if non-null AND non-empty
        valid_count = min(non_null, non_empty)

        # Filter out default/placeholder values
        valid_data = data[data.notna()]
        for default_value in config.DEFAULT_VALUES:
            valid_data = valid_data[~valid_data.astype(str).str.lower().str.contains(default_value, na=False)]

        final_valid_count = len(valid_data)
        coverage_pct = (final_valid_count / total) * 100

        return coverage_pct, final_valid_count, total - final_valid_count

    def check_duplicates(self, data: pd.Series) -> Tuple[int, List[str]]:
        """
        Check for duplicate values in a column

        Args:
            data: Pandas Series (column data)

        Returns:
            Tuple of (duplicate_count, sample_duplicates)
        """
        # Remove null/empty values before checking
        clean_data = data[data.notna() & (data.astype(str).str.strip() != "")]

        if len(clean_data) == 0:
            return 0, []

        duplicates = clean_data[clean_data.duplicated(keep=False)]
        duplicate_count = len(duplicates)

        # Get sample duplicate values
        sample_duplicates = duplicates.unique().tolist()[:5]

        return duplicate_count, [str(val) for val in sample_duplicates]

    def get_sample_bad_data(self, data: pd.Series, limit: int = 5) -> List[str]:
        """
        Get sample values that are considered "bad"
        (null, empty, or default values)

        Args:
            data: Pandas Series (column data)
            limit: Maximum number of samples

        Returns:
            List of sample bad values
        """
        bad_samples = []

        # Null values
        null_mask = data.isna()
        if null_mask.any():
            bad_samples.append("(empty/null)")

        # Default values
        for default_value in config.DEFAULT_VALUES[:3]:  # Check first 3 common defaults
            default_mask = data.astype(str).str.lower().str.contains(default_value, na=False)
            if default_mask.any():
                samples = data[default_mask].head(1).tolist()
                if samples:
                    bad_samples.append(str(samples[0]))

        return bad_samples[:limit]

    def get_sample_good_data(self, data: pd.Series, limit: int = 5) -> List[str]:
        """
        Get sample values that are considered "good"

        Args:
            data: Pandas Series (column data)
            limit: Maximum number of samples

        Returns:
            List of sample good values
        """
        # Filter out null, empty, and default values
        good_data = data[data.notna() & (data.astype(str).str.strip() != "")]

        for default_value in config.DEFAULT_VALUES:
            good_data = good_data[~good_data.astype(str).str.lower().str.contains(default_value, na=False)]

        if len(good_data) == 0:
            return []

        samples = good_data.head(limit).tolist()
        return [str(val) for val in samples]

    def determine_status(
        self,
        coverage_pct: float,
        min_coverage: float,
        has_critical_issues: bool = False
    ) -> ValidationStatus:
        """
        Determine validation status based on coverage and issues

        Args:
            coverage_pct: Actual coverage percentage
            min_coverage: Minimum required coverage
            has_critical_issues: Whether critical issues were found

        Returns:
            ValidationStatus (PASS, FAIL, WARNING)
        """
        if has_critical_issues:
            return ValidationStatus.FAIL

        if min_coverage is None:
            # For fields without coverage requirements
            return ValidationStatus.PASS

        if coverage_pct >= min_coverage:
            return ValidationStatus.PASS
        elif coverage_pct >= min_coverage * 0.9:  # Within 10% of target
            return ValidationStatus.WARNING
        else:
            return ValidationStatus.FAIL

    def get_required_type(self) -> str:
        """
        Get the required type label for this field

        Returns:
            String like "Required", "Nice To Have", etc.
        """
        if not self.field_config.required:
            return "Nice To Have"
        elif self.field_config.vertical_specific:
            return "Required on Specific Verticals Only"
        else:
            return "Required"
