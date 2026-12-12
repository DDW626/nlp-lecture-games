# Push this folder to GitHub.
#
#   1. create an EMPTY repo at https://github.com/new
#      name: nlp-lecture-games   visibility: public (or private)
#      do NOT tick "Add a README", "Add .gitignore" or "Choose a license"
#   2. from this folder:  .\push.ps1
#      (or: .\push.ps1 -Remote https://github.com/<you>/<repo>.git)
#
# The first commit already exists (branch main). This script only adds the remote and pushes.
# It uses your own git identity and your own credentials; nothing is stored here.

param(
    [string]$Remote = "https://github.com/DDW626/nlp-lecture-games.git",
    [string]$Branch = "main"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".git")) {
    Write-Host "no .git here - run this from the repository folder" -ForegroundColor Red
    exit 1
}

# probe the remote first, without letting git open a credential prompt
$env:GIT_TERMINAL_PROMPT = "0"
$probe = git ls-remote $Remote 2>&1 | Out-String
$env:GIT_TERMINAL_PROMPT = "1"
if ($probe -match "not found") {
    Write-Host "the remote does not exist yet: $Remote" -ForegroundColor Yellow
    Write-Host "create it first at https://github.com/new - empty, no README, no .gitignore, no license" -ForegroundColor Yellow
    exit 1
}

Write-Host "remote: $Remote" -ForegroundColor Cyan
git remote remove origin 2>$null | Out-Null
git remote add origin $Remote

Write-Host "pushing $Branch ..." -ForegroundColor Cyan
git push -u origin $Branch
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host ""
Write-Host "done -> $Remote" -ForegroundColor Green
Write-Host "paste the URL into the report's reproducibility section." -ForegroundColor DarkGray
