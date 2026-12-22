<#
.SYNOPSIS
    Draws the two dark layers of the shell: shell/master/surface900.png (\0, 231x460) and surface901.png (\1, 117x224).
.DESCRIPTION
    Each file is one flat color with one alpha, as big as the surfaces it goes over. surfaces.txt lays it on every
    surface with the dressing-up part "dark" (animation 999, method blend-multiply-fast), so the whole standing
    picture looks darker while SSP is in dark mode (or the user chose dark). blend-multiply-fast keeps the outline
    of the base layer, so the transparent area stays transparent.

    Multiply with black at alpha A darkens the picture by A/255 (alpha 80 = 31 % darker).
    A color other than black tints it (for example 70,70,130 at alpha 255 multiplies by 0.27,0.27,0.51).

    If the size of a surface changes, change $Sizes below as well.
    This script is ASCII only (Windows PowerShell 5.1).
.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File devtools/dark/make-dark-layer.ps1
.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File devtools/dark/make-dark-layer.ps1 -Alpha 60
#>
param(
    [int]$Alpha = 80,
    [int]$Red = 0,
    [int]$Green = 0,
    [int]$Blue = 0,
    [string]$OutDir = ''
)

Add-Type -AssemblyName System.Drawing
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Definition
$root = (Resolve-Path (Join-Path $here '..\..')).Path
if (-not $OutDir) { $OutDir = Join-Path $root 'shell\master' }
$OutDir = (Resolve-Path $OutDir).Path

# surface number -> size (the surfaces of \0 are 231x460, those of \1 are 117x224)
$Sizes = @(
    @{ Id = 900; W = 231; H = 460 },
    @{ Id = 901; W = 117; H = 224 }
)

foreach ($s in $Sizes) {
    $bmp = New-Object System.Drawing.Bitmap $s.W, $s.H, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.Clear([System.Drawing.Color]::FromArgb($Alpha, $Red, $Green, $Blue))
    $g.Dispose()
    $path = Join-Path $OutDir ("surface{0}.png" -f $s.Id)
    $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    "{0}  {1}x{2}  rgba({3},{4},{5},{6})" -f $path, $s.W, $s.H, $Red, $Green, $Blue, $Alpha
}
