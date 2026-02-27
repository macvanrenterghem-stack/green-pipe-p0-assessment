# Green Pipe P0 Attribute Assessment Tool

A Streamlit web application for assessing merchant data quality against Green Pipeline P0 attribute requirements.

## 🎯 Purpose

This tool helps EPMs and retail teams:
- Select merchant product category
- Map P0 (required) attributes to merchant data columns
- Validate P0 attribute coverage
- Get clear pass/fail feedback for pipeline readiness
- Export assessment reports (JSON/CSV)

## 🚀 Features

- **Category-Driven Validation** - P0 requirements based on 23 product categories
- **Interactive Mapping** - Easy dropdown interface for column mapping
- **Real-Time Feedback** - Instant coverage calculation and status
- **Pipeline Failure Prevention** - Clear warnings for unmapped or low-coverage P0s
- **Export Options** - Download reports in JSON or CSV format
- **Session-Based** - Results auto-clear when browser closes

## 📊 How It Works

### 5-Step Assessment Process

1. **Merchant Info** - Enter merchant details and EPM contact
2. **Upload CSV** - Upload merchant catalog file
3. **Select Category** - Choose from 23 categories (Bakery, Alcohol, etc.)
4. **Map P0 Attributes** - Map each required P0 attribute to merchant columns
5. **View Results** - See pass/fail status with detailed coverage metrics

### Coverage Thresholds

| Coverage | Status | Impact |
|----------|--------|--------|
| 100% | ✅ PASS | Ready for pipeline |
| 80-99% | ⚠️ WARNING | May work but risky |
| <80% | ❌ FAIL | Pipeline will fail |
| Unmapped | ❌ FAIL | Critical - must fix |

## 🗂️ Data Source

All P0 requirements come from:
- **File:** `data/Green Pipe Attribute SOT.xlsx`
- **Tab:** "P0A SOT by Category"
- **Updates:** P0s automatically sync with SOT

## 🛠️ Tech Stack

- **Framework:** Streamlit
- **Language:** Python 3.9+
- **Database:** SQLite (ephemeral/session-only)
- **Dependencies:** See `requirements.txt`

## 📁 Project Structure

```
merchant-quality-assessment/
├── app.py                          # Main Streamlit app (home page)
├── pages/
│   ├── 1_New_Assessment.py         # P0 assessment workflow
│   └── 2_Attribute_Mapping.py      # Standalone mapping tool (P0 + P1)
├── core/
│   ├── csv_processor.py            # CSV handling utilities
│   ├── database.py                 # SQLite database operations
│   └── models.py                   # Data models (Pydantic)
├── utils/
│   └── attribute_loader.py         # Loads P0/P1 from Excel SOT
├── data/
│   └── Green Pipe Attribute SOT.xlsx  # Source of truth for attributes
├── .streamlit/
│   └── config.toml                 # App configuration (theme, etc.)
├── requirements.txt                # Python dependencies
└── DEPLOYMENT_GUIDE.md             # Full deployment instructions
```

## 🚀 Local Development

### Setup

```bash
# Clone repository
git clone https://github.com/YOUR-USERNAME/green-pipe-p0-assessment.git
cd green-pipe-p0-assessment

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Run Locally

```bash
streamlit run app.py
```

App opens at `http://localhost:8501`

## ☁️ Deployment

Deployed on **Streamlit Cloud** (free tier).

**Live App:** `https://YOUR-APP-NAME.streamlit.app`

See [`DEPLOYMENT_GUIDE.md`](DEPLOYMENT_GUIDE.md) for full deployment instructions.

### Quick Deploy

1. Push code to GitHub
2. Connect repository on Streamlit Cloud
3. Deploy! (takes 2-3 minutes)

## 📝 Usage

### For EPMs

1. **Access the app** - Click the shared link
2. **Run assessment** - Follow 5-step workflow
3. **Review results** - See which P0s pass/fail
4. **Export report** - Download JSON or CSV
5. **Work with merchant** - Fix critical issues before pipeline submission

### For Managers

- Monitor assessment completion (10+ per month)
- Review common P0 gaps across merchants
- Track data quality improvements

## 🔄 Making Updates

```bash
# Make changes locally
# Test: streamlit run app.py

# Push to GitHub
git add .
git commit -m "Description of changes"
git push

# Streamlit auto-deploys in 2-3 minutes
```

## 📚 Documentation

- **DEPLOYMENT_GUIDE.md** - How to deploy to Streamlit Cloud
- **README_P0_ASSESSMENT.md** - Technical documentation
- **QUICKSTART.md** - Quick start guide for users
- **WORKFLOW_DIAGRAM.md** - Visual workflow explanation

## 🔒 Security

- **Session-based** - No permanent data storage (by design)
- **Ephemeral database** - Resets on deployment
- **No sensitive data** - Merchant CSVs not stored
- **Private repo** - Code and Excel SOT only visible to authorized users
- **Access control** - Can restrict to `@doordash.com` emails (optional)

## 🐛 Known Issues

None currently! 🎉

## 📈 Future Enhancements

- [ ] Auto-suggest column mappings based on name similarity
- [ ] Data type validation (String, ENUM, etc.)
- [ ] Batch assessment for multiple merchants
- [ ] Historical comparison across assessments
- [ ] Email notifications for completed assessments

## 👥 Team

Built for DoorDash Green Pipeline Team

---

**Need help?** See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) or contact the team.
