# DoorDash Merchant Data Quality Assessment Tool

An automated quality assessment application for evaluating merchant catalog data eligibility for DoorDash's Green Pipeline.

## Overview

This Streamlit application automates the manual process currently done via Excel spreadsheets. It allows EPMs to:
- Upload merchant catalog CSV files
- Map merchant columns to DoorDash fields
- Run automated quality assessments
- Receive actionable feedback on data issues
- Download formatted Excel reports

## Features

- **Automated Validation**: 12+ quality checks based on DoorDash standards
- **Interactive Column Mapping**: Smart suggestions for mapping merchant data
- **Detailed Reporting**: Excel reports matching current assessment format
- **Assessment History**: Track all past assessments with search/filter
- **Manager Dashboard**: Overview metrics and team performance
- **Email Notifications**: Alert manager of new assessments (optional)

## Quick Start

### 1. Installation

```bash
# Navigate to project directory
cd "/Users/mac.vanrenterghem/Desktop/GP Asessments /merchant-quality-assessment"

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Mac/Linux
# or
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration (Optional)

```bash
# Copy environment template
cp .env.template .env

# Edit .env with your settings (optional - for email notifications)
```

### 3. Run the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Project Structure

```
merchant-quality-assessment/
├── app.py                          # Main Streamlit application
├── config.py                       # Configuration and constants
├── requirements.txt                # Python dependencies
│
├── core/
│   ├── database.py                 # SQLite database operations
│   ├── models.py                   # Pydantic data models
│   └── csv_processor.py            # CSV reading/validation
│
├── validators/
│   ├── base_validator.py           # Abstract validator class
│   ├── required_validators.py      # 100% coverage validators
│   ├── standard_validators.py      # 80% coverage validators
│   ├── vertical_validators.py      # Vertical-specific validators
│   └── validation_engine.py        # Orchestrates all validations
│
├── mappers/
│   └── column_mapper.py            # Column mapping logic
│
├── reports/
│   └── excel_generator.py          # Excel report generation
│
├── notifications/
│   └── email_notifier.py           # Email notifications
│
├── utils/
│   ├── url_validator.py            # URL validation
│   ├── upc_validator.py            # UPC format validation
│   └── category_lookup.py          # DoorDash taxonomy
│
├── data/
│   ├── assessments.db              # SQLite database
│   ├── doordash_taxonomy.csv       # Valid categories
│   └── restricted_categories.csv   # Prohibited items
│
└── pages/
    ├── 1_New_Assessment.py         # New assessment workflow
    ├── 2_Assessment_History.py     # View past assessments
    └── 3_Manager_Dashboard.py      # Manager overview
```

## Validation Rules

### Required - 100% Coverage (FAIL if under)
1. **MSID** - No duplicates, no blanks
2. **Item Name** - No duplicates, no blanks

### Required - 80% Coverage (FAIL if under)
3. **UPC** - Valid format, no defaults
4. **Photo URL** - Valid URL format
5. **Brand** - No "default_brand"
6. **Size** - Valid format
7. **Unit of Measure** - Valid units (oz, lb, ml, etc.)
8. **L1 Category** - Must match DoorDash taxonomy

### Required - Binary Checks (FAIL if violated)
9. **IS_ALCOHOL** - Age-restricted items marked
10. **Restricted Categories** - No prohibited items

### Vertical-Specific (Beauty, Shoes, Paint - 80%)
11. **Product Group** - Groups variants correctly
12. **Variant** - Describes variation

### Nice to Have (WARNING only)
13. **Auxiliary Photo URLs**
14. **Product Details**

## User Guide

### For EPMs

1. **Navigate to "New Assessment"**
2. **Enter Merchant Information**
   - Merchant name and ID
   - Select integration type (Flat-file, API, Provider)
   - Select vertical (Beauty, Shoes, etc.)
   - Your name and email
3. **Upload CSV File**
   - Drag and drop or browse
   - Preview first 100 rows
4. **Map Columns**
   - Match merchant columns to DoorDash fields
   - Required fields are highlighted
   - System suggests mappings
5. **Run Assessment**
   - Wait for validation to complete
   - Progress bar shows real-time status
6. **View Results**
   - See overall PASS/FAIL/NEEDS_REVIEW status
   - Review detailed validation results
   - Download Excel report
   - Share with merchant

### For Managers

1. **Dashboard**: View key metrics and trends
2. **Assessment History**: Search and filter all assessments
3. **Email Notifications**: Receive alerts for new assessments

## Development

### Running Tests

```bash
# Run validation tests
python -m pytest tests/

# Test with sample data
python -m pytest tests/test_validators.py -v
```

### Database Schema

**assessments** - Stores assessment metadata
**column_mappings** - Records column mappings used
**validation_results** - Detailed validation results per attribute
**data_quality_issues** - Specific examples of problematic data

### Adding New Validators

1. Create validator class in appropriate file (required_validators.py, standard_validators.py, etc.)
2. Inherit from `BaseValidator`
3. Implement `validate()` method
4. Register in `validation_engine.py`

## Deployment

### Streamlit Cloud (Recommended)

1. Push code to GitHub
2. Sign up at [share.streamlit.io](https://share.streamlit.io)
3. Connect repository
4. Configure secrets in dashboard
5. Deploy

### Local/Internal Server

```bash
# Using Docker
docker build -t merchant-assessment .
docker run -p 8501:8501 merchant-assessment
```

## Support

For issues or questions:
- Check the plan file: `.claude/plans/iridescent-frolicking-papert.md`
- Review validation rules in the DoorDash Assessment Excel template
- Contact the development team

## Version History

**v1.0.0** - Initial MVP Release
- Core validation engine
- Streamlit UI with New Assessment workflow
- Excel report generation
- SQLite database for history

---

Built with ❤️ for DoorDash Green Pipeline Team
