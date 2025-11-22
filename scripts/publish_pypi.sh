#!/bin/bash

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Vanaras PyPI Publisher ===${NC}"
echo "This script will upload your package to PyPI so users can 'pip install' it."
echo ""

# 1. Check for artifacts
if [ ! -d "dist" ]; then
    echo -e "${RED}Error: 'dist/' directory not found.${NC}"
    echo "Please run 'python -m build' first."
    exit 1
fi

echo -e "${GREEN}Found build artifacts in dist/:${NC}"
ls -1 dist/
echo ""

# 2. Check for Twine
if ! command -v twine &> /dev/null; then
    echo "Twine is not installed. Installing..."
    pip install twine
fi

# 3. Upload
echo "To upload to PyPI, you need an API Token."
echo "Go to https://pypi.org/manage/account/token/ to create one."
echo "Username: __token__"
echo ""
read -p "Enter your PyPI API Token (pypi-xxxxxxxx): " PYPI_TOKEN

if [ -n "$PYPI_TOKEN" ]; then
    echo -e "${BLUE}Uploading to PyPI...${NC}"
    twine upload dist/* -u __token__ -p "$PYPI_TOKEN"
else
    echo "Upload cancelled."
fi
