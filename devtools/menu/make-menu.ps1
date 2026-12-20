<#
.SYNOPSIS
    Draws the owner-draw menu images of Ato5fun-chan (\0) and Okidokei-yu (\1).
.DESCRIPTION
    Writes into ghost/master/menu/:
      menu_background.png, menu_foreground.png, menu_sidebar.png                 (\0)
      menu_clock_background.png, menu_clock_foreground.png, menu_clock_sidebar.png (\1)
      menu_dark_*.png (\0) and menu_clock_dark_*.png (\1): the same at night, for SSP's dark mode
    mouse.dic returns one set or the other (On_menu.*), depending on which character was
    pressed last (OnMouseDown) and whether SSP is in dark mode (ato5_dark).
    The alignment (leftbottom / bottom) is in ghost/master/descript.txt.

    Beyond the image, SSP extends the right edge color of each row to the right and the top
    edge color of each column upward. So the right edge and the top rows are kept flat
    (the wood grain of the clock sidebar runs vertically, so it extends cleanly upward).

    \0: pajama-blue ground, the sleeping face (surface21) standing faintly in the bottom-left,
        a night sky sidebar with a crescent moon, stars and the name written upward.
    \1: cream dial ground with the clock (surface10) faintly in the bottom-left,
        a wooden sidebar with a small dial at its foot whose hands show 11:55.
    The selected row (foreground) carries a 3px mark on its left edge.
    This script is ASCII only (Windows PowerShell 5.1).
.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File devtools/menu/make-menu.ps1
#>
param(
    [string]$OutDir = ''
)

Add-Type -AssemblyName System.Drawing
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Definition
$root = (Resolve-Path (Join-Path $here '..\..')).Path
if (-not $OutDir) { $OutDir = Join-Path $root 'ghost\master\menu' }

function RGB($r, $g, $b, $a = 255) { [System.Drawing.Color]::FromArgb($a, $r, $g, $b) }

$bgW = 360
$bgH = 1024
$markW = 3
$sbW = 30
$sbH = 1024

$characters = @(
    @{
        Prefix = 'menu_'
        Name = 'Ato 5 fun'
        Figure = 21
        FigH = 300
        FigAlpha = 0.12
        Clock = $false
        Ground = (RGB 247 247 255)
        Select = (RGB 232 224 250)
        Mark = (RGB 236 145 186)
        Bar = (RGB 58 46 96)
        Rule = (RGB 122 86 165)
        Label = (RGB 236 232 252)
        Accent = (RGB 240 196 104)
        Ink = (RGB 62 47 91)
    },
    @{
        Prefix = 'menu_clock_'
        Name = 'Okidokei-yu'
        Figure = 10
        FigH = 150
        FigAlpha = 0.13
        Clock = $true
        Ground = (RGB 254 248 238)
        Select = (RGB 246 228 200)
        Mark = (RGB 190 125 88)
        Bar = (RGB 150 96 66)
        Rule = (RGB 222 180 102)
        Label = (RGB 254 244 228)
        Accent = (RGB 222 180 102)
        Ink = (RGB 92 56 38)
    },
    # dark (returned while SSP is in dark mode; same figures, a night palette)
    @{
        Prefix = 'menu_dark_'
        Name = 'Ato 5 fun'
        Figure = 21
        FigH = 300
        FigAlpha = 0.08
        Clock = $false
        Ground = (RGB 34 31 72)
        Select = (RGB 62 54 112)
        Mark = (RGB 236 145 186)
        Bar = (RGB 26 22 58)
        Rule = (RGB 164 134 210)
        Label = (RGB 236 232 252)
        Accent = (RGB 240 196 104)
        Ink = (RGB 62 47 91)
    },
    @{
        Prefix = 'menu_clock_dark_'
        Name = 'Okidokei-yu'
        Figure = 10
        FigH = 150
        FigAlpha = 0.08
        Clock = $true
        Ground = (RGB 44 32 26)
        Select = (RGB 78 56 42)
        Mark = (RGB 204 146 104)
        Bar = (RGB 96 62 44)
        Rule = (RGB 222 180 102)
        Label = (RGB 254 244 228)
        Accent = (RGB 222 180 102)
        Ink = (RGB 92 56 38)
    }
)

function New-Canvas($w, $h) {
    $bmp = New-Object System.Drawing.Bitmap $w, $h, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.InterpolationMode = 'HighQualityBicubic'
    $g.PixelOffsetMode = 'HighQuality'
    $g.SmoothingMode = 'AntiAlias'
    $g.CompositingQuality = 'HighQuality'
    $g.TextRenderingHint = 'AntiAlias'
    return @($bmp, $g)
}

# premultiply so the color under alpha 0 does not bleed into the edges when scaled
function Open-Image($path) {
    $src = [System.Drawing.Image]::FromFile((Resolve-Path $path))
    $bmp = New-Object System.Drawing.Bitmap $src.Width, $src.Height, ([System.Drawing.Imaging.PixelFormat]::Format32bppPArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.DrawImage($src, 0, 0, $src.Width, $src.Height)
    $g.Dispose()
    $src.Dispose()
    return $bmp
}

# A surface as SSP composes it (the faces are surface0 with a face part; see devtools/flatten-surface.py)
function Get-Surface([int]$n) {
    $tmp = Join-Path $env:TEMP "ato5fun-menu-surface$n.png"
    & python (Join-Path $root 'devtools\flatten-surface.py') $n $tmp
    if ($LASTEXITCODE -ne 0) { throw 'flatten-surface.py failed (it needs Python 3 with Pillow)' }
    return $tmp
}

# Blur by shrinking to 1/$factor (premultiplied, so the transparent edge does not bleed) and stretching
# it back up with bicubic, which keeps it soft. The text of the menu runs over the figure,
# so it is kept soft and faint.
function Get-Blurred($img, [int]$factor) {
    $w = [Math]::Max(1, [int]($img.Width / $factor))
    $h = [Math]::Max(1, [int]($img.Height / $factor))
    $bmp = New-Object System.Drawing.Bitmap $w, $h, ([System.Drawing.Imaging.PixelFormat]::Format32bppPArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.InterpolationMode = 'HighQualityBicubic'
    $g.PixelOffsetMode = 'HighQuality'
    $g.DrawImage($img, 0, 0, $w, $h)
    $g.Dispose()
    # back up to the original size, doubling at a time (one big stretch would show steps along the outline)
    $cur = $bmp
    while ($cur.Width -lt $img.Width -or $cur.Height -lt $img.Height) {
        $nw = [Math]::Min($img.Width, $cur.Width * 2)
        $nh = [Math]::Min($img.Height, $cur.Height * 2)
        $next = New-Object System.Drawing.Bitmap $nw, $nh, ([System.Drawing.Imaging.PixelFormat]::Format32bppPArgb)
        $g = [System.Drawing.Graphics]::FromImage($next)
        $g.InterpolationMode = 'HighQualityBicubic'
        $g.PixelOffsetMode = 'HighQuality'
        $g.DrawImage($cur, 0, 0, $nw, $nh)
        $g.Dispose()
        $cur.Dispose()
        $cur = $next
    }
    return $cur
}

function Draw-Faint($g, $img, $dx, $dy, $dw, $dh, $alpha) {
    $m = New-Object System.Drawing.Imaging.ColorMatrix
    $m.Matrix33 = [single]$alpha
    $attr = New-Object System.Drawing.Imaging.ImageAttributes
    $attr.SetColorMatrix($m)
    $attr.SetWrapMode([System.Drawing.Drawing2D.WrapMode]::TileFlipXY)
    $rect = New-Object System.Drawing.Rectangle $dx, $dy, $dw, $dh
    $g.DrawImage($img, $rect, 0, 0, $img.Width, $img.Height, 'Pixel', $attr)
    $attr.Dispose()
}

function Fill-Star($g, [float]$cx, [float]$cy, [float]$r, $color) {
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

function Fill-Moon($g, [float]$cx, [float]$cy, [float]$r, $color) {
    $outer = New-Object System.Drawing.Drawing2D.GraphicsPath
    $outer.AddEllipse($cx - $r, $cy - $r, 2 * $r, 2 * $r)
    $inner = New-Object System.Drawing.Drawing2D.GraphicsPath
    $inner.AddEllipse($cx - $r * 1.45, $cy - $r * 0.55, 2 * $r, 2 * $r)
    $reg = New-Object System.Drawing.Region $outer
    $reg.Exclude($inner)
    $b = New-Object System.Drawing.SolidBrush $color
    $g.FillRegion($b, $reg)
    $b.Dispose(); $reg.Dispose(); $outer.Dispose(); $inner.Dispose()
}

# a small dial; the hands show 11:55
function Draw-Dial($g, [float]$cx, [float]$cy, [float]$r, $face, $rim, $hand) {
    $b = New-Object System.Drawing.SolidBrush $face
    $g.FillEllipse($b, $cx - $r, $cy - $r, 2 * $r, 2 * $r)
    $b.Dispose()
    $p = New-Object System.Drawing.Pen $rim, 1.5
    $g.DrawEllipse($p, $cx - $r, $cy - $r, 2 * $r, 2 * $r)
    $p.Dispose()
    $p = New-Object System.Drawing.Pen $hand, 0.8
    for ($i = 0; $i -lt 12; $i += 3) {
        $a = [Math]::PI * 2 * $i / 12
        $g.DrawLine($p, [float]($cx + [Math]::Sin($a) * $r * 0.7), [float]($cy - [Math]::Cos($a) * $r * 0.7), [float]($cx + [Math]::Sin($a) * $r * 0.88), [float]($cy - [Math]::Cos($a) * $r * 0.88))
    }
    $p.Dispose()
    $p = New-Object System.Drawing.Pen $hand, 1.4
    $p.StartCap = 'Round'; $p.EndCap = 'Round'
    $ah = [Math]::PI * 2 * (11 + 55 / 60.0) / 12
    $am = [Math]::PI * 2 * 55 / 60.0
    $g.DrawLine($p, $cx, $cy, [float]($cx + [Math]::Sin($ah) * $r * 0.45), [float]($cy - [Math]::Cos($ah) * $r * 0.45))
    $p.Width = 1.0
    $g.DrawLine($p, $cx, $cy, [float]($cx + [Math]::Sin($am) * $r * 0.7), [float]($cy - [Math]::Cos($am) * $r * 0.7))
    $p.Dispose()
}

# background or foreground: flat ground with the figure standing faintly in the bottom-left
function New-Ground($ch, $fig, $fill, [bool]$selected) {
    $c = New-Canvas $bgW $bgH
    $bmp = $c[0]; $g = $c[1]
    $g.Clear($fill)
    $h = $ch.FigH
    $w = [int]($fig.Width * $h / $fig.Height)
    Draw-Faint $g $fig 8 ($bgH - $h - 6) $w $h $ch.FigAlpha
    if (-not $ch.Clock) {
        # a few faint stars over her head
        $sc = [System.Drawing.Color]::FromArgb(70, $ch.Rule)
        Fill-Star $g ($w + 18) ($bgH - $h + 20) 5 $sc
        Fill-Star $g ($w + 34) ($bgH - $h + 46) 3 $sc
        Fill-Star $g ($w + 8) ($bgH - $h + 62) 2.5 $sc
    }
    if ($selected) {
        $brush = New-Object System.Drawing.SolidBrush $ch.Mark
        $g.FillRectangle($brush, 0, 0, $markW, $bgH)
        $brush.Dispose()
    }
    $g.Dispose()
    return $bmp
}

function New-Sidebar($ch) {
    $c = New-Canvas $sbW $sbH
    $sb = $c[0]; $g = $c[1]
    $g.Clear($ch.Bar)
    $cx = [float](($sbW - 3) / 2)

    if ($ch.Clock) {
        # vertical wood grain: thin lines of a lighter and a darker brown
        $rnd = New-Object System.Random 5
        for ($x = 1; $x -lt $sbW - 3; $x += 2) {
            $a = $rnd.Next(10, 34)
            $col = if ($rnd.Next(2) -eq 0) { [System.Drawing.Color]::FromArgb($a, 255, 220, 180) } else { [System.Drawing.Color]::FromArgb($a, 60, 30, 15) }
            $p = New-Object System.Drawing.Pen $col, 1
            $g.DrawLine($p, [float]($x + 0.5), 0, [float]($x + 0.5), $sbH)
            $p.Dispose()
        }
    }
    $pen = New-Object System.Drawing.Pen $ch.Rule, 1
    $g.DrawLine($pen, $sbW - 3.5, 0, $sbW - 3.5, $sbH)
    $pen.Dispose()

    $footY = $sbH - 16
    if ($ch.Clock) {
        Draw-Dial $g $cx $footY 10.5 (RGB 254 246 232) $ch.Accent $ch.Ink
    } else {
        Fill-Moon $g ($cx + 1) $footY 9 $ch.Accent
        Fill-Star $g ($cx - 6) ($footY - 4) 2.6 $ch.Label
    }

    # the name, written upward above the foot
    $font = New-Object System.Drawing.Font 'Georgia', 13, ([System.Drawing.FontStyle]::Italic), ([System.Drawing.GraphicsUnit]::Pixel)
    $size = $g.MeasureString($ch.Name, $font)
    $state = $g.Save()
    $g.TranslateTransform($cx, [single]($footY - 18))
    $g.RotateTransform(-90)
    $brush = New-Object System.Drawing.SolidBrush $ch.Label
    $g.DrawString($ch.Name, $font, $brush, [single]0, [single](-$size.Height / 2))
    $brush.Dispose()
    $g.Restore($state)
    $font.Dispose()

    # beyond the name: stars (\0) or a brass pin (\1), fading out before the flat top rows
    $top = $footY - 18 - $size.Width - 10
    if ($ch.Clock) {
        $b = New-Object System.Drawing.SolidBrush $ch.Accent
        $g.FillEllipse($b, $cx - 2.5, $top - 2.5, 5, 5)
        $b.Dispose()
    } else {
        $rnd = New-Object System.Random 55
        for ($i = 0; $i -lt 14; $i++) {
            $y = $top - $i * 17 - $rnd.Next(0, 9)
            $x = 4 + $rnd.Next(0, $sbW - 11)
            $a = [int](200 * (1 - $i / 14.0))
            Fill-Star $g $x $y (1.2 + $rnd.NextDouble() * 1.6) ([System.Drawing.Color]::FromArgb($a, $ch.Label))
        }
    }
    $g.Dispose()
    return $sb
}

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$OutDir = (Resolve-Path $OutDir).Path
$png = [System.Drawing.Imaging.ImageFormat]::Png
$figBlur = 6   # the figure behind the rows is shrunk to 1/6 and stretched back (a soft blur)

foreach ($ch in $characters) {
    $full = Open-Image (Get-Surface $ch.Figure)
    $fig = Get-Blurred $full $figBlur
    $full.Dispose()

    $bmp = New-Ground $ch $fig $ch.Ground $false
    $bmp.Save((Join-Path $OutDir ($ch.Prefix + 'background.png')), $png)
    $bmp.Dispose()

    $bmp = New-Ground $ch $fig $ch.Select $true
    $bmp.Save((Join-Path $OutDir ($ch.Prefix + 'foreground.png')), $png)
    $bmp.Dispose()

    $bmp = New-Sidebar $ch
    $bmp.Save((Join-Path $OutDir ($ch.Prefix + 'sidebar.png')), $png)
    $bmp.Dispose()

    $fig.Dispose()
}

Get-ChildItem -LiteralPath $OutDir -Filter 'menu_*.png' | ForEach-Object { '{0}  {1} bytes' -f $_.Name, $_.Length }
