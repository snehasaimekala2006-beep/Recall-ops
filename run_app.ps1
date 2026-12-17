$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root
& "$Root\.venv\Scripts\python.exe" "$Root\run_app.py"
