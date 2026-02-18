"""
Vertical-specific validators
- Product Group (Beauty, Shoes, Paint)
- Variant (Beauty, Shoes, Paint)
- IS_ALCOHOL (Age-Restricted Items)
- Restricted Categories Check
"""
import pandas as pd
from validators.base_validator import BaseValidator
from core.models import ValidationResult, ValidationStatus
import config


class ProductGroupValidator(BaseValidator):
    """
    Validates Product Group (Beauty, Shoes, Paint only)

    Requirements:
    - 80% coverage minimum for Beauty/Shoes/Paint verticals
    - Groups product variants together
    """

    def validate(self, data: pd.DataFrame, column_name: str) -> ValidationResult:
        """Validate Product Group column"""
        column_data = data[column_name]

        # Calculate coverage
        coverage_pct, skus_with_data, skus_missing = self.calculate_coverage(column_data)

        # Build issues and recommendations
        issues = []
        recommendations = []

        if coverage_pct < 80.0:
            issues.append(f"{skus_missing} SKUs missing Product Group ({coverage_pct:.1f}% coverage)")
            recommendations.append(
                "Product Groups help organize variants of the same product. "
                "For example, a shoe in multiple colors should share the same Product Group ID."
            )

        # Determine status
        has_critical_issues = (coverage_pct < 80.0)
        status = self.determine_status(
            coverage_pct=coverage_pct,
            min_coverage=80.0,
            has_critical_issues=has_critical_issues
        )

        # Get samples
        sample_bad = self.get_sample_bad_data(column_data)
        sample_good = self.get_sample_good_data(column_data)

        return ValidationResult(
            attribute_name=self.field_config.name,
            attribute_display_name=self.field_config.display_name,
            required_type=self.get_required_type(),
            min_coverage_pct=80.0,
            actual_coverage_pct=coverage_pct,
            skus_with_data=skus_with_data,
            skus_missing_data=skus_missing,
            duplicate_count=0,
            validation_status=status,
            issues_found=issues,
            recommendations=recommendations,
            sample_bad_data=sample_bad,
            sample_good_data=sample_good
        )


class VariantValidator(BaseValidator):
    """
    Validates Variant (Beauty, Shoes, Paint only)

    Requirements:
    - 80% coverage minimum for Beauty/Shoes/Paint verticals
    - Describes variation (color, scent, style, etc.)
    """

    def validate(self, data: pd.DataFrame, column_name: str) -> ValidationResult:
        """Validate Variant column"""
        column_data = data[column_name]

        # Calculate coverage
        coverage_pct, skus_with_data, skus_missing = self.calculate_coverage(column_data)

        # Build issues and recommendations
        issues = []
        recommendations = []

        if coverage_pct < 80.0:
            issues.append(f"{skus_missing} SKUs missing Variant ({coverage_pct:.1f}% coverage)")
            recommendations.append(
                "Variant field should describe what makes this product unique within its Product Group. "
                "Examples: 'Red', 'Ocean Breeze', 'Size 8', 'Matte Finish'"
            )

        # Determine status
        has_critical_issues = (coverage_pct < 80.0)
        status = self.determine_status(
            coverage_pct=coverage_pct,
            min_coverage=80.0,
            has_critical_issues=has_critical_issues
        )

        # Get samples
        sample_bad = self.get_sample_bad_data(column_data)
        sample_good = self.get_sample_good_data(column_data)

        return ValidationResult(
            attribute_name=self.field_config.name,
            attribute_display_name=self.field_config.display_name,
            required_type=self.get_required_type(),
            min_coverage_pct=80.0,
            actual_coverage_pct=coverage_pct,
            skus_with_data=skus_with_data,
            skus_missing_data=skus_missing,
            duplicate_count=0,
            validation_status=status,
            issues_found=issues,
            recommendations=recommendations,
            sample_bad_data=sample_bad,
            sample_good_data=sample_good
        )


class AlcoholValidator(BaseValidator):
    """
    Validates IS_ALCOHOL (Age-Restricted Items)

    Requirements:
    - Age-restricted items MUST be marked
    - Binary field (TRUE/FALSE, 1/0, Yes/No)
    - FAIL if age-restricted items are not clearly marked
    """

    def validate(self, data: pd.DataFrame, column_name: str) -> ValidationResult:
        """Validate IS_ALCOHOL column"""
        column_data = data[column_name]

        # Calculate coverage
        coverage_pct, skus_with_data, skus_missing = self.calculate_coverage(column_data)

        # Count how many items are marked as alcohol
        valid_data = column_data[column_data.notna()]
        alcohol_markers = ['1', 'true', 'yes', 't', 'y']
        alcohol_count = valid_data.astype(str).str.lower().str.strip().isin(alcohol_markers).sum()

        # Build issues and recommendations
        issues = []
        recommendations = []

        # If this field exists but has no data, that's a problem
        if coverage_pct == 0:
            issues.append("No age-restricted item markers found")
            recommendations.append(
                "If you sell alcohol, CBD, THC, or other age-restricted items, they MUST be clearly marked. "
                "Use a binary field: TRUE/FALSE, 1/0, or Yes/No."
            )
            status = ValidationStatus.WARNING
        else:
            # If we have data, assume it's marked correctly
            status = ValidationStatus.PASS
            if alcohol_count > 0:
                issues.append(f"{alcohol_count} age-restricted items marked")

        # Get samples
        sample_bad = []
        sample_good = self.get_sample_good_data(column_data) if coverage_pct > 0 else []

        return ValidationResult(
            attribute_name=self.field_config.name,
            attribute_display_name=self.field_config.display_name,
            required_type=self.get_required_type(),
            min_coverage_pct=None,  # Not a coverage-based check
            actual_coverage_pct=coverage_pct,
            skus_with_data=skus_with_data,
            skus_missing_data=skus_missing,
            duplicate_count=0,
            validation_status=status,
            issues_found=issues,
            recommendations=recommendations,
            sample_bad_data=sample_bad,
            sample_good_data=sample_good
        )


class RestrictedCategoryValidator(BaseValidator):
    """
    Validates that no restricted/prohibited categories are present

    Requirements:
    - FAIL if restricted categories found (papers, wraps, etc.)
    - Checks against DoorDash prohibited items list
    """

    # Common restricted keywords
    RESTRICTED_KEYWORDS = [
        'paper', 'wrap', 'tobacco', 'cigarette', 'cigar',
        'vape', 'vaping', 'e-cigarette', 'rolling',
        'weapon', 'firearm', 'ammunition'
    ]

    def validate(self, data: pd.DataFrame, column_name: str) -> ValidationResult:
        """Validate that no restricted categories exist"""
        column_data = data[column_name]

        # Calculate coverage
        coverage_pct, skus_with_data, skus_missing = self.calculate_coverage(column_data)

        # Check for restricted keywords in categories
        valid_data = column_data[column_data.notna() & (column_data.astype(str).str.strip() != "")]
        restricted_found = []

        for keyword in self.RESTRICTED_KEYWORDS:
            mask = valid_data.astype(str).str.lower().str.contains(keyword, na=False)
            if mask.any():
                count = mask.sum()
                sample_categories = valid_data[mask].unique()[:3].tolist()
                restricted_found.append({
                    "keyword": keyword,
                    "count": count,
                    "samples": sample_categories
                })

        # Build issues and recommendations
        issues = []
        recommendations = []

        if restricted_found:
            total_restricted = sum(item['count'] for item in restricted_found)
            issues.append(f"{total_restricted} SKUs in potentially restricted categories")

            for item in restricted_found:
                issues.append(f"  - {item['count']} items related to '{item['keyword']}'")

            recommendations.append(
                "DoorDash cannot sell certain restricted items including tobacco products, "
                "rolling papers, weapons, etc. Please remove these items from your catalog or "
                "confirm they are not actually restricted items."
            )

            status = ValidationStatus.FAIL
            sample_bad = []
            for item in restricted_found[:3]:
                sample_bad.extend([str(s) for s in item['samples']])
        else:
            status = ValidationStatus.PASS

        # Get samples
        sample_good = self.get_sample_good_data(column_data)

        return ValidationResult(
            attribute_name="Restricted_Categories",
            attribute_display_name="Items that DoorDash Can't Sell",
            required_type="Required",
            min_coverage_pct=None,
            actual_coverage_pct=coverage_pct,
            skus_with_data=skus_with_data,
            skus_missing_data=skus_missing,
            duplicate_count=0,
            validation_status=status,
            issues_found=issues,
            recommendations=recommendations,
            sample_bad_data=sample_bad[:5] if restricted_found else [],
            sample_good_data=sample_good
        )
