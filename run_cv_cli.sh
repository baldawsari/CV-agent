#!/bin/bash

# Wrapper script for CV CLI with PDF export support on macOS
# This ensures PDF export works without manual environment setup

echo "🚀 Running CV Optimizer with PDF export support..."
echo ""

# Run the CV CLI
python3 cv_cli.py "$@"

echo ""
echo "✅ Done!"
