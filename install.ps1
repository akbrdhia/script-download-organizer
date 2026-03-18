# Downloads Organizer Pro - PowerShell Installer
# GitHub: akbrdhia/script-download-organizer

$repoUrl = "https://github.com/akbrdhia/script-download-organizer/archive/refs/heads/main.zip"
$installDir = "$HOME\.downloads-organizer"
$binDir = "$env:LOCALAPPDATA\bin"
$tempZip = "$env:TEMP\organizer.zip"
$tempDir = "$env:TEMP\organizer-master"

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "      SCRIPT DOWNLOAD ORGANIZER INSTALLER       " -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan

# 1. Check Python
Write-Host "  > Checking Python..." -NoNewline
$pythonCmd = "python"
$pythonVersion = ""
$pythonFound = $false
try {
    $pythonVersion = & $pythonCmd --version 2>&1
    if ($LASTEXITCODE -eq 0 -and "$pythonVersion" -notmatch "was not found") {
        $pythonFound = $true
    }
} catch {}

if (-not $pythonFound) {
    $pythonCmd = "py"
    $pythonVersion = ""
    try {
        $pythonVersion = & $pythonCmd --version 2>&1
        if ($LASTEXITCODE -eq 0 -and "$pythonVersion" -notmatch "was not found") {
            $pythonFound = $true
        }
    } catch {}
}

if (-not $pythonFound) {
    Write-Host " FAILED" -ForegroundColor Red
    Write-Host "    Error: Python is not installed or not in PATH."
    exit
}
Write-Host " OK ($pythonVersion)" -ForegroundColor Green

# 2. Setup Directories
if (!(Test-Path $installDir)) { New-Item -ItemType Directory -Path $installDir | Out-Null }
if (!(Test-Path $binDir)) { New-Item -ItemType Directory -Path $binDir | Out-Null }

# 3. Download and Extract
Write-Host "  > Downloading source files..." -NoNewline
Invoke-WebRequest -Uri $repoUrl -OutFile $tempZip
Expand-Archive -Path $tempZip -DestinationPath $tempDir -Force
$extractedFolder = Get-ChildItem -Path $tempDir | Select-Object -First 1
Copy-Item -Path "$($extractedFolder.FullName)\*" -Destination $installDir -Recurse -Force
Write-Host " DONE" -ForegroundColor Green

# 4. Setup Virtual Environment
Write-Host "  > Setting up environment (this may take a minute)..." -NoNewline
Set-Location $installDir
& $pythonCmd -m venv venv
if (!(Test-Path "$installDir\venv\Scripts\python.exe")) {
    Write-Host " FAILED" -ForegroundColor Red
    Write-Host "    Error: Failed to create virtual environment."
    exit
}
& "$installDir\venv\Scripts\python.exe" -m pip install --upgrade pip | Out-Null
& "$installDir\venv\Scripts\python.exe" -m pip install -e . | Out-Null
Write-Host " DONE" -ForegroundColor Green

# 5. Create Executable Wrapper
Write-Host "  > Finalizing binary..." -NoNewline
$batchContent = @"
@echo off
"$installDir\venv\Scripts\organize.exe" %*
"@
$batchContent | Out-File -FilePath "$binDir\organize.bat" -Encoding ascii
Write-Host " DONE" -ForegroundColor Green

# 6. Update PATH
Write-Host "  > Checking PATH configuration..." -NoNewline
$path = [Environment]::GetEnvironmentVariable("Path", "User")
if ($path -notlike "*$binDir*") {
    [Environment]::SetEnvironmentVariable("Path", "$path;$binDir", "User")
    Write-Host " REPAIRED" -ForegroundColor Yellow
    Write-Host "    Added $binDir to User PATH"
} else {
    Write-Host " OK" -ForegroundColor Green
}

Write-Host "`n------------------------------------------------" -ForegroundColor Green
Write-Host "       INSTALLATION COMPLETED SUCCESSFULLY!     " -ForegroundColor Green
Write-Host "------------------------------------------------" -ForegroundColor Green
Write-Host "  Type 'organize' to start."
Write-Host "  Note: You MUST restart your terminal to apply changes."
Write-Host "  Thanks for using Downloads Organizer Pro."
