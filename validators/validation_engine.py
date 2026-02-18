"""
Validation Engine - Orchestrates all validators and produces final assessment
"""
from typing import List, Dict, Optional
import pandas as pd

from core.models import (
    ValidationResult, ValidationStatus, OverallResult,
    DoorDashField, IntegrationType
)
from validators.required_validators import MSIDValidator, ItemNameValidator
from validators.standard_validators import (
    UPCValidator, ImageURLValidator, BrandNameValidator,
    SizeValidator, UnitOfMeasurementValidator, L1CategoryValidator
)
from validators.vertical_validators import (
    ProductGroupValidator, VariantValidator,
    AlcoholValidator, RestrictedCategoryValidator
)
import config


class ValidationEngine:
    """Orchestrates all validation checks and produces final assessment"""

    def __init__(self, integration_type: str, vertical: Optional[str] = None):
        """
        Initialize validation engine

        Args:
            integration_type: Type of merchant integration (Flat-file, API, Provider)
            vertical: Business vertical (Beauty, Shoes, etc.)
        """
        self.integration_type = integration_type
        self.vertical = vertical
        self.validators = self._load_validators()

    def _load_validators(self) -> Dict[str, any]:
        """
        Load validators based on integration type and vertical

        Returns:
            Dictionary mapping field names to validator instances
        """
        validators = {}

        # Always required (100% coverage)
        validators["MERCHANT_SUPPLIED_ITEM_ID"] = MSIDValidator(
            self._get_field_config("MERCHANT_SUPPLIED_ITEM_ID")
        )
        validators["CONSUMER_FACING_ITEM_NAME"] = ItemNameValidator(
            self._get_field_config("CONSUMER_FACING_ITEM_NAME")
        )

        # Always required (80% coverage)
        validators["UPC"] = UPCValidator(
            self._get_field_config("UPC")
        )
        validators["IMAGE_URL"] = ImageURLValidator(
            self._get_field_config("IMAGE_URL")
        )
        validators["BRAND_NAME"] = BrandNameValidator(
            self._get_field_config("BRAND_NAME")
        )
        validators["SIZE"] = SizeValidator(
            self._get_field_config("SIZE")
        )
        validators["UNIT_OF_MEASUREMENT"] = UnitOfMeasurementValidator(
            self._get_field_config("UNIT_OF_MEASUREMENT")
        )
        validators["L1_CATEGORY"] = L1CategoryValidator(
            self._get_field_config("L1_CATEGORY")
        )

        # Age-restricted items check
        validators["IS_ALCOHOL"] = AlcoholValidator(
            self._get_field_config("IS_ALCOHOL")
        )

        # Restricted categories check (uses L1_CATEGORY)
        validators["RESTRICTED_CATEGORIES"] = RestrictedCategoryValidator(
            self._get_field_config("L1_CATEGORY")
        )

        # Vertical-specific validators
        if self.vertical in config.PRODUCT_GROUP_VERTICALS:
            validators["PRODUCT_GROUP"] = ProductGroupValidator(
                self._get_field_config("PRODUCT_GROUP")
            )
            validators["VARIANT"] = VariantValidator(
                self._get_field_config("VARIANT")
            )

        return validators

    def _get_field_config(self, field_name: str) -> DoorDashField:
        """
        Get field configuration from config

        Args:
            field_name: Name of the DoorDash field

        Returns:
            DoorDashField configuration
        """
        if field_name not in config.DOORDASH_FIELDS:
            # Fallback for special validators
            if field_name == "RESTRICTED_CATEGORIES":
                return DoorDashField(
                    name="RESTRICTED_CATEGORIES",
                    display_name="Items that DoorDash Can't Sell",
                    required=True,
                    min_coverage=None,
                    description="Check for prohibited item categories"
                )
            raise ValueError(f"Unknown field: {field_name}")

        field_data = config.DOORDASH_FIELDS[field_name]
        return DoorDashField(
            name=field_name,
            display_name=field_data["display_name"],
            required=field_data["required"],
            min_coverage=field_data.get("min_coverage"),
            description=field_data["description"],
            vertical_specific=field_data.get("vertical_specific", False)
        )

    def run_all_validations(
        self,
        data: pd.DataFrame,
        column_mappings: Dict[str, str]
    ) -> List[ValidationResult]:
        """
        Run all validators on the data

        Args:
            data: Full DataFrame of merchant catalog
            column_mappings: Dict mapping DoorDash fields to merchant column names
                           e.g., {"MERCHANT_SUPPLIED_ITEM_ID": "sku", "UPC": "barcode"}

        Returns:
            List of ValidationResult objects
        """
        results = []

        for field_name, validator in self.validators.items():
            # Special handling for restricted categories (uses L1_CATEGORY column)
            if field_name == "RESTRICTED_CATEGORIES":
                if "L1_CATEGORY" in column_mappings:
                    merchant_column = column_mappings["L1_CATEGORY"]
                    result = validator.validate(data, merchant_column)
                    results.append(result)
                continue

            # Skip if field not mapped
            if field_name not in column_mappings:
                # For optional fields, skip validation
                if not validator.field_config.required:
                    continue

                # For required fields, create a FAIL result
                results.append(ValidationResult(
                    attribute_name=field_name,
                    attribute_display_name=validator.field_config.display_name,
                    required_type=validator.get_required_type(),
                    min_coverage_pct=validator.field_config.min_coverage,
                    actual_coverage_pct=0.0,
                    skus_with_data=0,
                    skus_missing_data=len(data),
                    duplicate_count=0,
                    validation_status=ValidationStatus.FAIL,
                    issues_found=[f"Field '{field_name}' was not mapped to any merchant column"],
                    recommendations=[
                        f"Please map a merchant column to the '{validator.field_config.display_name}' field"
                    ],
                    sample_bad_data=[],
                    sample_good_data=[]
                ))
                continue

            # Get the merchant column name
            merchant_column = column_mappings[field_name]

            # Validate that column exists in data
            if merchant_column not in data.columns:
                results.append(ValidationResult(
                    attribute_name=field_name,
                    attribute_display_name=validator.field_config.display_name,
                    required_type=validator.get_required_type(),
                    min_coverage_pct=validator.field_config.min_coverage,
                    actual_coverage_pct=0.0,
                    skus_with_data=0,
                    skus_missing_data=len(data),
                    duplicate_count=0,
                    validation_status=ValidationStatus.FAIL,
                    issues_found=[f"Mapped column '{merchant_column}' not found in uploaded data"],
                    recommendations=[
                        f"Verify that the column '{merchant_column}' exists in your CSV file"
                    ],
                    sample_bad_data=[],
                    sample_good_data=[]
                ))
                continue

            # Run the validator
            try:
                result = validator.validate(data, merchant_column)
                results.append(result)
            except Exception as e:
                # Handle validation errors gracefully
                results.append(ValidationResult(
                    attribute_name=field_name,
                    attribute_display_name=validator.field_config.display_name,
                    required_type=validator.get_required_type(),
                    min_coverage_pct=validator.field_config.min_coverage,
                    actual_coverage_pct=0.0,
                    skus_with_data=0,
                    skus_missing_data=len(data),
                    duplicate_count=0,
                    validation_status=ValidationStatus.FAIL,
                    issues_found=[f"Validation error: {str(e)}"],
                    recommendations=["Please contact support if this error persists"],
                    sample_bad_data=[],
                    sample_good_data=[]
                ))

        return results

    def calculate_overall_result(self, results: List[ValidationResult]) -> OverallResult:
        """
        Calculate overall assessment result from individual validation results

        Args:
            results: List of validation results

        Returns:
            OverallResult (PASS, FAIL, NEEDS_REVIEW)
        """
        has_failures = any(r.validation_status == ValidationStatus.FAIL for r in results)
        has_warnings = any(r.validation_status == ValidationStatus.WARNING for r in results)

        if has_failures:
            return OverallResult.FAIL
        elif has_warnings:
            return OverallResult.NEEDS_REVIEW
        else:
            return OverallResult.PASS

    def get_required_fields(self) -> List[str]:
        """
        Get list of required field names for this integration type/vertical

        Returns:
            List of required DoorDash field names
        """
        required_fields = []

        for field_name, validator in self.validators.items():
            if validator.field_config.required:
                # Skip restricted categories (it's a check, not a mappable field)
                if field_name == "RESTRICTED_CATEGORIES":
                    continue
                required_fields.append(field_name)

        return required_fields

    def get_optional_fields(self) -> List[str]:
        """
        Get list of optional field names

        Returns:
            List of optional DoorDash field names
        """
        # All fields from config that aren't in validators as required
        all_fields = config.DOORDASH_FIELDS.keys()
        required = set(self.get_required_fields())

        optional = []
        for field in all_fields:
            if field not in required:
                # Skip vertical-specific fields if not applicable
                field_data = config.DOORDASH_FIELDS[field]
                if field_data.get("vertical_specific"):
                    if self.vertical not in config.PRODUCT_GROUP_VERTICALS:
                        continue
                optional.append(field)

        return optional

    def get_summary_statistics(self, results: List[ValidationResult]) -> Dict:
        """
        Calculate summary statistics from validation results

        Args:
            results: List of validation results

        Returns:
            Dictionary with summary stats
        """
        total_checks = len(results)
        passed = sum(1 for r in results if r.validation_status == ValidationStatus.PASS)
        failed = sum(1 for r in results if r.validation_status == ValidationStatus.FAIL)
        warnings = sum(1 for r in results if r.validation_status == ValidationStatus.WARNING)

        # Calculate average coverage for coverage-based checks
        coverage_results = [r for r in results if r.min_coverage_pct is not None]
        avg_coverage = (
            sum(r.actual_coverage_pct for r in coverage_results) / len(coverage_results)
            if coverage_results else 0.0
        )

        return {
            "total_checks": total_checks,
            "passed": passed,
            "failed": failed,
            "warnings": warnings,
            "pass_rate": (passed / total_checks * 100) if total_checks > 0 else 0.0,
            "average_coverage": avg_coverage
        }
