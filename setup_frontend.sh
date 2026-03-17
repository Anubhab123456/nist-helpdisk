#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# setup_frontend.sh
# ─────────────────────────────────────────────────────────────────────────────
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FRONTEND_DIR="$SCRIPT_DIR/frontend"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  NIST Helpdesk – Frontend Setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

cd "$FRONTEND_DIR"

if ! command -v node &>/dev/null; then
  echo "❌ Node.js not found. Install Node 18+ from https://nodejs.org"
  exit 1
fi

echo "✓ Node $(node -v) / npm $(npm -v) detected"
echo "→ Installing npm dependencies…"
npm install

echo ""
echo "✅ Frontend setup complete!"
echo "   Run:  cd frontend && npm run dev"
