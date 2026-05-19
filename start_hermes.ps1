param(
    [switch]$RefreshContinuity,
    [switch]$NotifyTelegram,
    [switch]$SkipModelProbe
)

$ErrorActionPreference = "Stop"
$HermesDir = Join-Path $PSScriptRoot "hermes_research_worker"
Set-Location $HermesDir

$ArgsList = @("--governed-startup")
if (-not $SkipModelProbe) {
    $ArgsList += "--model-probe"
}
if ($RefreshContinuity) {
    $ArgsList += "--refresh-continuity"
}
if ($NotifyTelegram) {
    $ArgsList += "--notify-telegram"
}

python hermes_worker.py @ArgsList
