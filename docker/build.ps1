$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

if ([string]::IsNullOrWhiteSpace($env:DOCKERHUB_USER)) {
    throw 'Set the DOCKERHUB_USER environment variable before running this script.'
}

$tag = if ($env:TAG) { $env:TAG } else { 'v0.1' }
$repo = if ($env:ACE_REPO) { $env:ACE_REPO } else { 'https://github.com/ace-step/ACE-Step-1.5.git' }
$revision = if ($env:ACE_REV) { $env:ACE_REV } else { 'main' }
$scriptRoot = $PSScriptRoot
$tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("ai-music-studio-{0}" -f [guid]::NewGuid())
$sourceRoot = Join-Path $tempRoot 'ACE-Step-1.5'
$image = "{0}/ai-music-studio-acestep:{1}" -f $env:DOCKERHUB_USER, $tag

New-Item -ItemType Directory -Path $tempRoot | Out-Null

try {
    git clone $repo $sourceRoot
    if ($LASTEXITCODE -ne 0) { throw "git clone failed with exit code $LASTEXITCODE." }

    Push-Location $sourceRoot
    try {
        git checkout $revision
        if ($LASTEXITCODE -ne 0) { throw "git checkout failed with exit code $LASTEXITCODE." }

        $commit = git rev-parse HEAD
        if ($LASTEXITCODE -ne 0) { throw "git rev-parse failed with exit code $LASTEXITCODE." }
        Write-Host "ACE-Step revision: $commit"

        Copy-Item (Join-Path $scriptRoot 'Dockerfile') '.\Dockerfile.music-studio'
        docker buildx build --platform linux/amd64 -f Dockerfile.music-studio -t $image --load .
        if ($LASTEXITCODE -ne 0) { throw "docker buildx failed with exit code $LASTEXITCODE." }

        Write-Host "Built $image"
    }
    finally {
        Pop-Location
    }
}
finally {
    if (Test-Path -LiteralPath $tempRoot) {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force
    }
}
