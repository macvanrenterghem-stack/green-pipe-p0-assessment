"""
Required validators with 100% coverage requirement
- MSID (Merchant Supplied Item ID)
- Item Name (Consumer Facing Item Name)
"""
import pandas as pd
from validators.base_validator import BaseValidator
from core.models import ValidationResult, ValidationStatus


class MSIDValidator(BaseValidator):
    """
    Validates Merchant Supplied ID (MSID)

    Requirements:
    - 100% coverage (FAIL if under)
    - No duplicates
    - No blank values
    """

    def validate(self, data: pd.DataFrame, column_name: str) -> ValidationResult:
        """Validate MSID column"""
        column_data = data[column_name]
        total_skus = len(data)

        # Calculate coverage
        coverage_pct, skus_with_data, skus_missing = self.calculate_coverage(column_data)

        # Check for duplicates
        duplicate_count, sample_duplicates = self.check_duplicates(column_data)

        # Build issues and recommendations
        issues = []
        recommendations = []

        if coverage_pct < 100.0:
            issues.append(f"{skus_missing} SKUs missing MSID")
            recommendations.append("Every product must have a unique Merchant Supplied ID")

        if duplicate_count > 0:
            issues.append(f"{duplicate_count} duplicate MSIDs found")
            recommendations.append(
                "Each product must have a unique MSID. If you have A-MSIDs (additional merchant SKUs), "
                "please explain the relationship between parent and child MSIDs."
            )

        # Determine overall status
        has_critical_issues = (coverage_pct < 100.0 or duplicate_count > 0)
        status = self.determine_status(
            coverage_pct=coverage_pct,
            min_coverage=100.0,
            has_critical_issues=has_critical_issues
        )

        # Get samples
        sample_bad = self.get_sample_bad_data(column_data) if coverage_pct < 100 else []
        sample_good = self.get_sample_good_data(column_data)

        if duplicate_count > 0 and not sample_bad:
            sample_bad = sample_duplicates

        return ValidationResult(
            attribute_name=self.field_config.name,
            attribute_display_name=self.field_config.display_name,
            required_type=self.get_required_type(),
            min_coverage_pct=100.0,
            actual_coverage_pct=coverage_pct,
            skus_with_data=skus_with_data,
            skus_missing_data=skus_missing,
            duplicate_count=duplicate_count,
            validation_status=status,
            issues_found=issues,
            recommendations=recommendations,
            sample_bad_data=sample_bad,
            sample_good_data=sample_good
        )


class ItemNameValidator(BaseValidator):
    """
    Validates Consumer Facing Item Name

    Requirements:
    - 100% coverage (FAIL if under)
    - No duplicates (each product should have unique name)
    - No blank values
    """

    def validate(self, data: pd.DataFrame, column_name: str) -> ValidationResult:
        """Validate Item Name column"""
        column_data = data[column_name]
        total_skus = len(data)

        # Calculate coverage
        coverage_pct, skus_with_data, skus_missing = self.calculate_coverage(column_data)

        # Check for duplicates
        duplicate_count, sample_duplicates = self.check_duplicates(column_data)

        # Build issues and recommendations
        issues = []
        recommendations = []

        if coverage_pct < 100.0:
            issues.append(f"{skus_missing} SKUs missing Item Name")
            recommendations.append("Every product must have a customer-facing item name")

        if duplicate_count > 0:
            issues.append(f"{duplicate_count} duplicate Item Names found")
            recommendations.append(
                "Each product variant should have a unique item name. "
                "Ensure variant information (color, size, etc.) is NOT included in the item name itself. "
                "Use separate Variant and Size fields instead."
            )

        # Check for variant information in item names (common issue)
        variant_keywords = ['color:', 'size:', 'style:', '-', '|']
        potential_variant_issues = column_data.astype(str).str.contains('|'.join(variant_keywords), case=False, na=False)
        if potential_variant_issues.any():
            variant_count = potential_variant_issues.sum()
            if variant_count > total_skus * 0.1:  # If > 10% have variant info
                issues.append(f"{variant_count} item names may contain variant information")
                recommendations.append(
                    "Remove variant/color information from item names. "
                    "Use the Variant field to specify color, size, or other variations."
                )

        # Determine overall status
        has_critical_issues = (coverage_pct < 100.0)
        status = self.determine_status(
            coverage_pct=coverage_pct,
            min_coverage=100.0,
            has_critical_issues=has_critical_issues
        )

        # Duplicates are a warning, not a fail for item names
        if duplicate_count > 0 and status == ValidationStatus.PASS:
            status = ValidationStatus.WARNING

        # Get samples
        sample_bad = self.get_sample_bad_data(column_data) if coverage_pct < 100 else []
        sample_good = self.get_sample_good_data(column_data)

        if duplicate_count > 0 and not sample_bad:
            sample_bad = sample_duplicates

        return ValidationResult(
            attribute_name=self.field_config.name,
            attribute_display_name=self.field_config.display_name,
            required_type=self.get_required_type(),
            min_coverage_pct=100.0,
            actual_coverage_pct=coverage_pct,
            skus_with_data=skus_with_data,
            skus_missing_data=skus_missing,
            duplicate_count=duplicate_count,
            validation_status=status,
            issues_found=issues,
            recommendations=recommendations,
            sample_bad_data=sample_bad,
            sample_good_data=sample_good
        )
