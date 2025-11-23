#!/bin/bash

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Vanaras Dual-Repo Push Tool ===${NC}"
echo "This script will help you push both your Framework and Platform repositories."
echo ""

# 1. Framework Repo
echo -e "${GREEN}1. Setting up Framework Repository (Public)...${NC}"
cd "$(dirname "$0")/.." || exit
CURRENT_DIR=$(pwd)
echo "Location: $CURRENT_DIR"

EXISTING_REMOTE=$(git remote get-url origin 2>/dev/null)

if [ -n "$EXISTING_REMOTE" ]; then
    echo "Found existing remote: $EXISTING_REMOTE"
    read -p "Use this remote? (y/n): " USE_EXISTING
    if [[ "$USE_EXISTING" =~ ^[Yy]$ ]]; then
        echo "Pushing Framework to origin..."
        git push -u origin core-framework-local
    else
        read -p "Enter new Framework Repo URL: " FRAMEWORK_URL
        git remote set-url origin "$FRAMEWORK_URL"
        echo "Pushing Framework to origin..."
        git push -u origin core-framework-local
    fi
else
    read -p "Enter your PUBLIC GitHub Repo URL for the Framework: " FRAMEWORK_URL
    if [ -n "$FRAMEWORK_URL" ]; then
        git remote add origin "$FRAMEWORK_URL"
        echo "Pushing Framework to origin..."
        git push -u origin core-framework-local
    fi
fi

echo ""

# 2. Platform Repo
echo -e "${GREEN}2. Setting up Platform Repository (Private)...${NC}"
PLATFORM_DIR="../vanaras-platform"

if [ -d "$PLATFORM_DIR" ]; then
    cd "$PLATFORM_DIR" || exit
    echo "Location: $(pwd)"
    
    read -p "Enter your PRIVATE GitHub Repo URL for the Platform (e.g., https://github.com/user/vanaras-platform.git): " PLATFORM_URL
    
    if [ -n "$PLATFORM_URL" ]; then
        git remote remove origin 2>/dev/null
        git remote add origin "$PLATFORM_URL"
        echo "Pushing Platform to origin..."
        git push -u origin main
    else
        echo "Skipping Platform push."
    fi
else
    echo "Error: Platform directory not found at $PLATFORM_DIR"
fi

echo ""
echo -e "${BLUE}=== Done! ===${NC}"
