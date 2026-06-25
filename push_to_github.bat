@echo off
echo ===================================================
echo 🚀 Data Cleaning & Visualization Project GitHub Push
echo ===================================================
echo.

:: Initialize Git if not already done
if not exist .git (
    echo [1/5] Initializing Git repository...
    git init
) else (
    echo [1/5] Git repository already initialized.
)

:: Add all project files
echo [2/5] Staging files...
git add .

:: Commit files
echo [3/5] Committing changes...
git commit -m "Initial commit: Data Cleaning & Visualization pipeline and visualizations"

:: Set branch name
git branch -M main

:: Configure remote origin (remove if already exists to avoid conflict)
echo [4/5] Setting up remote repository...
git remote remove origin 2>nul
git remote add origin https://github.com/tanishkakes02-cpu/Data-Cleaning-Visualization-Project.git

:: Push to GitHub
echo [5/5] Pushing to GitHub (main branch)...
echo Note: If prompted, please log in to GitHub in the browser window or enter your credentials.
git push -u origin main

echo.
echo ===================================================
echo ✅ Operation completed!
echo ===================================================
pause
