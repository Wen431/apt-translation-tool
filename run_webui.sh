#!/bin/bash
echo "🚀 Starting CSV Pipeline WebUI (Mac/Linux)..."

# 1. Check for Python
if ! command -v python3 &> /dev/null
then
    echo "❌ Error: python3 could not be found."
    exit 1
fi

# 2. Create venv
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment (venv)..."
    python3 -m venv venv
fi

# 3. Activate and install
source venv/bin/activate
echo "📥 Installing dependencies (requirements.txt)..."
pip install -r requirements.txt

# 4. Start
echo "🌐 Launching at http://localhost:8000"
# Open browser (cross-platform)
if [[ "$OSTYPE" == "darwin"* ]]; then
    open "http://localhost:8000"
else
    xdg-open "http://localhost:8000" 2>/dev/null || echo "Please open http://localhost:8000 in your browser"
fi

python3 web_server.py
