# Asks for your OpenAI key (typing is hidden), uses it only for this run, then runs the live smoke test.
$secure = Read-Host "Paste your OpenAI API key and press Enter (it will not show)" -AsSecureString
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
$env:OPENAI_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)
& "$PSScriptRoot\..\.venv\Scripts\python.exe" "$PSScriptRoot\smoke_live_openai.py"
Remove-Item Env:OPENAI_API_KEY
