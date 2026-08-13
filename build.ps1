<#
  build.ps1 - thin wrapper around the arduino-cli that ships inside Arduino IDE 2.

  The CLI is bundled with the IDE and is not on PATH, so every command would
  otherwise start with a 90-character quoted path. It shares the IDE's data
  directory and sketchbook, so anything it does is visible in the IDE too.

  Examples:
    .\build.ps1 -Ports                      list attached boards and COM ports
    .\build.ps1 -All                        compile every sketch
    .\build.ps1 -Sketch 01                  compile just sketch 01
    .\build.ps1 -Sketch 01 -Upload -Port COM3
    .\build.ps1 -Monitor -Port COM3 -Seconds 20
    .\build.ps1 -Sketch 01 -Upload -Monitor -Port COM3

  Only ever connect ONE board while uploading. With two attached it is very easy
  to flash the gateway code onto the sensor node.
#>

[CmdletBinding()]
param(
  [string]$Sketch,
  [string]$Port,
  [switch]$All,
  [switch]$Upload,
  [switch]$Monitor,
  [switch]$Ports,
  [switch]$NoReset,
  [int]$Seconds = 20,
  [int]$Baud = 115200,
  [int]$UploadSpeed = 0
)

$Cli  = "C:\Program Files\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe"
$Fqbn = "esp32:esp32:esp32"
$Root = $PSScriptRoot

if (-not (Test-Path $Cli)) {
  Write-Host "arduino-cli not found at:" -ForegroundColor Red
  Write-Host "  $Cli"
  Write-Host "Install Arduino IDE 2, or edit `$Cli at the top of this script."
  exit 1
}

$script:failures = 0

function Get-AllSketchDirs {
  Get-ChildItem -Directory $Root | Where-Object { $_.Name -match '^\d\d_' } | Sort-Object Name
}

function Resolve-SketchDir {
  param([string]$Name)
  $all = Get-AllSketchDirs
  $hit = $all | Where-Object { $_.Name -eq $Name }
  if (-not $hit) { $hit = $all | Where-Object { $_.Name -like "$Name*" } }
  if (-not $hit) {
    Write-Host "No sketch matches '$Name'. Available:" -ForegroundColor Red
    $all | ForEach-Object { Write-Host "  $($_.Name)" }
    exit 1
  }
  if (@($hit).Count -gt 1) {
    Write-Host "'$Name' is ambiguous:" -ForegroundColor Red
    $hit | ForEach-Object { Write-Host "  $($_.Name)" }
    exit 1
  }
  return @($hit)[0].FullName
}

function Invoke-CompileDir {
  param([string]$Dir)
  Write-Host ""
