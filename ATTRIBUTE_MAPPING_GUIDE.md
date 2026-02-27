# Attribute Mapping Flow - User Guide

## Overview
The Attribute Mapping flow helps EPMs map merchant catalog columns to Green Pipe attributes in three simple steps.

## Features
- **Step 1: Category Selection** - Choose the product category for the merchant
- **Step 2: P0 Attribute Mapping** - Map required (P0) attributes with pipeline failure warnings
- **Step 3: P1 Attribute Mapping** - Optionally map additional attributes to improve data quality

## How to Use

### Starting the Application

1. Navigate to the merchant-quality-assessment directory:
   ```bash
   cd "/Users/mac.vanrenterghem/Desktop/GP Asessments /merchant-quality-assessment"
   ```

2. Activate the virtual environment:
   ```bash
   source venv/bin/activate
   ```

3. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```

4. In your browser, navigate to the **Attribute Mapping** page from the sidebar

### Step-by-Step Workflow

#### Step 1: Select Category
1. **Upload merchant CSV file** - This lets you see available columns for mapping
2. **Choose category** from the dropdown (23 categories available):
   - Alcohol, Bakery, Beauty, Electronics, etc.
   - Or select "Other / New Category" for custom categories
3. Click **Next** to proceed

#### Step 2: Map P0 Attributes (Required)
- View all **P0 (required) attributes** for the selected category
- For each attribute:
  - See the **definition** and **data type**
  - Select which **merchant column** maps to it
  - Or choose **[Do Not Map]** to skip (⚠️ will cause pipeline failure)
- **Warning indicators** show unmapped P0 attributes
- Click **Next** to proceed to optional attributes

#### Step 3: Map P1 Attributes (Optional)
- View all **P1 (optional) attributes** available
- For each attribute:
  - See **definition**, **data type**, and **handling method**
  - Optionally map to a merchant column
- **Search/filter** attributes by name or description
- View **mapping summary** with counts
- **Download JSON** configuration file with all mappings

### Output
The tool generates a JSON file with:
```json
{
  "metadata": {
    "category": "Bakery",
    "created_at": "2026-02-26T...",
    "total_p0_mapped": 8,
    "total_p1_mapped": 12
  },
  "p0_mappings": {
    "aisle_id_l1": "category_id",
    "item_name": "product_name",
    ...
  },
  "p1_mappings": {
    "brand": "brand_name",
    "size": "package_size",
    ...
  }
}
```

## Key Features

### Visual Indicators
- **🔴 P0 Badge** - Required attributes (red badge)
- **⚫ P1 Badge** - Optional attributes (gray badge)
- **⚠️ Warning Boxes** - Unmapped P0 attributes that will cause failures
- **✅ Success Boxes** - All required attributes mapped

### Data Quality Information
For each attribute you can see:
- **Definition/Guidelines** - What the attribute represents
- **Data Type** - String, ENUM, Number, etc.
- **Attribute Type** - model driven, pass through, etc.

### Navigation
- **Next/Back buttons** - Move between steps
- **Start Over** - Reset the entire mapping flow
- **Progress indicator** - See which step you're on

## Requirements
- Green Pipe Attribute SOT.xlsx must be in the parent directory
- Merchant CSV file to upload
- All dependencies installed (see requirements.txt)

## Troubleshooting

### "Green Pipe Attribute SOT.xlsx not found"
- Ensure the Excel file is in: `/Users/mac.vanrenterghem/Desktop/GP Asessments /`
- Check the file name matches exactly (including spaces)

### "No P0 attributes found"
- This may occur for "Other / New Category" selections
- Contact Green Pipeline team for custom category attribute requirements

### Column mapping doesn't save
- Make sure to select a column from the dropdown (not just click)
- The mapping is saved automatically to session state

## Technical Details

### File Structure
```
merchant-quality-assessment/
├── pages/
│   └── 2_Attribute_Mapping.py    # Main mapping UI
├── utils/
│   └── attribute_loader.py        # Excel data loader
└── ../Green Pipe Attribute SOT.xlsx  # Source of truth
```

### Data Sources
- **P0 Attributes**: From "P0A SOT by Category" tab, Column E
- **P1 Attributes**: From "Attribute Data" tab, Column H (Enabled = yes)
- **Categories**: From "P0A SOT by Category" tab, Column C

### Session State Variables
- `mapping_step` - Current step (1-3)
- `selected_category` - Chosen category
- `p0_mappings` - Dict of P0 attribute mappings
- `p1_mappings` - Dict of P1 attribute mappings
- `mx_columns` - List of merchant CSV columns
- `uploaded_data` - Merchant data DataFrame

## Future Enhancements
- Auto-suggest mappings based on column name similarity
- Validation of mapped data against attribute data types
- Direct integration with pipeline submission
- Save/load mapping templates for similar merchants
- Batch mapping for multiple files
