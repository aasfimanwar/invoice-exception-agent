# Resumes Phase 4 where it stopped. Safe to run many times: finished work is saved and skipped.
# Run from anywhere:  powershell -ExecutionPolicy Bypass -File scripts\phase4_resume.ps1
# It stops cleanly when the daily request limit is reached. Run it again after slots free up.

$model = "gemini-3.1-flash-lite"
$run = "p4-multi-dev"

Set-Location (Split-Path $PSScriptRoot -Parent)

$branch = (git branch --show-current)
if ($branch -ne "phase-4-5") {
    Write-Host "You are on '$branch'. Switch first:  git switch phase-4-5"
    exit 1
}

# Step 1: finish recording the dev cases
Write-Host "`n=== Step 1: record the dev cases ($run) ==="
uv run python scripts/run_eval.py --system multi --no-triage --no-supervisor --provider gemini --model $model --split dev --mode record --run-id $run 2>&1 | Tee-Object -Variable log
if (-not (($log | Out-String) -match "remaining 0")) {
    Write-Host "`nRecording is not finished (daily limit or an error). Send me the last lines above, then run this script again later."
    exit 0
}

# Step 2: score the dev cases outside hand, fit the weights, choose the threshold
if (-not (Test-Path "runs\$run\calibration.md")) {
    Write-Host "`n=== Step 2: score and fit (uses about 145 requests) ==="
    uv run python scripts/calibrate.py --runs $run --provider gemini --model $model --mode record
    if ($LASTEXITCODE -ne 0) {
        Write-Host "`nStopped (probably the daily limit). Finished calls are saved. Send me the last lines above, then run this script again later."
        exit 0
    }
}
else {
    Write-Host "`nStep 2 already done."
}

# Step 3: check the fitted threshold on the 60 hand cases against the hand labels
if (-not (Test-Path "runs\$run\calibration_check.md")) {
    Write-Host "`n=== Step 3: check on hand (uses about 60 requests) ==="
    uv run python scripts/calibrate.py --runs $run --provider gemini --model $model --mode record --check
    if ($LASTEXITCODE -ne 0) {
        Write-Host "`nStopped (probably the daily limit). Finished calls are saved. Send me the last lines above, then run this script again later."
        exit 0
    }
}
else {
    Write-Host "`nStep 3 already done."
}

Write-Host "`n=== Done. Send me both reports ==="
Get-Content "runs\$run\calibration.md"
Write-Host ""
Get-Content "runs\$run\calibration_check.md"
