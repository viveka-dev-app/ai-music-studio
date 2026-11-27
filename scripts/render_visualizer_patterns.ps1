param(
    [string]$Features = "features.json.gz",
    [string]$Background = "D:\Viveka\ai-music-studio\albums\tholi-vaanalo\nee-navve-na-lokam\output\video_01.mp4",
    [string]$Audio = "D:\Viveka\ai-music-studio\albums\tholi-vaanalo\nee-navve-na-lokam\output\song_01.wav",
    [string]$OutputDir = "output/visualizer-patterns",
    [double]$Start = 0,
    [Nullable[double]]$Duration = $null,
    [int]$Width = 1920,
    [int]$Height = 1080,
    [int]$Fps = 30,
    [string]$Pattern = ""
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $repoRoot ".venv/Scripts/python.exe"

function Resolve-InputPath([string]$Value) {
    if ([System.IO.Path]::IsPathRooted($Value)) { return $Value }
    return Join-Path $repoRoot $Value
}

$featuresPath = Resolve-InputPath $Features
$backgroundPath = Resolve-InputPath $Background
$audioPath = Resolve-InputPath $Audio
$outputPath = Resolve-InputPath $OutputDir

foreach ($path in @($python, $featuresPath, $backgroundPath, $audioPath)) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
        throw "Required file not found: $path"
    }
}
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    throw "FFmpeg was not found on PATH. Install FFmpeg before rendering MP4 videos."
}

$available = @(& $python -m audio_visualizer --list-patterns |
    ForEach-Object { ($_ -split ":", 2)[0].Trim() })
if ($LASTEXITCODE -ne 0 -or $available.Count -eq 0) {
    throw "Could not read the visualizer pattern list."
}

if ($Pattern) {
    if ($Pattern -notin $available) { throw "Unknown pattern: $Pattern" }
    $patterns = @($Pattern)
} else {
    $patterns = $available
}

New-Item -ItemType Directory -Path $outputPath -Force | Out-Null
$index = 0
foreach ($name in $patterns) {
    $index++
    $video = Join-Path $outputPath "$name.mp4"
    Write-Host "[$index/$($patterns.Count)] Rendering $name -> $video"
    $arguments = @(
        "-m", "audio_visualizer",
        "--features", $featuresPath,
        "--pattern", $name,
        "--background", $backgroundPath,
        "--audio", $audioPath,
        "--start", "$Start",
        "--width", "$Width", "--height", "$Height", "--fps", "$Fps",
        "--output", $video
    )
    if ($null -ne $Duration) {
        $arguments += @("--duration", "$Duration")
    }
    & $python @arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Rendering failed for $name (exit code $LASTEXITCODE)."
    }
}

Write-Host "Finished $($patterns.Count) videos in $outputPath"
