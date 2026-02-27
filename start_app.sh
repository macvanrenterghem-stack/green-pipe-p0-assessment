#!/bin/bash
# Startup script for Green Pipeline Attribute Mapping Tool

echo "🚀 Starting Green Pipeline Attribute Mapping Tool..."
echo ""

# Navigate to the script directory
cd "$(dirname "$0")"

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Creating one..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies if needed
if ! python -c "import streamlit" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
    echo "✅ Dependencies installed"
fi

# Check for SOT file
if [ ! -f "../Green Pipe Attribute SOT.xlsx" ]; then
    echo ""
    echo "⚠️  WARNING: Green Pipe Attribute SOT.xlsx not found"
    echo "   Expected location: $(cd ..; pwd)/Green Pipe Attribute SOT.xlsx"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Launch Streamlit
echo ""
echo "✅ Launching Streamlit app..."
echo "   Navigate to 'Attribute Mapping' in the sidebar"
echo ""
streamlit run app.py
