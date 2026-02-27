# P0 Attribute Coverage Assessment - Integrated Flow

## Overview
The assessment tool now includes **integrated P0 attribute mapping and validation** based on the Green Pipe Attribute SOT. This replaces the previous generic column mapping with a category-specific P0 attribute flow.

## What Changed

### Before
- Generic column mapping to DoorDash fields
- Validation against hardcoded field requirements
- No category-specific P0 awareness

### Now (Option 1 Integration)
- **Category selection** determines P0 requirements
- **P0 attribute mapping** from Green Pipe SOT
- **P0 coverage validation** only - focused on what matters
- Clear feedback: PASS/WARNING/FAIL based on P0 coverage

## New Assessment Workflow

### Step 1: Merchant Information
- Enter merchant name, ID
- Enter EPM name and email

### Step 2: Upload Merchant Catalog
- Upload CSV file
- Preview data and columns

### Step 3: Select Product Category
- Choose from 23 categories (Alcohol, Bakery, Beauty, etc.)
- View P0 attributes required for that category
- System loads P0 requirements from SOT

### Step 4: Map P0 Attributes
- For each P0 attribute:
  - See definition, data type
  - Map to merchant column or [Do Not Map]
  - Preview sample values
- **Critical warnings** for unmapped P0s (pipeline failure)
- **Success indicators** when all P0s mapped

### Step 5: View P0 Coverage Results
- **Overall status:**
  - ❌ FAIL: P0 attributes missing or < 80% coverage
  - ⚠️ WARNING: P0 coverage 80-99%
  - ✅ PASS: All P0 attributes 100% covered

- **Detailed P0 coverage table:**
  - Status for each P0 attribute
  - Mapped column name
  - Coverage percentage
  - SKUs with/without data

- **Issues & Recommendations:**
  - Specific feedback for failed/warning P0s
  - Actionable steps to fix coverage

- **Export options:**
  - Download JSON report with full details
  - Download CSV summary for sharing

## Key Features

### 🎯 Category-Driven Validation
- P0 requirements determined by category
- No validation of irrelevant attributes
- Focused on what causes pipeline failures

### ⚠️ Pipeline Failure Prevention
- Clear warnings for unmapped P0s
- Coverage thresholds (100% ideal, 80% minimum)
- Recommendations for each issue

### 📊 P0-Focused Reporting
- Only validates P0 attribute coverage
- No clutter from optional fields
- Direct feedback: will pipeline build or not?

### 💾 Exportable Results
- JSON format for automation/tracking
- CSV format for spreadsheet analysis
- Includes all mapping + coverage details

## Coverage Thresholds

| Coverage | Status | Impact |
|----------|--------|--------|
| 100% | ✅ PASS | Optimal - no issues |
| 80-99% | ⚠️ WARNING | May work but risky |
| < 80% | ❌ FAIL | Pipeline will fail |
| Unmapped | ❌ FAIL | Critical - must fix |

## Data Sources

All P0 requirements come from:
- **File:** `Green Pipe Attribute SOT.xlsx`
- **Tab:** "P0A SOT by Category"
- **Column E:** P0 attributes by category

## Running the Assessment

```bash
cd "/Users/mac.vanrenterghem/Desktop/GP Asessments /merchant-quality-assessment"
source venv/bin/activate
streamlit run app.py
```

Navigate to **"New Assessment"** and follow the 5-step workflow.

## Standalone Attribute Mapping

The standalone **"Attribute Mapping"** page is still available for:
- Planning attribute mapping before assessment
- Mapping P1 (optional) attributes
- Exploring attribute definitions
- Generating mapping templates

It includes:
- P0 mapping (same as assessment)
- P1 mapping (optional attributes)
- Search/filter for P1 attributes
- Export mapping configuration JSON

## Example Output

### JSON Report Structure
```json
{
  "results": [
    {
      "attribute": "aisle_id_l1",
      "merchant_column": "category_id",
      "status": "PASS",
      "coverage_pct": 100.0,
      "total_skus": 5000,
      "skus_with_data": 5000,
      "skus_missing": 0,
      "issues": [],
      "recommendation": "Good coverage - no action needed"
    },
    {
      "attribute": "photo_id",
      "merchant_column": null,
      "status": "FAIL",
      "coverage_pct": 0.0,
      "total_skus": 5000,
      "skus_with_data": 0,
      "skus_missing": 5000,
      "issues": ["P0 attribute not mapped - will cause pipeline failure"],
      "recommendation": "Map this P0 attribute to a merchant column"
    }
  ],
  "category": "Bakery",
  "merchant_name": "Example Bakery Co",
  "timestamp": "2026-02-26T..."
}
```

## Troubleshooting

### "Green Pipe Attribute SOT.xlsx not found"
- Ensure file is in: `/Users/mac.vanrenterghem/Desktop/GP Asessments /`
- Check exact filename and path

### No P0 attributes showing
- Verify category is selected
- Check that category exists in SOT
- For custom categories, P0s must be manually defined

### Coverage calculation seems wrong
- Check for null values vs empty strings
- Verify column mapping is correct
- Preview merchant data to see actual values

## Future Enhancements
- Auto-suggest column mappings based on names
- Data type validation (String, ENUM, etc.)
- Sample data quality checks
- Historical comparison across assessments
- Bulk assessment for multiple merchants
