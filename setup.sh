#!/bin/bash
# Quick setup script for OpenClaw News Skill

echo "🚀 Setting up OpenClaw News Skill..."

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Create virtual environment (optional but recommended)
echo ""
read -p "Create virtual environment? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python3 -m venv venv
    source venv/bin/activate
    echo "✓ Virtual environment created"
fi

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
mkdir -p logs data

# Make setup script executable
chmod +x setup.sh

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit config/config.yaml to add your Hermes API details"
echo "2. Run: python main.py --test-fetch   (test news fetching)"
echo "3. Run: python main.py --test-hermes   (test Hermes connection)"
echo "4. Run: python main.py --dry-run       (test full workflow)"
echo "5. Run: python main.py --schedule      (start daily automation)"
echo ""
