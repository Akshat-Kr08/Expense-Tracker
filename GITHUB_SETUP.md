# How to Push This Project to GitHub

Follow these step-by-step instructions to push your Expense Tracker project to GitHub.

## Prerequisites

- Git installed on your computer ([Download Git](https://git-scm.com/downloads))
- A GitHub account ([Sign up here](https://github.com/signup))

## Step-by-Step Instructions

### Step 1: Create a GitHub Repository

1. Go to [GitHub.com](https://github.com) and sign in
2. Click the **"+"** icon in the top right corner
3. Select **"New repository"**
4. Fill in the repository details:
   - **Repository name**: `expense-tracker` (or your preferred name)
   - **Description**: "Django-based expense tracking application"
   - **Visibility**: Choose Public or Private
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
5. Click **"Create repository"**

### Step 2: Initialize Git in Your Project (if not already done)

Open your terminal/command prompt and navigate to the project directory:

```bash
cd expense_config
```

Check if git is already initialized:

```bash
git status
```

If you see "fatal: not a git repository", initialize git:

```bash
git init
```

### Step 3: Add All Files to Git

```bash
# Add all files to staging
git add .

# Check what will be committed
git status
```

### Step 4: Make Your First Commit

```bash
git commit -m "Initial commit: Expense Tracker Django application"
```

### Step 5: Connect to GitHub Repository

Copy the repository URL from GitHub (it will look like: `https://github.com/yourusername/expense-tracker.git`)

Add the remote repository:

```bash
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
```

Replace `YOUR_USERNAME` and `YOUR_REPO_NAME` with your actual GitHub username and repository name.

Verify the remote was added:

```bash
git remote -v
```

### Step 6: Push to GitHub

```bash
# Push to GitHub (first time)
git push -u origin main
```

If your default branch is `master` instead of `main`:

```bash
git push -u origin master
```

Or rename your branch to main:

```bash
git branch -M main
git push -u origin main
```

### Step 7: Verify

Go to your GitHub repository page and refresh. You should see all your files!

## Important: Secure Your Secret Key

⚠️ **Before pushing, make sure to secure your Django SECRET_KEY!**

The current `settings.py` has a hardcoded secret key. For production, you should:

1. Create a `.env` file (already in .gitignore):
```bash
SECRET_KEY=your-secret-key-here
DEBUG=True
```

2. Update `settings.py` to read from environment:
```python
import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY', 'fallback-key-for-development')
```

3. Install python-dotenv:
```bash
pip install python-dotenv
```

4. Add to requirements.txt:
```
python-dotenv==1.0.0
```

## Future Updates

After making changes to your project:

```bash
# Check what changed
git status

# Add changed files
git add .

# Commit changes
git commit -m "Description of your changes"

# Push to GitHub
git push
```

## Common Commands

```bash
# Check status
git status

# View commit history
git log

# View remote repositories
git remote -v

# Pull latest changes (if working with others)
git pull

# Create a new branch
git checkout -b feature-name

# Switch branches
git checkout branch-name
```

## Troubleshooting

### Issue: "Permission denied (publickey)"

**Solution**: Set up SSH keys or use HTTPS with a personal access token.

### Issue: "Repository not found"

**Solution**: Check that the repository URL is correct and you have access.

### Issue: "Updates were rejected"

**Solution**: Pull the latest changes first:
```bash
git pull origin main --rebase
git push
```

---

**Happy Coding! 🚀**

