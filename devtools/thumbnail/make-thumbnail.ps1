<#
.SYNOPSIS
    Draws the ghost thumbnail (<ghost root>/thumbnail.png, 560 x 315 by default).
.DESCRIPTION
    A bedtime sky: night-violet ground with a crescent moon and stars, a dashed pink seam
    around the edge (the same stitch as the balloon), Ato5fun-chan yawning (surface20) with
    Okidokei-yu (surface10) at her feet, a faint "zzZ" over her head, and the title column
    on the right with a small "five minutes left" plate.
    The characters come from shell/master/ and keep the height ratio of the shell.
    The Japanese text is kept in text.txt (UTF-8) so that this script stays ASCII.
    The layout is written in a 720 x 405 design space, drawn at twice the output size and
    scaled down; the output is an opaque 24bit PNG.
.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File devtools/thumbnail/make-thumbnail.ps1
#>
[CmdletBinding()]
param(
    [string]$Out = '',
    [int]$Width = 560,
    [int]$Sakura = 20,
    [int]$Kero = 10
)

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Definition
$root = (Resolve-Path (Join-Path $here '..\..')).Path
if (-not $Out) { $Out = Join-Path $root 'thumbnail.png' }
Add-Type -AssemblyName System.Drawing

function C($r, $g, $b, $a = 255) { [System.Drawing.Color]::FromArgb($a, $r, $g, $b) }
$SkyTop    = C 30 24 58
$SkyBottom = C 66 52 112
$Ink       = C 246 242 255
$InkSoft   = C 196 186 228
$Moon      = C 244 206 120
$Pink      = C 236 145 186
$Lavender  = C 160 128 210
$Cream     = C 254 248 238
$Walnut    = C 92 56 38

$text = @{}
foreach ($line in [System.IO.File]::ReadAllLines((Join-Path $here 'text.txt'), [System.Text.Encoding]::UTF8)) {
    $i = $line.IndexOf('=')
    if ($i -gt 0) { $text[$line.Substring(0, $i)] = $line.Substring($i + 1) }
}

$W = 720; $H = 405
$OW = $Width; $OH = [int][Math]::Round($Width * $H / $W)
$S = 2.0 * $OW / $W
$bmp = New-Object System.Drawing.Bitmap ($OW * 2), ($OH * 2), ([System.Drawing.Imaging.PixelFormat]::Format32bppPArgb)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = 'AntiAlias'
$g.InterpolationMode = 'HighQualityBicubic'
$g.PixelOffsetMode = 'HighQuality'
$g.CompositingQuality = 'HighQuality'
$g.TextRenderingHint = 'AntiAlias'
$g.ScaleTransform($S, $S)

# --- sky ------------------------------------------------------------------
$sky = New-Object System.Drawing.Drawing2D.LinearGradientBrush (
    (New-Object System.Drawing.PointF 0, 0), (New-Object System.Drawing.PointF 0, $H), $SkyTop, $SkyBottom)
$g.FillRectangle($sky, 0, 0, $W, $H)
$sky.Dispose()

# a soft glow behind the characters, like a night light
$glow = New-Object System.Drawing.Drawing2D.GraphicsPath
$glow.AddEllipse(-30, 60, 440, 400)
$pgb = New-Object System.Drawing.Drawing2D.PathGradientBrush $glow
$pgb.CenterPoint = New-Object System.Drawing.PointF 190, 270
$pgb.CenterColor = [System.Drawing.Color]::FromArgb(70, 200, 180, 255)
$pgb.SurroundColors = [System.Drawing.Color[]]@([System.Drawing.Color]::FromArgb(0, 200, 180, 255))
$g.FillPath($pgb, $glow)
$pgb.Dispose(); $glow.Dispose()

function Fill-Star([float]$cx, [float]$cy, [float]$r, $color) {
    $k = $r * 0.32
    $pts = [System.Drawing.PointF[]]@(
        (New-Object System.Drawing.PointF $cx, ($cy - $r)), (New-Object System.Drawing.PointF ($cx + $k), ($cy - $k)),
        (New-Object System.Drawing.PointF ($cx + $r), $cy), (New-Object System.Drawing.PointF ($cx + $k), ($cy + $k)),
        (New-Object System.Drawing.PointF $cx, ($cy + $r)), (New-Object System.Drawing.PointF ($cx - $k), ($cy + $k)),
        (New-Object System.Drawing.PointF ($cx - $r), $cy), (New-Object System.Drawing.PointF ($cx - $k), ($cy - $k)))
    $b = New-Object System.Drawing.SolidBrush $color
    $g.FillPolygon($b, $pts)
    $b.Dispose()
}

# stars: a fixed seed, kept off the title column
$rnd = New-Object System.Random 505
for ($i = 0; $i -lt 46; $i++) {
    $x = 20 + $rnd.NextDouble() * 680
    $y = 18 + $rnd.NextDouble() * 360
    if ($x -gt 420 -and $x -lt 700 -and $y -gt 70 -and $y -lt 340) { continue }
    $r = 0.8 + $rnd.NextDouble() * 1.4
    $a = 90 + $rnd.Next(0, 140)
    if ($rnd.Next(5) -eq 0) { Fill-Star $x $y ($r * 2.4) ([System.Drawing.Color]::FromArgb($a, $Ink)) }
    else {
        $b = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb($a, $Ink))
        $g.FillEllipse($b, [float]($x - $r / 2), [float]($y - $r / 2), [float]$r, [float]$r)
        $b.Dispose()
    }
}

# crescent moon, top left
$mx = 74; $my = 66; $mr = 26
$outer = New-Object System.Drawing.Drawing2D.GraphicsPath
$outer.AddEllipse($mx - $mr, $my - $mr, 2 * $mr, 2 * $mr)
$inner = New-Object System.Drawing.Drawing2D.GraphicsPath
$inner.AddEllipse($mx - $mr * 0.55, $my - $mr * 1.3, 2 * $mr, 2 * $mr)
$reg = New-Object System.Drawing.Region $outer
$reg.Exclude($inner)
$halo = New-Object System.Drawing.Drawing2D.GraphicsPath
$halo.AddEllipse($mx - $mr * 2.2, $my - $mr * 2.2, 4.4 * $mr, 4.4 * $mr)
$hb = New-Object System.Drawing.Drawing2D.PathGradientBrush $halo
$hb.CenterColor = [System.Drawing.Color]::FromArgb(60, $Moon)
$hb.SurroundColors = [System.Drawing.Color[]]@([System.Drawing.Color]::FromArgb(0, $Moon))
$g.FillPath($hb, $halo)
$hb.Dispose(); $halo.Dispose()
$b = New-Object System.Drawing.SolidBrush $Moon
$g.FillRegion($b, $reg)
$b.Dispose(); $reg.Dispose(); $outer.Dispose(); $inner.Dispose()

# --- seam: a dashed pink stitch inside the edge ---------------------------
$seam = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(210, $Pink)), 1.6
$seam.DashPattern = [single[]]@(3.2, 2.4)
$seam.DashCap = 'Round'
$sp = New-Object System.Drawing.Drawing2D.GraphicsPath
$d = 28; $l = 10; $t = 10; $r = $W - 10; $bt = $H - 10
$sp.AddArc($l, $t, $d, $d, 180, 90); $sp.AddArc($r - $d, $t, $d, $d, 270, 90)
$sp.AddArc($r - $d, $bt - $d, $d, $d, 0, 90); $sp.AddArc($l, $bt - $d, $d, $d, 90, 90)
$sp.CloseFigure()
$g.DrawPath($seam, $sp)
$seam.Dispose(); $sp.Dispose()

# --- characters -----------------------------------------------------------
function Open-Image($path) {
    $src = [System.Drawing.Bitmap]::FromFile((Resolve-Path $path))
    $pm = New-Object System.Drawing.Bitmap $src.Width, $src.Height, ([System.Drawing.Imaging.PixelFormat]::Format32bppPArgb)
    $pg = [System.Drawing.Graphics]::FromImage($pm)
    $pg.DrawImage($src, 0, 0, $src.Width, $src.Height)
    $pg.Dispose(); $src.Dispose()
    return $pm
}
# A surface as SSP composes it (the faces are surface0 with a face part; see devtools/flatten-surface.py)
function Get-Surface([int]$n) {
    $tmp = Join-Path $env:TEMP "ato5fun-thumbnail-surface$n.png"
    & python (Join-Path $root 'devtools\flatten-surface.py') $n $tmp
    if ($LASTEXITCODE -ne 0) { throw 'flatten-surface.py failed (it needs Python 3 with Pillow)' }
    return $tmp
}
function Draw-Figure($img, [float]$cx, [float]$bottom, [float]$height) {
    $w = [float]($img.Width * $height / $img.Height)
    $attr = New-Object System.Drawing.Imaging.ImageAttributes
    $attr.SetWrapMode([System.Drawing.Drawing2D.WrapMode]::TileFlipXY)
    $dst = New-Object System.Drawing.Rectangle ([int]($cx - $w / 2)), ([int]($bottom - $height)), ([int]$w), ([int]$height)
    $g.DrawImage($img, $dst, 0, 0, $img.Width, $img.Height, 'Pixel', $attr)
    $attr.Dispose()
}
$sak = Open-Image (Get-Surface $Sakura)
$ker = Open-Image (Get-Surface $Kero)
$ground = 392
$sh = 350
Draw-Figure $sak 190 $ground $sh
# the clock keeps its size relative to her (the shell images are drawn at the same scale)
Draw-Figure $ker 330 ($ground - 4) ($sh * $ker.Height / $sak.Height * 1.15)
$sak.Dispose(); $ker.Dispose()

# zzZ over her head
$fz = 'Georgia'
$zs = @(@('z', 15, 262, 74), @('z', 20, 276, 56), @('Z', 27, 294, 32))
foreach ($z in $zs) {
    $f = New-Object System.Drawing.Font $fz, ([float]$z[1]), ([System.Drawing.FontStyle]::Italic), ([System.Drawing.GraphicsUnit]::Pixel)
    $b = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(200, $InkSoft))
    $g.DrawString($z[0], $f, $b, [float]$z[2], [float]$z[3])
    $b.Dispose(); $f.Dispose()
}

# --- title column ---------------------------------------------------------
function Draw-Centered([string]$s, $font, $color, [float]$cx, [float]$y, [float]$track) {
    $fmt = [System.Drawing.StringFormat]::GenericTypographic
    $fmt.FormatFlags = $fmt.FormatFlags -bor [System.Drawing.StringFormatFlags]::MeasureTrailingSpaces
    $widths = @()
    foreach ($ch in $s.ToCharArray()) { $widths += $g.MeasureString([string]$ch, $font, 1000, $fmt).Width }
    $total = ($widths | Measure-Object -Sum).Sum + $track * ($s.Length - 1)
    $x = $cx - $total / 2
    $brush = New-Object System.Drawing.SolidBrush $color
    for ($i = 0; $i -lt $s.Length; $i++) {
        $g.DrawString([string]$s[$i], $font, $brush, [float]$x, $y, $fmt)
        $x += $widths[$i] + $track
    }
    $brush.Dispose()
    return $total
}

$tx = 548
$fKicker = New-Object System.Drawing.Font 'UD Digi Kyokasho N', 14, ([System.Drawing.GraphicsUnit]::Pixel)
$fTitle  = New-Object System.Drawing.Font 'UD Digi Kyokasho N', 46, ([System.Drawing.FontStyle]::Bold), ([System.Drawing.GraphicsUnit]::Pixel)
$fLatin  = New-Object System.Drawing.Font 'Georgia', 15, ([System.Drawing.FontStyle]::Italic), ([System.Drawing.GraphicsUnit]::Pixel)
$fQuote  = New-Object System.Drawing.Font 'UD Digi Kyokasho N', 16, ([System.Drawing.GraphicsUnit]::Pixel)
$fPill   = New-Object System.Drawing.Font 'BIZ UDGothic', 15, ([System.Drawing.FontStyle]::Bold), ([System.Drawing.GraphicsUnit]::Pixel)
$fFoot   = New-Object System.Drawing.Font 'Georgia', 12, ([System.Drawing.GraphicsUnit]::Pixel)

$null = Draw-Centered $text['kicker'] $fKicker $InkSoft $tx 84 2
$null = Draw-Centered $text['title'] $fTitle $Ink $tx 106 1
$null = Draw-Centered $text['latin'] $fLatin $Pink $tx 166 0.5

# divider: a stitch with a star in the middle
$dy = 200
$dp = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(190, $Lavender)), 1.2
$dp.DashPattern = [single[]]@(2.4, 2.2)
$g.DrawLine($dp, $tx - 96, $dy, $tx - 12, $dy)
$g.DrawLine($dp, $tx + 12, $dy, $tx + 96, $dy)
$dp.Dispose()
Fill-Star $tx $dy 6 $Moon

$null = Draw-Centered $text['quote1'] $fQuote $InkSoft $tx 218 0.5
$null = Draw-Centered $text['quote2'] $fQuote $InkSoft $tx 242 0.5

# a small wooden plate with the remaining time, like the clock's display
$pw = 128; $ph = 30; $px = $tx - $pw / 2; $py = 284
$pp = New-Object System.Drawing.Drawing2D.GraphicsPath
$pr = 8
$pp.AddArc($px, $py, 2 * $pr, 2 * $pr, 180, 90); $pp.AddArc($px + $pw - 2 * $pr, $py, 2 * $pr, 2 * $pr, 270, 90)
$pp.AddArc($px + $pw - 2 * $pr, $py + $ph - 2 * $pr, 2 * $pr, 2 * $pr, 0, 90); $pp.AddArc($px, $py + $ph - 2 * $pr, 2 * $pr, 2 * $pr, 90, 90)
$pp.CloseFigure()
$pb = New-Object System.Drawing.SolidBrush $Cream
$g.FillPath($pb, $pp)
$pb.Dispose()
$ppen = New-Object System.Drawing.Pen (C 190 125 88), 3
$g.DrawPath($ppen, $pp)
$ppen.Dispose(); $pp.Dispose()
$null = Draw-Centered $text['pill'] $fPill $Walnut $tx ($py + 6) 1

$null = Draw-Centered $text['footer'] $fFoot ([System.Drawing.Color]::FromArgb(170, $InkSoft)) $tx 352 0.3

foreach ($f in @($fKicker, $fTitle, $fLatin, $fQuote, $fPill, $fFoot)) { $f.Dispose() }
$g.Dispose()

# --- scale down and save as an opaque 24bit PNG ---------------------------
$outBmp = New-Object System.Drawing.Bitmap $OW, $OH, ([System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
$og = [System.Drawing.Graphics]::FromImage($outBmp)
$og.InterpolationMode = 'HighQualityBicubic'
$og.PixelOffsetMode = 'HighQuality'
$og.CompositingQuality = 'HighQuality'
$attr = New-Object System.Drawing.Imaging.ImageAttributes
$attr.SetWrapMode([System.Drawing.Drawing2D.WrapMode]::TileFlipXY)
$og.DrawImage($bmp, (New-Object System.Drawing.Rectangle 0, 0, $OW, $OH), 0, 0, $bmp.Width, $bmp.Height, 'Pixel', $attr)
$attr.Dispose(); $og.Dispose(); $bmp.Dispose()
$outBmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
$outBmp.Dispose()
Write-Host ("wrote: {0}" -f $Out)
