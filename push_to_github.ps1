# PigFarm v2 - Push to GitHub Script
# This script initializes git and pushes your project to GitHub

param(
    [string]$GitHubRepo = "https://github.com/ravendsn/pigfarm_v2.git"
)

Write-Host "🐷 PigFarm v2 - GitHub Push Script" -ForegroundColor Cyan
Write-Host "===================================" -ForegroundColor Cyan
Write-Host ""

# Check if git is installed
$gitPath = & where.exe git 2>$null
if (-not $gitPath) {
    Write-Host "❌ Git is not installed or not in PATH" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please install Git from: https://git-scm.com/download/win" -ForegroundColor Yellow
    Write-Host "After installation, restart PowerShell and run this script again." -ForegroundColor Yellow
    exit 1
}

Write-Host "✓ Git found at: $gitPath" -ForegroundColor Green
Write-Host ""

# Get current directory
$projectDir = Get-Location
Write-Host "📁 Project directory: $projectDir" -ForegroundColor Cyan
Write-Host ""

# Initialize git if not already done
if (-not (Test-Path ".git")) {
    Write-Host "Initializing git repository..." -ForegroundColor Yellow
    & git init
    Write-Host "✓ Repository initialized" -ForegroundColor Green
    Write-Host ""
}

# Configure git user (optional, will prompt if needed)
$gitUser = & git config --global user.name 2>$null
$gitEmail = & git config --global user.email 2>$null

if (-not $gitUser) {
    Write-Host "Git user not configured. Enter your details:" -ForegroundColor Yellow
    $name = Read-Host "  Your Name"
    & git config --global user.name "$name"
}

if (-not $gitEmail) {
    $email = Read-Host "  Your Email"
    & git config --global user.email "$email"
}

Write-Host ""
Write-Host "Adding files..." -ForegroundColor Yellow
& git add .

Write-Host ""
Write-Host "Current status:" -ForegroundColor Cyan
& git status

Write-Host ""
$message = Read-Host "Enter commit message (default: 'Initial commit')"
if ([string]::IsNullOrWhitespace($message)) {
    $message = "Initial commit"
}

Write-Host ""
Write-Host "Creating commit: '$message'" -ForegroundColor Yellow
& git commit -m "$message"

Write-Host ""
Write-Host "Setting remote origin to: $GitHubRepo" -ForegroundColor Yellow
$remoteExists = & git remote 2>$null | Select-String -Pattern "origin"

if ($remoteExists) {
    Write-Host "Updating existing remote..." -ForegroundColor Cyan
    & git remote remove origin
}

& git remote add origin "$GitHubRepo"

Write-Host ""
Write-Host "Pushing to GitHub..." -ForegroundColor Yellow
Write-Host "(You may be prompted to authenticate with GitHub)" -ForegroundColor Cyan
Write-Host ""

# Try to push (this may prompt for authentication)
& git push -u origin master

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✓ Successfully pushed to GitHub!" -ForegroundColor Green
    Write-Host "Repository: $GitHubRepo" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "⚠️  Push may have failed or requires authentication" -ForegroundColor Yellow
    Write-Host "You can manually push using: git push -u origin master" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "Done!" -ForegroundColor Green
