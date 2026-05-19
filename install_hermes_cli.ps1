$ErrorActionPreference = "Stop"

$LauncherDir = "C:\quant\bin"
$UserPath = [Environment]::GetEnvironmentVariable("Path", "User")
$PathParts = @()
if ($UserPath) {
    $PathParts = $UserPath.Split(";") | Where-Object { $_ -ne "" }
}

$AlreadyPresent = $false
foreach ($Part in $PathParts) {
    if ($Part.TrimEnd("\") -ieq $LauncherDir.TrimEnd("\")) {
        $AlreadyPresent = $true
        break
    }
}

if (-not $AlreadyPresent) {
    $NewPath = if ($UserPath) { "$UserPath;$LauncherDir" } else { $LauncherDir }
    [Environment]::SetEnvironmentVariable("Path", $NewPath, "User")
    $env:Path = "$env:Path;$LauncherDir"
    Write-Host "Added $LauncherDir to the user PATH."
} else {
    if (($env:Path -split ";") -notcontains $LauncherDir) {
        $env:Path = "$env:Path;$LauncherDir"
    }
    Write-Host "$LauncherDir is already present in the user PATH."
}

Write-Host "Hermes launcher installed: $LauncherDir\hermes.bat"
Write-Host "Open a new terminal, or use the current process PATH refresh, then run: hermes --check-paths"
