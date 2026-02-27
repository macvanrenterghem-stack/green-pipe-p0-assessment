# P0 Assessment Workflow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    NEW ASSESSMENT WORKFLOW                       │
│                  (Option 1: Integrated P0 Flow)                  │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────┐
│   STEP 1         │
│ Merchant Info    │  EPM enters merchant name, ID, contact info
│                  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│   STEP 2         │
│ Upload CSV       │  Upload merchant catalog file
│                  │  → Preview data (5000 SKUs, 20 columns)
└────────┬─────────┘
         │
         ▼
┌──────────────────────────────────────────────────┐
│   STEP 3: Select Category                        │
│                                                  │
│  ┌────────────────────────────────────────┐    │
│  │ Choose from 23 categories:             │    │
│  │  • Alcohol                             │    │
│  │  • Bakery                              │    │
│  │  • Beauty                              │    │
│  │  • Electronics                         │    │
│  │  • ... (20 more)                       │    │
│  │  • Other / New Category                │    │
│  └────────────────────────────────────────┘    │
│                    ▼                             │
│  ┌────────────────────────────────────────┐    │
│  │ System loads P0 requirements from SOT  │    │
│  │ Green Pipe Attribute SOT.xlsx          │    │
│  │ → Tab: "P0A SOT by Category"           │    │
│  │ → Column E: P0 attributes for Bakery   │    │
│  └────────────────────────────────────────┘    │
│                    ▼                             │
│  ┌────────────────────────────────────────┐    │
│  │ Bakery has 10 P0 attributes:           │    │
│  │  - aisle_id_l1                         │    │
│  │  - aisle_name_l1                       │    │
│  │  - product_category_id                 │    │
│  │  - unit                                │    │
│  │  - scan_strategy                       │    │
│  │  - purchase_type                       │    │
│  │  - photo_id                            │    │
│  │  - size                                │    │
│  │  ... (2 more)                          │    │
│  └────────────────────────────────────────┘    │
└────────┬─────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────┐
│   STEP 4: Map P0 Attributes                          │
│                                                       │
│  For each P0 attribute:                              │
│  ┌────────────────────────────────────────────────┐ │
│  │ P0: aisle_id_l1  [🔴 REQUIRED]                 │ │
│  │ Definition: Navigation taxonomy ID              │ │
│  │ Data Type: String                               │ │
│  │                                                  │ │
│  │ Map to: [Dropdown: category_id ▼]              │ │
│  │ Sample values:                                   │ │
│  │   • 101                                         │ │
│  │   • 205                                         │ │
│  │   • 312                                         │ │
│  └────────────────────────────────────────────────┘ │
│                                                       │
│  ┌────────────────────────────────────────────────┐ │
│  │ P0: photo_id  [🔴 REQUIRED]                    │ │
│  │ Definition: Product image identifier            │ │
│  │ Data Type: String                               │ │
│  │                                                  │ │
│  │ Map to: [Dropdown: [Do Not Map] ▼]            │ │
│  │ ⚠️ Unmapped P0 = Pipeline Failure!             │ │
│  └────────────────────────────────────────────────┘ │
│                                                       │
│  ... (8 more P0 attributes) ...                      │
│                                                       │
│  ┌────────────────────────────────────────────────┐ │
│  │ ⚠️ Warning: 1 P0 attribute unmapped             │ │
│  │ Pipeline will fail without required attributes  │ │
│  └────────────────────────────────────────────────┘ │
└────────┬──────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────┐
│   Run P0 Coverage Assessment                         │
│                                                       │
│   For each mapped P0 attribute:                      │
│   1. Count SKUs with data vs missing                 │
│   2. Calculate coverage % = (with_data / total)      │
│   3. Determine status:                               │
│      • 100% → ✅ PASS                                │
│      • 80-99% → ⚠️ WARNING                           │
│      • <80% or unmapped → ❌ FAIL                    │
└────────┬──────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────┐
│   STEP 5: View P0 Coverage Results                   │
│                                                       │
│  ┌────────────────────────────────────────────────┐ │
│  │  ❌ PIPELINE WILL FAIL                          │ │
│  │  P0 Attributes Missing or Poorly Covered        │ │
│  └────────────────────────────────────────────────┘ │
│                                                       │
│  📊 P0 Coverage Summary:                             │
│  ┌──────────┬─────────┬──────────┬─────────┐       │
│  │ Total P0 │ Passed  │ Warnings │ Failed  │       │
│  │    10    │    7    │     2    │    1    │       │
│  └──────────┴─────────┴──────────┴─────────┘       │
│                                                       │
│  📋 Detailed Results:                                │
│  ┌─────────────┬────────────┬──────────┬────────┐  │
│  │ P0 Attr     │ Mapped To  │ Coverage │ Status │  │
│  ├─────────────┼────────────┼──────────┼────────┤  │
│  │ aisle_id_l1 │ category_id│  100%    │ ✅ PASS│  │
│  │ aisle_name  │ cat_name   │  100%    │ ✅ PASS│  │
│  │ size        │ pkg_size   │   87%    │ ⚠️ WARN│  │
│  │ photo_id    │ [NOT MAP]  │    0%    │ ❌ FAIL│  │
│  │ ...         │ ...        │  ...     │ ...    │  │
│  └─────────────┴────────────┴──────────┴────────┘  │
│                                                       │
│  ⚠️ Issues & Recommendations:                        │
│  ┌────────────────────────────────────────────────┐ │
│  │ ❌ photo_id - FAIL                              │ │
│  │ • Issue: P0 not mapped - pipeline failure       │ │
│  │ • Recommendation: Map to merchant image column  │ │
│  │                                                  │ │
│  │ ⚠️ size - WARNING                               │ │
│  │ • Issue: 650 SKUs missing (13% gap)             │ │
│  │ • Recommendation: Fill missing to reach 100%    │ │
│  └────────────────────────────────────────────────┘ │
│                                                       │
│  💾 Export Options:                                  │
│  [ 📥 Download JSON ]  [ 📊 Download CSV ]           │
└──────────────────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────────────┐
│                      RESULT INTERPRETATION                       │
└─────────────────────────────────────────────────────────────────┘

✅ PASS (All P0s at 100%)
   → Pipeline ready to build
   → No action needed
   → Merchant can proceed

⚠️ WARNING (P0s between 80-99%)
   → Pipeline may build but risky
   → Recommend improving coverage
   → Document known gaps

❌ FAIL (P0s unmapped or <80%)
   → Pipeline WILL FAIL
   → CRITICAL: Fix before submission
   → Work with merchant to fill gaps


┌─────────────────────────────────────────────────────────────────┐
│                    STANDALONE MAPPING TOOL                       │
│              (Page 2: Attribute Mapping - Optional)              │
└─────────────────────────────────────────────────────────────────┘

Use when you want to:
• Map P1 (optional) attributes in addition to P0s
• Explore all 113+ enabled attributes
• Generate mapping template for future use
• Plan attributes before running assessment

Workflow:
1. Upload CSV
2. Select Category
3. Map P0s (same as assessment)
4. Map P1s (optional - 100+ attributes)
5. Download mapping JSON

Output: Full mapping config for both P0 and P1 attributes
```

---

## Key Differences: Integrated vs Standalone

| Feature | Integrated (New Assessment) | Standalone (Attr Mapping) |
|---------|----------------------------|---------------------------|
| **Purpose** | Run P0 coverage assessment | Plan/explore all attributes |
| **P0 Mapping** | ✅ Yes | ✅ Yes |
| **P1 Mapping** | ❌ No (P0 only) | ✅ Yes (optional) |
| **Validation** | ✅ Coverage calculated | ❌ No validation |
| **Output** | P0 coverage report | Mapping configuration |
| **Use Case** | Pre-submission check | Attribute exploration |

---

## Data Flow Architecture

```
┌──────────────────────────────────────┐
│  Green Pipe Attribute SOT.xlsx       │
│  ┌────────────────────────────────┐  │
│  │ Tab: P0A SOT by Category       │  │
│  │ - Column C: Categories (23)    │  │
│  │ - Column E: P0 attrs per cat   │  │
│  └────────────┬───────────────────┘  │
└───────────────┼──────────────────────┘
                │
                ▼
┌───────────────────────────────────────┐
│  utils/attribute_loader.py            │
│  - get_categories()                   │
│  - get_p0_attributes(category)        │
│  - get_attribute_details(attr)        │
└───────────────┬───────────────────────┘
                │
                ▼
┌───────────────────────────────────────┐
│  pages/1_New_Assessment.py            │
│  Step 3: Select category              │
│  Step 4: Map P0s to merchant cols     │
│  Step 5: Calculate & show coverage    │
└───────────────┬───────────────────────┘
                │
                ▼
┌───────────────────────────────────────┐
│  P0 Coverage Report                   │
│  - JSON export                        │
│  - CSV export                         │
│  - PASS/WARNING/FAIL status           │
└───────────────────────────────────────┘
```
