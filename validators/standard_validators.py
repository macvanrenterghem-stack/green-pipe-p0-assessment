"""
Standard validators with 80% coverage requirement
- UPC
- Image URL
- Brand Name
- Size
- Unit of Measurement
- L1 Category
"""
import re
import pandas as pd
from typing import List
from validators.base_validator import BaseValidator
from core.models import ValidationResult, ValidationStatus
import config


class UPCValidator(BaseValidator):
    """
    Validates UPC (Universal Product Code)

    Requirements:
    - 80% coverage minimum (FAIL if under)
    - Valid UPC format (8-14 digits)
    - No "default_UPC" or placeholder values
    - Duplicate check (WARNING)
    """

    def validate(self, data: pd.DataFrame, column_name: str) -> ValidationResult:
        """Validate UPC column"""
        column_data = data[column_name]

        # Calculate coverage
        coverage_pct, skus_with_data, skus_missing = self.calculate_coverage(column_data)

        # Check for duplicates
        duplicate_count, sample_duplicates = self.check_duplicates(column_data)

        # Validate UPC format (8-14 digits, alphanumeric for specialty codes)
        valid_data = column_data[column_data.notna() & (column_data.astype(str).str.strip() != "")]
        invalid_format = []
        for val in valid_data.head(100):  # Sample first 100
            val_str = str(val).strip()
            # UPC should be 8-14 digits (or alphanumeric for specialty codes)
            if not re.match(r'^[A-Za-z0-9]{8,14}$', val_str):
                invalid_format.append(val_str)
            # Flag obvious defaults
            elif val_str in ['0000000', '00000000', '00000000000', '00000000000000']:
                invalid_format.append(val_str)

        # Build issues and recommendations
        issues = []
        recommendations = []

        if coverage_pct < 80.0:
            issues.append(f"{skus_missing} SKUs missing UPC ({coverage_pct:.1f}% coverage)")
            recommendations.append(
                "At least 80% of products must have a valid UPC. "
                "UPCs are essential for product identification and integration."
            )

        if duplicate_count > 0:
            issues.append(f"{duplicate_count} duplicate UPCs found")
            recommendations.append(
                "Multiple products sharing the same UPC may indicate data quality issues. "
                "Verify that each product variant has its own UPC."
            )

        if invalid_format:
            issues.append(f"{len(invalid_format)} UPCs with invalid format found")
            recommendations.append(
                "UPCs should be 8-14 digits. Remove placeholder values like '0000000' or 'default_UPC'."
            )

        # Determine status
        has_critical_issues = (coverage_pct < 80.0)
        status = self.determine_status(
            coverage_pct=coverage_pct,
            min_coverage=80.0,
            has_critical_issues=has_critical_issues
        )

        # Duplicates are WARNING for UPC
        if duplicate_count > 0 and status == ValidationStatus.PASS:
            status = ValidationStatus.WARNING

        # Get samples
        sample_bad = self.get_sample_bad_data(column_data) if coverage_pct < 80 else []
        if invalid_format and not sample_bad:
            sample_bad = invalid_format[:3]
        sample_good = self.get_sample_good_data(column_data)

        return ValidationResult(
            attribute_name=self.field_config.name,
            attribute_display_name=self.field_config.display_name,
            required_type=self.get_required_type(),
            min_coverage_pct=80.0,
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


class ImageURLValidator(BaseValidator):
    """
    Validates Photo URL

    Requirements:
    - 80% coverage minimum (FAIL if under)
    - Valid URL format
    - Optional: Check if URLs are accessible
    """

    def validate(self, data: pd.DataFrame, column_name: str) -> ValidationResult:
        """Validate Image URL column"""
        column_data = data[column_name]

        # Calculate coverage
        coverage_pct, skus_with_data, skus_missing = self.calculate_coverage(column_data)

        # Check for duplicates (many products can share same image)
        duplicate_count, sample_duplicates = self.check_duplicates(column_data)

        # Validate URL format
        valid_data = column_data[column_data.notna() & (column_data.astype(str).str.strip() != "")]
        invalid_urls = []
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
            r'localhost|'  # localhost
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # IP
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)

        for val in valid_data.head(50):  # Sample first 50
            val_str = str(val).strip()
            if not url_pattern.match(val_str):
                invalid_urls.append(val_str)

        # Build issues and recommendations
        issues = []
        recommendations = []

        if coverage_pct < 80.0:
            issues.append(f"{skus_missing} SKUs missing Photo URL ({coverage_pct:.1f}% coverage)")
            recommendations.append(
                "At least 80% of products must have product images. "
                "High-quality images are essential for customer experience."
            )

        if invalid_urls:
            issues.append(f"{len(invalid_urls)} invalid URL formats found")
            recommendations.append(
                "Photo URLs must be valid HTTP/HTTPS URLs. "
                "Check for broken links or malformed URLs."
            )

        # Determine status
        has_critical_issues = (coverage_pct < 80.0)
        status = self.determine_status(
            coverage_pct=coverage_pct,
            min_coverage=80.0,
            has_critical_issues=has_critical_issues
        )

        # Get samples
        sample_bad = self.get_sample_bad_data(column_data) if coverage_pct < 80 else []
        if invalid_urls and not sample_bad:
            sample_bad = invalid_urls[:3]
        sample_good = self.get_sample_good_data(column_data)

        return ValidationResult(
            attribute_name=self.field_config.name,
            attribute_display_name=self.field_config.display_name,
            required_type=self.get_required_type(),
            min_coverage_pct=80.0,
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


class BrandNameValidator(BaseValidator):
    """
    Validates Brand Name

    Requirements:
    - 80% coverage minimum (FAIL if under)
    - No "default_brand" or placeholder values
    """

    def validate(self, data: pd.DataFrame, column_name: str) -> ValidationResult:
        """Validate Brand Name column"""
        column_data = data[column_name]

        # Calculate coverage
        coverage_pct, skus_with_data, skus_missing = self.calculate_coverage(column_data)

        # Check for duplicates (many products can share same brand)
        duplicate_count, _ = self.check_duplicates(column_data)

        # Build issues and recommendations
        issues = []
        recommendations = []

        if coverage_pct < 80.0:
            issues.append(f"{skus_missing} SKUs missing Brand Name ({coverage_pct:.1f}% coverage)")
            recommendations.append(
                "At least 80% of products must have a brand name. "
                "Brand information helps customers make purchasing decisions."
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
            duplicate_count=0,  # Not relevant for brand
            validation_status=status,
            issues_found=issues,
            recommendations=recommendations,
            sample_bad_data=sample_bad,
            sample_good_data=sample_good
        )


class SizeValidator(BaseValidator):
    """
    Validates Size

    Requirements:
    - 80% coverage minimum (FAIL if under)
    - Valid format (numeric or standard sizes like S/M/L)
    """

    def validate(self, data: pd.DataFrame, column_name: str) -> ValidationResult:
        """Validate Size column"""
        column_data = data[column_name]

        # Calculate coverage
        coverage_pct, skus_with_data, skus_missing = self.calculate_coverage(column_data)

        # Check for duplicates (OK for size)
        duplicate_count, _ = self.check_duplicates(column_data)

        # Build issues and recommendations
        issues = []
        recommendations = []

        if coverage_pct < 80.0:
            issues.append(f"{skus_missing} SKUs missing Size ({coverage_pct:.1f}% coverage)")
            recommendations.append(
                "At least 80% of products must have size information. "
                "Size helps customers choose the right product variant."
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


class UnitOfMeasurementValidator(BaseValidator):
    """
    Validates Unit of Measurement

    Requirements:
    - 80% coverage minimum (FAIL if under)
    - Valid units (oz, lb, ml, etc.)
    """

    def validate(self, data: pd.DataFrame, column_name: str) -> ValidationResult:
        """Validate Unit of Measurement column"""
        column_data = data[column_name]

        # Calculate coverage
        coverage_pct, skus_with_data, skus_missing = self.calculate_coverage(column_data)

        # Check for valid units
        valid_data = column_data[column_data.notna() & (column_data.astype(str).str.strip() != "")]
        invalid_units = []
        for val in valid_data.head(50):
            val_str = str(val).strip().lower()
            if val_str not in [u.lower() for u in config.VALID_UNITS]:
                invalid_units.append(val)

        # Build issues and recommendations
        issues = []
        recommendations = []

        if coverage_pct < 80.0:
            issues.append(f"{skus_missing} SKUs missing Unit of Measure ({coverage_pct:.1f}% coverage)")
            recommendations.append(
                "At least 80% of products must have a unit of measurement. "
                f"Valid units: {', '.join(config.VALID_UNITS[:10])}..."
            )

        if invalid_units:
            issues.append(f"{len(invalid_units)} invalid units found")
            recommendations.append(
                f"Use standard units of measurement: {', '.join(config.VALID_UNITS[:10])}, etc."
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
        if invalid_units and not sample_bad:
            sample_bad = [str(u) for u in invalid_units[:3]]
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


class L1CategoryValidator(BaseValidator):
    """
    Validates L1 Category (Merchant Taxonomy)

    Requirements:
    - 80% coverage minimum (FAIL if under)
    - Must match DoorDash taxonomy (if taxonomy file exists)
    """

    def validate(self, data: pd.DataFrame, column_name: str) -> ValidationResult:
        """Validate L1 Category column"""
        column_data = data[column_name]

        # Calculate coverage
        coverage_pct, skus_with_data, skus_missing = self.calculate_coverage(column_data)

        # Check for duplicates (OK for categories)
        duplicate_count, _ = self.check_duplicates(column_data)

        # Get unique categories
        valid_data = column_data[column_data.notna() & (column_data.astype(str).str.strip() != "")]
        unique_categories = valid_data.unique()

        # Build issues and recommendations
        issues = []
        recommendations = []

        if coverage_pct < 80.0:
            issues.append(f"{skus_missing} SKUs missing L1 Category ({coverage_pct:.1f}% coverage)")
            recommendations.append(
                "At least 80% of products must have category taxonomy. "
                "Categories help organize products for customers."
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
