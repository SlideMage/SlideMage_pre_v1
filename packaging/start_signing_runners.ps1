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
# The runners inherit this process's environment. Started from PowerShell 7, PSModulePath names PowerShell 7's
# modules, and the Windows PowerShell 5.1 that actions/setup-python unpacks with then loads PowerShell 7's
# Microsoft.PowerShell.Archive and fails ("Expand-Archive ... MethodCountCouldNotFindBest", found 2026-11-28). So the
# runners get the computer's and the user's own module path, as a fresh login has it.
$env:PSModulePath = @([Environment]::GetEnvironmentVariable('PSModulePath', 'User'),
                      [Environment]::GetEnvironmentVariable('PSModulePath', 'Machine')) -ne $null -join ';'
foreach ($folder in $folders) {
    Start-Process -FilePath (Join-Path $folder.FullName 'run.cmd') -WorkingDirectory $folder.FullName
    Write-Host "started $($folder.Name)"
}
