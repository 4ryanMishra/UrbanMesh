# UrbanMesh GitHub Readiness Verification Script
# Run this before pushing to GitHub

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "UrbanMesh GitHub Readiness Check" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$allPassed = $true

# Check 1: .gitignore exists
Write-Host "[1/8] Checking .gitignore..." -NoNewline
if (Test-Path ".gitignore") {
    Write-Host " ✓ PASS" -ForegroundColor Green
} else {
    Write-Host " ✗ FAIL" -ForegroundColor Red
    $allPassed = $false
}

# Check 2: LICENSE exists
Write-Host "[2/8] Checking LICENSE..." -NoNewline
if (Test-Path "LICENSE") {
    Write-Host " ✓ PASS" -ForegroundColor Green
} else {
    Write-Host " ✗ FAIL" -ForegroundColor Red
    $allPassed = $false
}

# Check 3: docs/ folder exists
Write-Host "[3/8] Checking docs/ folder..." -NoNewline
if (Test-Path "docs") {
    Write-Host " ✓ PASS" -ForegroundColor Green
} else {
    Write-Host " ✗ FAIL" -ForegroundColor Red
    $allPassed = $false
}

# Check 4: No .env files
Write-Host "[4/8] Checking for .env files..." -NoNewline
$envFiles = Get-ChildItem -Recurse -Filter "*.env" -ErrorAction SilentlyContinue
if ($envFiles.Count -eq 0) {
    Write-Host " ✓ PASS (none found)" -ForegroundColor Green
} else {
    Write-Host " ✗ FAIL (found $($envFiles.Count))" -ForegroundColor Red
    $envFiles | ForEach-Object { Write-Host "  - $($_.FullName)" -ForegroundColor Yellow }
    $allPassed = $false
}

# Check 5: Documents/ folder should be excluded
Write-Host "[5/8] Checking Documents/ exclusion..." -NoNewline
if (Test-Path "Documents") {
    $gitignoreContent = Get-Content ".gitignore" -Raw
    if ($gitignoreContent -match "Documents/") {
        Write-Host " ✓ PASS (exists but in .gitignore)" -ForegroundColor Green
    } else {
        Write-Host " ✗ FAIL (exists but NOT in .gitignore)" -ForegroundColor Red
        $allPassed = $false
    }
} else {
    Write-Host " ✓ PASS (folder doesn't exist)" -ForegroundColor Green
}

# Check 6: Large files check
Write-Host "[6/8] Checking for large files (>50MB)..." -NoNewline
$largeFiles = Get-ChildItem -Recurse -File -ErrorAction SilentlyContinue | Where-Object { $_.Length -gt 50MB }
if ($largeFiles.Count -eq 0) {
    Write-Host " ✓ PASS (none found)" -ForegroundColor Green
} else {
    Write-Host " ✗ FAIL (found $($largeFiles.Count))" -ForegroundColor Red
    $largeFiles | ForEach-Object { 
        $sizeMB = [math]::Round($_.Length/1MB, 2)
        $sizeStr = "$sizeMB MB"
        Write-Host "  - $($_.FullName) ($sizeStr)" -ForegroundColor Yellow 
    }
    $allPassed = $false
}

# Check 7: README.md has badges
Write-Host "[7/8] Checking README.md badges..." -NoNewline
if (Test-Path "README.md") {
    $readmeContent = Get-Content "README.md" -Raw
    if ($readmeContent -match "shields.io") {
        Write-Host " ✓ PASS" -ForegroundColor Green
    } else {
        Write-Host " ⚠ WARNING (no badges found)" -ForegroundColor Yellow
    }
} else {
    Write-Host " ✗ FAIL (README.md not found)" -ForegroundColor Red
    $allPassed = $false
}

# Check 8: Security audit document exists
Write-Host "[8/8] Checking SECURITY_AUDIT.md..." -NoNewline
if (Test-Path "SECURITY_AUDIT.md") {
    Write-Host " ✓ PASS" -ForegroundColor Green
} else {
    Write-Host " ✗ FAIL" -ForegroundColor Red
    $allPassed = $false
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan

# Summary
if ($allPassed) {
    Write-Host "✓ ALL CHECKS PASSED!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Your repository is ready for GitHub!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Cyan
    Write-Host "1. git init" -ForegroundColor White
    Write-Host "2. git add ." -ForegroundColor White
    Write-Host "3. git commit -m 'Initial commit: UrbanMesh Digital Twin Platform'" -ForegroundColor White
    Write-Host "4. Follow GITHUB_SETUP.md for detailed instructions" -ForegroundColor White
} else {
    Write-Host "✗ SOME CHECKS FAILED" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please fix the issues above before pushing to GitHub." -ForegroundColor Yellow
    Write-Host "See SECURITY_AUDIT.md for more details." -ForegroundColor Yellow
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Additional info
Write-Host "Documentation:" -ForegroundColor Cyan
Write-Host "  - SECURITY_AUDIT.md     : Security audit report" -ForegroundColor White
Write-Host "  - GITHUB_SETUP.md       : Step-by-step GitHub setup" -ForegroundColor White
Write-Host "  - GITHUB_READY_SUMMARY.md : Complete summary" -ForegroundColor White
Write-Host ""
