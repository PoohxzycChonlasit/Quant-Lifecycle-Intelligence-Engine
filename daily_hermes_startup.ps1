param(
    [switch]$RefreshContinuity,
    [switch]$NotifyTelegram,
    [switch]$WriteStartupReport
)

$ErrorActionPreference = "Stop"

$ArgsList = @("--daily-startup")
if ($RefreshContinuity) {
    $ArgsList += "--refresh-continuity"
}
if ($NotifyTelegram) {
    $ArgsList += "--notify-telegram"
}
if ($WriteStartupReport) {
    $ArgsList += "--write-startup-report"
}

hermes @ArgsList
