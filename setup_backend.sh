#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# setup_backend.sh
# Run once to set up the Python virtual environment and install dependencies.
# ─────────────────────────────────────────────────────────────────────────────
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/backend"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  NIST Helpdesk – Backend Setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

cd "$BACKEND_DIR"

# Check Python
if ! command -v python3 &>/dev/null; then
  echo "❌ python3 not found. Install Python 3.10+ first."
  exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "✓ Python $PYTHON_VERSION detected"

# Create venv
if [ ! -d ".venv" ]; then
  echo "→ Creating virtual environment…"
  python3 -m venv .venv
fi

source .venv/bin/activate
echo "✓ Virtual environment activated"

# Upgrade pip
pip install --upgrade pip -q

# Install dependencies
echo "→ Installing Python dependencies (this takes a few minutes the first time)…"
pip install -r requirements.txt

# Create .env if missing
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo ""
  echo "⚠️  .env file created from template."
  echo "   OPEN backend/.env and set your ANTHROPIC_API_KEY before starting."
fi

# Create data directories
mkdir -p data/chroma_db data/logs

echo ""
echo "✅ Backend setup complete!"
echo ""
echo "Next steps:"
echo "  1.  Edit  backend/.env  and add your ANTHROPIC_API_KEY"
echo "  2.  Run:  cd backend && source .venv/bin/activate && python main.py"
