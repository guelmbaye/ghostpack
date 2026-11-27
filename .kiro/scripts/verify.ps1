$ErrorActionPreference = "Stop"
$python = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $python)) { $python = "py"; $pyArgs = @("-3") } else { $pyArgs = @() }
& $python @pyArgs -m unittest -q test_gate0_legacy test_human_gate test_physical_gate test_optical_fix test_gate0c_compare
if ($LASTEXITCODE -ne 0) { throw "Gate regression failed with code $LASTEXITCODE" }
Write-Output "GHOSTPACK core regression: PASS"
