# make-face.ps1 - add a facial expression to the shell by swapping only the face of surface0
#
# Steps (see devtools/README.md):
#   1. prepare : cut the head out of surface0 and enlarge it to 1024x1024 on white
#                (the input image for an image generation AI such as gpt-image)
#   2. (outside this script) let the AI redraw only the facial expression of that image
#   3. compose : register the generated image to surface0, mask where the face changed,
#                and write that face as a part -> shell/master/face<N>.png
#                (done by devtools/face/compose-face.py; Python 3 with numpy, opencv-python, Pillow)
#   4. (by hand) add surface.append<N> to surfaces.txt: element0 surface0.png, element1 face<N>.png
#
# Usage (from anywhere; paths are relative to the ghost root):
#   powershell -NoProfile -ExecutionPolicy Bypass -File devtools/make-face.ps1 prepare
#   powershell -NoProfile -ExecutionPolicy Bypass -File devtools/make-face.ps1 compose -Generated <png> -Surface 10
#   ... compose -Generated <png> -Surface 7 -ExtraMask '138,56,26,28'   (also keep an anger mark / sweat drop)
#   ... compose -Generated <png> -Surface 5 -Out <png>                  (the composed surface, to try it)
#
# prepare needs scripts/image.ps1 of the ukagaka-developer skill. It is found in the Claude Code plugin
# cache, or give it with -ImageTool <path> or the environment variable UKAGAKA_IMAGE_PS1.
#
# Written in ASCII only so that Windows PowerShell 5.1 reads it correctly.

param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateSet('prepare', 'compose')]
    [string]$Mode,
    [string]$Generated,
    [int]$Surface = -1,
    [string[]]$ExtraMask = @(),
    [string]$Base = 'shell/master/surface0.png',
    [string]$Out,
    [string]$WorkDir = (Join-Path $env:TEMP 'ato5fun-face'),
    [string]$ImageTool,
    [switch]$Force
)

$ErrorActionPreference = 'Stop'

# Geometry of this shell (231x460). The head is cut at (HEAD_X, HEAD_Y) HEAD_SIZE square and scaled
# to 1024x1024. compose-face.py has the same numbers; change both together.
$HEAD_X = 40
$HEAD_Y = 20
$HEAD_SIZE = 176

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

function Find-ImageTool {
    if ($ImageTool) { return (Resolve-Path $ImageTool).Path }
    if ($env:UKAGAKA_IMAGE_PS1) { return (Resolve-Path $env:UKAGAKA_IMAGE_PS1).Path }
    $cache = Join-Path $env:USERPROFILE '.claude\plugins\cache\ukagaka-developer'
    if (Test-Path $cache) {
        $found = Get-ChildItem -Path $cache -Recurse -Filter 'image.ps1' -ErrorAction SilentlyContinue |
            Where-Object { $_.FullName -match '\\skills\\ukagaka-developer\\scripts\\image\.ps1$' } |
            Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if ($found) { return $found.FullName }
    }
    throw 'image.ps1 of the ukagaka-developer skill was not found. Give it with -ImageTool <path>.'
}

function Invoke-Image {
    & powershell -NoProfile -ExecutionPolicy Bypass -File $tool @args
    if ($LASTEXITCODE -ne 0) { throw "image.ps1 failed (exit $LASTEXITCODE): $($args -join ' ')" }
}

if (-not (Test-Path $WorkDir)) { New-Item -ItemType Directory -Path $WorkDir | Out-Null }

if ($Mode -eq 'prepare') {
    $tool = Find-ImageTool
    $head = Join-Path $WorkDir 'head.png'
    Invoke-Image edit $Base -Out $head "crop $HEAD_X,$HEAD_Y,$HEAD_SIZE,$HEAD_SIZE" 'flatten white' 'resize 1024x1024 filter=lanczos'
    Write-Output ''
    Write-Output "prepared: $head"
    Write-Output 'Next: let the image AI redraw only the facial expression of this image (1024x1024),'
    Write-Output '      then run: make-face.ps1 compose -Generated <the result> -Surface <number>'
    exit 0
}

# compose: devtools/face/compose-face.py does the work
if (-not $Generated) { throw 'compose needs -Generated <png>.' }
if (-not (Test-Path $Generated)) { throw "not found: $Generated" }
$py = @((Join-Path $root 'devtools/face/compose-face.py'), (Resolve-Path $Generated).Path)
if ($Out) { $py += @('--out', $Out) }
elseif ($Surface -ge 0) { $py += @('--surface', "$Surface") }
else { throw 'compose needs -Surface <number> (or -Out <png>).' }
foreach ($e in $ExtraMask) { $py += @('--extra', $e) }
if ($Force) { $py += '--force' }
& python @py
if ($LASTEXITCODE -ne 0) { throw "compose-face.py failed (exit $LASTEXITCODE)" }
Write-Output ''
Write-Output 'Look at the result enlarged, e.g.: <scripts>/dump-surface.ps1 -Surface <number> -Compare HEAD'
