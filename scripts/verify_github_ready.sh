#!/bin/bash
# UrbanMesh GitHub Readiness Verification Script
# Run this before pushing to GitHub

echo "========================================"
echo "UrbanMesh GitHub Readiness Check"
echo "========================================"
echo ""

all_passed=true

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Check 1: .gitignore exists
echo -n "[1/8] Checking .gitignore..."
if [ -f ".gitignore" ]; then
    echo -e " ${GREEN}✓ PASS${NC}"
else
    echo -e " ${RED}✗ FAIL${NC}"
    all_passed=false
fi

# Check 2: LICENSE exists
echo -n "[2/8] Checking LICENSE..."
if [ -f "LICENSE" ]; then
    echo -e " ${GREEN}✓ PASS${NC}"
else
    echo -e " ${RED}✗ FAIL${NC}"
    all_passed=false
fi

# Check 3: docs/ folder exists
echo -n "[3/8] Checking docs/ folder..."
if [ -d "docs" ]; then
    echo -e " ${GREEN}✓ PASS${NC}"
else
    echo -e " ${RED}✗ FAIL${NC}"
    all_passed=false
fi

# Check 4: No .env files
echo -n "[4/8] Checking for .env files..."
env_count=$(find . -name "*.env" -type f 2>/dev/null | wc -l)
if [ "$env_count" -eq 0 ]; then
    echo -e " ${GREEN}✓ PASS (none found)${NC}"
else
    echo -e " ${RED}✗ FAIL (found $env_count)${NC}"
    find . -name "*.env" -type f 2>/dev/null | while read file; do
        echo -e "  ${YELLOW}- $file${NC}"
    done
    all_passed=false
fi

# Check 5: Documents/ folder should be excluded
echo -n "[5/8] Checking Documents/ exclusion..."
if [ -d "Documents" ]; then
    if grep -q "Documents/" .gitignore 2>/dev/null; then
        echo -e " ${GREEN}✓ PASS (exists but in .gitignore)${NC}"
    else
        echo -e " ${RED}✗ FAIL (exists but NOT in .gitignore)${NC}"
        all_passed=false
    fi
else
    echo -e " ${GREEN}✓ PASS (folder doesn't exist)${NC}"
fi

# Check 6: Large files check
echo -n "[6/8] Checking for large files (>50MB)..."
large_count=$(find . -type f -size +50M 2>/dev/null | wc -l)
if [ "$large_count" -eq 0 ]; then
    echo -e " ${GREEN}✓ PASS (none found)${NC}"
else
    echo -e " ${RED}✗ FAIL (found $large_count)${NC}"
    find . -type f -size +50M 2>/dev/null | while read file; do
        size=$(du -h "$file" | cut -f1)
        echo -e "  ${YELLOW}- $file ($size)${NC}"
    done
    all_passed=false
fi

# Check 7: README.md has badges
echo -n "[7/8] Checking README.md badges..."
if [ -f "README.md" ]; then
    if grep -q "shields.io" README.md; then
        echo -e " ${GREEN}✓ PASS${NC}"
    else
        echo -e " ${YELLOW}⚠ WARNING (no badges found)${NC}"
    fi
else
    echo -e " ${RED}✗ FAIL (README.md not found)${NC}"
    all_passed=false
fi

# Check 8: Security audit document exists
echo -n "[8/8] Checking SECURITY_AUDIT.md..."
if [ -f "SECURITY_AUDIT.md" ]; then
    echo -e " ${GREEN}✓ PASS${NC}"
else
    echo -e " ${RED}✗ FAIL${NC}"
    all_passed=false
fi

echo ""
echo "========================================"

# Summary
if [ "$all_passed" = true ]; then
    echo -e "${GREEN}✓ ALL CHECKS PASSED!${NC}"
    echo ""
    echo -e "${GREEN}Your repository is ready for GitHub!${NC}"
    echo ""
    echo -e "${CYAN}Next steps:${NC}"
    echo "1. git init"
    echo "2. git add ."
    echo "3. git commit -m 'Initial commit: UrbanMesh Digital Twin Platform'"
    echo "4. Follow GITHUB_SETUP.md for detailed instructions"
else
    echo -e "${RED}✗ SOME CHECKS FAILED${NC}"
    echo ""
    echo -e "${YELLOW}Please fix the issues above before pushing to GitHub.${NC}"
    echo -e "${YELLOW}See SECURITY_AUDIT.md for more details.${NC}"
fi

echo "========================================"
echo ""

# Additional info
echo -e "${CYAN}Documentation:${NC}"
echo "  - SECURITY_AUDIT.md     : Security audit report"
echo "  - GITHUB_SETUP.md       : Step-by-step GitHub setup"
echo "  - GITHUB_READY_SUMMARY.md : Complete summary"
echo ""
