# Register the local marketplace and install Agent Bridge for the current user.
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$homePath = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$config = Join-Path $homePath 'config.toml'
if (-not (Test-Path -LiteralPath '.venv\Scripts\python.exe')) {
    throw 'Prepare the project .venv first. See README.md.'
}
python build_plugin.py
if ($LASTEXITCODE -ne 0) { throw 'Plugin packaging failed.' }
if (Test-Path -LiteralPath $config) {
    $backup = "$config.agent-bridge-$(Get-Date -Format yyyyMMdd-HHmmss-fff).bak"
    Copy-Item -LiteralPath $config -Destination $backup
    Write-Output "Config backup: $backup"
}
codex plugin marketplace add (Join-Path $PSScriptRoot 'dist') --json
if ($LASTEXITCODE -ne 0) { throw 'Marketplace registration failed.' }
codex plugin add agent-bridge@agent-bridge-local --json
if ($LASTEXITCODE -ne 0) { throw 'Plugin installation failed.' }
codex plugin list --marketplace agent-bridge-local --json
