# Quick Start: P0 Assessment Tool

## 🚀 Launch the App

```bash
cd "/Users/mac.vanrenterghem/Desktop/GP Asessments /merchant-quality-assessment"
source venv/bin/activate
streamlit run app.py
```

Browser opens at `http://localhost:8501`

---

## ✅ Run Your First P0 Assessment (5 Steps)

### Step 1: Enter Merchant Info
- Merchant Name: **"Example Bakery"**
- Your Name: **"John Doe"**
- Your Email: **"john@doordash.com"**
- Click **Continue →**

### Step 2: Upload CSV
- Click **Browse files**
- Select merchant catalog CSV
- Preview shows: **5000 SKUs, 20 columns**
- Click **Continue →**

### Step 3: Select Category
- Choose: **"Bakery"**
- System shows: **10 P0 attributes required**
- Review P0 list (aisle_id_l1, photo_id, size, etc.)
- Click **Next →**

### Step 4: Map P0 Attributes
For each P0 attribute:
- **aisle_id_l1** → Map to: `category_id`
- **aisle_name_l1** → Map to: `category_name`
- **photo_id** → Map to: `image_url`
- **size** → Map to: `package_size`
- ... (map all 10)

If you see:
- ✅ **"All P0 attributes mapped!"** → Good to proceed
- ⚠️ **"X P0 attribute(s) unmapped"** → Fix before continuing

Click **Run Assessment →**

### Step 5: View Results

#### Overall Status:
- ✅ **PASS** → All P0s at 100% coverage
- ⚠️ **WARNING** → Some P0s between 80-99%
- ❌ **FAIL** → P0s missing or <80% coverage

#### What to Do:
- **PASS:** Download report, merchant is ready
- **WARNING:** Review gaps, decide if acceptable
- **FAIL:** Work with merchant to fix critical issues

#### Export:
- Click **📥 Download JSON** for full report
- Click **📊 Download CSV** for spreadsheet
- Click **🔄 New Assessment** to start over

---

## 📊 Example Output

```
P0 Coverage Summary:
┌───────────┬────────┬──────────┬────────┐
│ Total P0  │ Passed │ Warnings │ Failed │
│    10     │   8    │    1     │   1    │
└───────────┴────────┴──────────┴────────┘

Detailed Results:
┌─────────────────┬────────────────┬──────────┬────────┐
│ P0 Attribute    │ Mapped To      │ Coverage │ Status │
├─────────────────┼────────────────┼──────────┼────────┤
│ aisle_id_l1     │ category_id    │  100%    │ ✅ PASS│
│ aisle_name_l1   │ category_name  │  100%    │ ✅ PASS│
│ photo_id        │ image_url      │  100%    │ ✅ PASS│
│ size            │ package_size   │   87%    │ ⚠️ WARN│
│ unit            │ [NOT MAPPED]   │    0%    │ ❌ FAIL│
│ ...             │ ...            │  ...     │ ...    │
└─────────────────┴────────────────┴──────────┴────────┘

❌ PIPELINE WILL FAIL - Fix issues below

Issues & Recommendations:
❌ unit - FAIL
   • P0 attribute not mapped
   • Recommendation: Map to merchant unit column

⚠️ size - WARNING
   • 650 SKUs missing data (13% gap)
   • Recommendation: Fill missing values
```

---

## 🎯 Coverage Rules

| Coverage | Status | Action |
|----------|--------|--------|
| **100%** | ✅ PASS | Ready to go |
| **80-99%** | ⚠️ WARNING | Improve if possible |
| **<80%** | ❌ FAIL | Must fix before submission |
| **Unmapped** | ❌ FAIL | Critical - map immediately |

---

## 📚 Common Scenarios

### Scenario 1: Perfect Coverage
```
All 10 P0s mapped → All at 100% coverage
Result: ✅ PASS
Action: Download report, proceed with onboarding
```

### Scenario 2: Missing Data
```
All P0s mapped → 2 attributes at 85% coverage
Result: ⚠️ WARNING
Action: Document gaps, decide if acceptable risk
```

### Scenario 3: Unmapped P0
```
9/10 P0s mapped → 1 P0 not mapped
Result: ❌ FAIL
Action: Map missing P0 or work with merchant to add
```

### Scenario 4: Poor Coverage
```
All P0s mapped → 3 attributes below 80%
Result: ❌ FAIL
Action: Work with merchant to improve data quality
```

---

## 🔧 Troubleshooting

### App won't start
```bash
# Check if in correct directory
pwd
# Should show: /Users/.../merchant-quality-assessment

# Activate virtual environment
source venv/bin/activate

# Verify Streamlit installed
pip list | grep streamlit

# If missing, install dependencies
pip install -r requirements.txt
```

### "Excel file not found"
```bash
# Check file exists
ls -la "../Green Pipe Attribute SOT.xlsx"

# If missing, ensure it's in parent directory:
# /Users/mac.vanrenterghem/Desktop/GP Asessments /
```

### No categories showing
- Ensure Excel file path is correct
- Check "P0A SOT by Category" tab exists
- Verify Column C has category names

### Coverage seems wrong
- Check for empty strings vs null values
- Verify column mapping is correct
- Preview merchant data to see actual values
- Re-upload CSV if encoding issues

---

## 💡 Pro Tips

### Before Assessment
1. **Preview merchant data** in Step 2 - check data quality
2. **Review P0 list** in Step 3 - know what's required
3. **Use column preview** in Step 4 - verify mappings match

### During Mapping
- **Sample values** show real data - confirm it's the right column
- **[Do Not Map]** is okay for testing, but will fail validation
- **Map all P0s** before running - saves time

### After Results
- **Export JSON** for automation/tracking
- **Export CSV** to share with merchant
- **Screenshot results** for documentation
- **Run multiple times** to compare improvements

---

## 📖 More Documentation

- **README_P0_ASSESSMENT.md** - Full technical guide
- **WORKFLOW_DIAGRAM.md** - Visual workflow explanation
- **INTEGRATION_SUMMARY.md** - What changed technically
- **ATTRIBUTE_MAPPING_GUIDE.md** - Standalone mapping tool

---

## 🆘 Need Help?

Contact Green Pipeline team with:
- Merchant name
- Selected category
- Screenshot of results
- Exported JSON report
