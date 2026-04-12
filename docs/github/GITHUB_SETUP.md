# GitHub Setup Guide for UrbanMesh

This guide will help you publish UrbanMesh to GitHub safely and professionally.

## Pre-Flight Checklist

Before pushing to GitHub, verify:

- [x] Security audit completed (see `SECURITY_AUDIT.md`)
- [x] All markdown files organized in `docs/` folder
- [x] `.gitignore` file created and configured
- [x] No sensitive information in codebase
- [x] README.md is up to date

## Step 1: Initialize Git Repository

If you haven't already initialized Git:

```bash
git init
```

## Step 2: Review What Will Be Committed

Check which files will be included:

```bash
git status
```

Verify that these are **NOT** listed (they should be ignored):
- `.hypothesis/`
- `.pytest_cache/`
- `.kiro/`
- `Documents/`
- `__pycache__/`
- `node_modules/`
- `.vscode/`

## Step 3: Stage All Files

```bash
git add .
```

## Step 4: Create Initial Commit

```bash
git commit -m "Initial commit: UrbanMesh Digital Twin Platform

- Real-time predictive digital twin for urban infrastructure
- FastAPI backend with simulation engine
- React + TypeScript frontend with Leaflet maps
- Property-based testing with Hypothesis
- Demo mode with pre-configured scenarios
- Comprehensive documentation"
```

## Step 5: Create GitHub Repository

1. Go to [github.com/new](https://github.com/new)
2. Fill in repository details:
   - **Repository name**: `urbanmesh-digital-twin`
   - **Description**: `Real-time predictive digital twin for urban infrastructure management in Tambaram, Chennai`
   - **Visibility**: ✅ **Public**
   - **Initialize repository**: ❌ Do NOT check any boxes (no README, no .gitignore, no license)

3. Click "Create repository"

## Step 6: Connect Local Repository to GitHub

Replace `YOUR_USERNAME` with your GitHub username:

```bash
git remote add origin https://github.com/YOUR_USERNAME/urbanmesh-digital-twin.git
git branch -M main
git push -u origin main
```

## Step 7: Verify Upload

1. Go to your repository on GitHub
2. Verify the following structure:

```
urbanmesh-digital-twin/
├── backend/
├── frontend/
├── demo/
├── docs/              ← All markdown files organized here
├── .gitignore         ← Root gitignore
├── README.md
├── SECURITY_AUDIT.md
├── GITHUB_SETUP.md
└── start scripts (.bat, .sh, .ps1)
```

3. Verify these are **NOT** present:
   - ❌ `.hypothesis/`
   - ❌ `.pytest_cache/`
   - ❌ `.kiro/`
   - ❌ `Documents/`
   - ❌ `__pycache__/`
   - ❌ `node_modules/`

## Step 8: Add Repository Topics (Optional but Recommended)

On your GitHub repository page:

1. Click "⚙️ Settings" (or the gear icon near "About")
2. Add topics:
   - `digital-twin`
   - `urban-infrastructure`
   - `smart-city`
   - `fastapi`
   - `react`
   - `typescript`
   - `python`
   - `real-time-simulation`
   - `waste-management`
   - `traffic-optimization`

## Step 9: Enable GitHub Features

### Security Features

1. Go to **Settings** → **Security** → **Code security and analysis**
2. Enable:
   - ✅ Dependency graph
   - ✅ Dependabot alerts
   - ✅ Dependabot security updates
   - ✅ Secret scanning (if available)

### Branch Protection (Optional for Solo Project)

If you want to protect the main branch:

1. Go to **Settings** → **Branches**
2. Add rule for `main` branch
3. Enable:
   - Require pull request reviews before merging
   - Require status checks to pass before merging

## Step 10: Add a LICENSE File

Create a LICENSE file with MIT License:

```bash
# Create LICENSE file
cat > LICENSE << 'EOF'
MIT License

Copyright (c) 2026 UrbanMesh Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
EOF

git add LICENSE
git commit -m "Add MIT License"
git push
```

## Step 11: Update Repository Description

On your GitHub repository page:

1. Click "⚙️" next to "About"
2. Add:
   - **Description**: `Real-time predictive digital twin for urban infrastructure management in Tambaram, Chennai`
   - **Website**: (if you deploy it)
   - **Topics**: (see Step 8)

## Step 12: Create a Stunning README Badge Section (Optional)

Add badges to your README.md:

```markdown
# UrbanMesh Digital Twin Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Node.js 18+](https://img.shields.io/badge/node-18+-green.svg)](https://nodejs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18+-61DAFB.svg)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5+-3178C6.svg)](https://www.typescriptlang.org/)

**Real-time predictive digital twin for urban infrastructure management in Tambaram, Chennai**
```

## Troubleshooting

### Issue: "remote: Repository not found"

**Solution**: Verify your GitHub username and repository name are correct.

```bash
git remote -v  # Check current remote
git remote set-url origin https://github.com/CORRECT_USERNAME/urbanmesh-digital-twin.git
```

### Issue: "failed to push some refs"

**Solution**: Pull first if the remote has changes:

```bash
git pull origin main --rebase
git push origin main
```

### Issue: Large files rejected

**Solution**: GitHub has a 100MB file size limit. Check for large files:

```bash
find . -type f -size +50M
```

If found, add them to `.gitignore` and remove from Git:

```bash
git rm --cached path/to/large/file
git commit -m "Remove large file"
```

### Issue: Accidentally committed sensitive data

**Solution**: Remove from history using BFG Repo-Cleaner or git-filter-repo:

```bash
# Install BFG
# Download from: https://rtyley.github.io/bfg-repo-cleaner/

# Remove sensitive file
java -jar bfg.jar --delete-files sensitive-file.txt

# Clean up
git reflog expire --expire=now --all
git gc --prune=now --aggressive

# Force push (WARNING: Rewrites history)
git push origin main --force
```

## Post-Publication Checklist

After successfully pushing to GitHub:

- [ ] Repository is public and accessible
- [ ] README displays correctly
- [ ] Documentation is organized in `docs/` folder
- [ ] No sensitive files are visible
- [ ] LICENSE file is present
- [ ] Repository topics are added
- [ ] Security features are enabled
- [ ] Repository description is set

## Sharing Your Repository

Share your repository with:

```
https://github.com/YOUR_USERNAME/urbanmesh-digital-twin
```

### Social Media Post Template

```
🚀 Just published UrbanMesh - a real-time predictive digital twin for urban infrastructure!

✨ Features:
- Real-time simulation at 60x speed
- Overflow prediction 15+ minutes in advance
- Auto-dispatch waste trucks with optimized routing
- Emergency vehicle rerouting around congestion
- Property-based testing for correctness

🛠️ Built with: Python, FastAPI, React, TypeScript, Leaflet

Check it out: https://github.com/YOUR_USERNAME/urbanmesh-digital-twin

#DigitalTwin #SmartCity #UrbanTech #Python #React #OpenSource
```

## Next Steps

1. **Star your own repository** (why not? 😄)
2. **Share with the community** (Reddit, Twitter, LinkedIn)
3. **Add to your portfolio** (great project showcase!)
4. **Consider adding**:
   - GitHub Actions for CI/CD
   - Automated testing on push
   - Deployment workflows
   - Issue templates
   - Pull request templates

## Need Help?

- GitHub Docs: https://docs.github.com
- Git Basics: https://git-scm.com/book/en/v2
- GitHub Community: https://github.community

---

**Congratulations! Your UrbanMesh repository is now live on GitHub! 🎉**
