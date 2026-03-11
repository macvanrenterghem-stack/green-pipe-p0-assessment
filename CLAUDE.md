# Merchant Quality Assessment Tool

## What This Project Is
A Streamlit web app for DoorDash Enterprise Partner Managers (EPMs)
to validate merchant CSV catalogs before submission to the Green
Pipeline. EPMs upload a merchant CSV, map columns to required
attributes, and get a pass/fail coverage report.

## Who Uses This
Enterprise Partner Managers (EPMs) at DoorDash — not engineers.
UI must stay simple, clear, and non-technical.

## How To Run Locally
cd "/Users/mac.vanrenterghem/Desktop/GP Asessments /merchant-quality-assessment"
source venv/bin/activate
streamlit run app.py

Or: bash start_app.sh
Opens at http://localhost:8501

## Key Files — Read These Before Touching Anything
- app.py — main entry point and navigation
- pages/1_New_Assessment.py — the primary 5-step EPM workflow (most important file)
- pages/2_Attribute_Mapping.py — standalone attribute explorer
- utils/attribute_loader.py — CRITICAL: loads P0/P1 attributes from SOT Excel
- core/csv_processor.py — CSV reading and fuzzy column matching
- core/database.py — SQLite assessment history
- config.py — thresholds, validation rules, field definitions
- data/Green Pipe Attribute SOT.xlsx — master Source of Truth, never modify this file

## The SOT Excel Structure — Understand This Before Any Attribute Work
- Sheet "P0A SOT by Category": Column C = category name, Column E = P0 attributes for that category
- Sheet "Attribute Data": full attribute catalog, enabled flags, data types, handling rules
- There are 23 predefined categories (Alcohol, Bakery, Electronics, etc.)
- P0 attributes = required for pipeline build. Missing = pipeline failure
- P1 attributes = not required but improve data quality

## Validation Rules — Never Change These Without Asking
- 100% P0 coverage = ✅ PASS
- 80-99% P0 coverage = ⚠️ WARNING
- Below 80% = ❌ FAIL
- Any unmapped P0 attribute = ❌ FAIL (automatic, no exceptions)

## Tech Stack
- Python 3.9+
- Streamlit (UI framework)
- Pandas (CSV processing)
- Pydantic (data validation)
- SQLite (local assessment history, no external database)
- Plotly (charts)
- openpyxl (Excel reading)

## DoorDash Branding
This tool should look and feel like a DoorDash internal product.
Follow DoorDash brand colors, fonts, and UI patterns throughout.

## Rules For This Project
- Never modify data/Green Pipe Attribute SOT.xlsx
- Never commit .env files
- Always work on a feature branch, never commit to main
- After any significant change, remind me to run the app and
  visually verify the EPM workflow still works end to end
- Keep the UI simple — the user is an EPM, not an engineer

## Current State
Tool is production-ready with full assessment workflow,
attribute mapping, coverage reporting, and assessment history.
