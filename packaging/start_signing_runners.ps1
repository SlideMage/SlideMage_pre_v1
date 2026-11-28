# SPDX-FileCopyrightText: 2026 Stefan Palan, Jürgen Fleiß
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Starts every GitHub Actions runner of this computer for a signed release (docs/CODE_SIGNING.md): each folder
# C:\actions-runner, C:\actions-runner-2, ... that holds a configured runner gets its run.cmd started in a window of
# its own. Two runners let the Windows build and the Windows Presenter jobs run at the same time. Close a window (or
# Ctrl+C in it) to stop that runner.
#
#   pwsh packaging/start_signing_runners.ps1
$ErrorActionPreference = 'Stop'

$folders = Get-ChildItem C:\ -Directory -Filter 'actions-runner*' |
    Where-Object { Test-Path (Join-Path $_.FullName '.runner') } | Sort-Object Name
if (-not $folders) { throw 'No configured runner in C:\actions-runner* (docs/CODE_SIGNING.md, "Runner").' }

$certificate = Get-ChildItem Cert:\CurrentUser\My | Where-Object { $_.Subject -like '*Open Source Developer*' }
if (-not $certificate) {
    Write-Warning 'The signing certificate is not visible: log in to SimplySign Desktop first, or the signing steps fail.'
}
foreach ($folder in $folders) {
    Start-Process -FilePath (Join-Path $folder.FullName 'run.cmd') -WorkingDirectory $folder.FullName
    Write-Host "started $($folder.Name)"
}
