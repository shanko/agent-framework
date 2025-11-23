# Branch Protection Rules for Vanaras

This document outlines the branch protection rules to be configured on GitHub.

## Main Branch Protection

### Branch: `main`

**Settings → Branches → Add rule → Branch name pattern: `main`**

#### Protect matching branches

- [x] **Require a pull request before merging**
  - [x] Require approvals: **1** (increase to 2 for production)
  - [x] Dismiss stale pull request approvals when new commits are pushed
  - [x] Require review from Code Owners (if CODEOWNERS file exists)
  - [ ] Restrict who can dismiss pull request reviews (optional)
  - [x] Allow specified actors to bypass required pull requests (only for emergencies)

- [x] **Require status checks to pass before merging**
  - [x] Require branches to be up to date before merging
  - Required status checks:
    - `tests` (pytest)
    - `lint` (if configured)
    - `build` (if configured)

- [x] **Require conversation resolution before merging**
  - All review comments must be resolved

- [x] **Require signed commits**
  - Ensures commits are verified

- [x] **Require linear history**
  - Prevents merge commits (use squash or rebase)

- [x] **Require deployments to succeed before merging** (if applicable)

#### Rules applied to administrators

- [x] **Include administrators**
  - Even admins must follow these rules

#### Restrictions

- [x] **Restrict who can push to matching branches**
  - Only allow: Repository administrators
  - Or: Specific users/teams

#### Additional Settings

- [x] **Do not allow bypassing the above settings**
- [x] **Allow force pushes**: **Disabled**
- [x] **Allow deletions**: **Disabled**

---

## Development Branch Protection

### Branch: `develop` (if using GitFlow)

**Settings → Branches → Add rule → Branch name pattern: `develop`**

#### Protect matching branches

- [x] **Require a pull request before merging**
  - [x] Require approvals: **1**
  - [x] Dismiss stale pull request approvals when new commits are pushed

- [x] **Require status checks to pass before merging**
  - [x] Require branches to be up to date before merging
  - Required status checks:
    - `tests`

- [x] **Require conversation resolution before merging**

- [ ] Require signed commits (optional for develop)

#### Rules applied to administrators

- [x] **Include administrators**

#### Additional Settings

- [x] **Allow force pushes**: **Disabled**
- [x] **Allow deletions**: **Disabled**

---

## Feature Branch Pattern

### Branch: `feature/*`

**Settings → Branches → Add rule → Branch name pattern: `feature/*`**

#### Protect matching branches

- [x] **Require status checks to pass before merging**
  - Required status checks:
    - `tests`

- [ ] Other protections (optional for feature branches)

---

## Release Branch Pattern

### Branch: `release/*`

**Settings → Branches → Add rule → Branch name pattern: `release/*`**

#### Protect matching branches

- [x] **Require a pull request before merging**
  - [x] Require approvals: **2**
  - [x] Require review from Code Owners

- [x] **Require status checks to pass before merging**
  - [x] Require branches to be up to date before merging
  - Required status checks:
    - `tests`
    - `build`
    - `integration-tests`

- [x] **Require signed commits**

- [x] **Do not allow bypassing the above settings**
- [x] **Allow force pushes**: **Disabled**
- [x] **Allow deletions**: **Disabled**

---

## Enterprise Branch Pattern

### Branch: `enterprise/*`

**Settings → Branches → Add rule → Branch name pattern: `enterprise/*`**

#### Protect matching branches

- [x] **Require a pull request before merging**
  - [x] Require approvals: **2**
  - [x] Require review from Code Owners

- [x] **Require status checks to pass before merging**
  - Required status checks:
    - `tests`
    - `security-scan`

- [x] **Require signed commits**

- [x] **Restrict who can push to matching branches**
  - Only: Enterprise team members

- [x] **Do not allow bypassing the above settings**
- [x] **Allow force pushes**: **Disabled**
- [x] **Allow deletions**: **Disabled**

---

## General Repository Settings

### Settings → General

**Pull Requests**:
- [x] Allow squash merging
  - Default to pull request title
- [ ] Allow merge commits (disabled)
- [ ] Allow rebase merging (disabled)
- [x] Always suggest updating pull request branches
- [x] Allow auto-merge
- [x] Automatically delete head branches

**Pushes**:
- [ ] Limit how many branches and tags can be updated in a single push (optional)

---

## Code Owners (Optional)

Create `.github/CODEOWNERS` file:

```
# Global owners
* @lakshmipriyasridharan

# Core framework
/vanaras/core/ @lakshmipriyasridharan @core-team

# Templates
/vanaras/templates/ @lakshmipriyasridharan @template-team

# Documentation
/docs/ @lakshmipriyasridharan @docs-team

# CI/CD
/.github/ @lakshmipriyasridharan
```

---

## Rulesets (New GitHub Feature)

### Alternative: Use Rulesets instead of Branch Protection

**Settings → Rules → Rulesets → New ruleset**

**Advantages**:
- More flexible
- Can apply to multiple branches
- Better organization

**Example Ruleset for Main**:
```yaml
Name: Protect Main Branch
Enforcement: Active
Bypass list: None

Target branches:
  - main

Rules:
  - Require pull request
    - Required approvals: 1
    - Dismiss stale reviews: Yes
  - Require status checks
    - tests
    - lint
  - Block force pushes
  - Restrict deletions
  - Require signed commits
```

---

## Quick Setup Checklist

### Immediate (Must Do):

- [ ] Enable branch protection for `main`
- [ ] Require 1 approval for PRs
- [ ] Require tests to pass
- [ ] Disable force push and deletion
- [ ] Create PR template (`.github/pull_request_template.md`)

### Short-term (Should Do):

- [ ] Enable signed commits
- [ ] Add CODEOWNERS file
- [ ] Require conversation resolution
- [ ] Enable status checks (tests, lint)
- [ ] Protect `develop` branch (if using)

### Long-term (Nice to Have):

- [ ] Increase to 2 approvals for main
- [ ] Add security scanning
- [ ] Enable dependency alerts
- [ ] Setup automated testing
- [ ] Configure deployment protection

---

## How to Apply These Rules

### Via GitHub Web Interface:

1. Go to your repository on GitHub
2. Click **Settings** (top right)
3. Click **Branches** (left sidebar)
4. Click **Add rule** or **Add branch protection rule**
5. Enter branch name pattern (e.g., `main`)
6. Check the boxes as specified above
7. Click **Create** or **Save changes**

### Via GitHub CLI (gh):

```bash
# Install GitHub CLI
brew install gh

# Authenticate
gh auth login

# Create branch protection rule
gh api repos/Vanaras-AI/agent-framework/branches/main/protection \
  --method PUT \
  --field required_pull_request_reviews='{"required_approving_review_count":1,"dismiss_stale_reviews":true}' \
  --field required_status_checks='{"strict":true,"contexts":["tests"]}' \
  --field enforce_admins=true \
  --field restrictions=null
```

---

## Testing Branch Protection

After setting up, test by:

1. **Try to push directly to main**:
   ```bash
   git checkout main
   echo "test" >> README.md
   git commit -am "test"
   git push origin main
   ```
   **Expected**: ❌ Rejected (protected branch)

2. **Create PR without tests passing**:
   - Create feature branch
   - Push changes
   - Create PR
   **Expected**: ⚠️ Cannot merge (tests required)

3. **Create PR without approval**:
   - Create PR with passing tests
   - Try to merge
   **Expected**: ⚠️ Cannot merge (approval required)

---

## Summary

**Protection Level**: 🔒 **High Security**

- ✅ No direct pushes to main
- ✅ All changes via PR
- ✅ Requires approval
- ✅ Requires tests
- ✅ No force push
- ✅ No deletion
- ✅ Signed commits

**This protects your repository from**:
- Accidental deletions
- Unauthorized changes
- Breaking changes without review
- Force push disasters
- Malicious collaborators
