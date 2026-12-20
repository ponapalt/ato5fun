<#
.SYNOPSIS
    Draws the image files of the balloon "ato5fun" and copies its text files.
.DESCRIPTION
    Writes 32bit RGBA PNG files into <ghost root>/ato5fun/ (the balloon that install.txt bundles).

    Geometry:
      canvas 400 x H, body x = 10..390 (380 wide), the tail goes 9px out on the left or right.
      tail center y = H - 115 (sakura) / H - 58 (kero).
    Heights (text/ato5fun/descript.txt promises the line counts; font.height 14, 25 full width
    glyphs per line). Measured in SSP: s0 at 212 showed 11 lines and k0 at 132 showed 6 lines,
    so a line is about 15px (font.height + 1) and nothing extra is kept at the bottom.
    The text area is height - 38 (validrect top 14 + bottom 24); each height below is chosen
    to sit in the middle of the range that gives exactly the promised count (n + 0.5 lines):
      s0/s1 196 (10 lines), s2/s3 420 (25 lines), k0/k1 121 (5 lines), k2/k3 196 (10 lines).
    The talks were written for the SSP default balloon "ssp" (24 glyphs x 10 lines, 5 for kero),
    so these hold at least as much in both directions.

    Two looks, one for each character:
      sakura (\0, Ato5fun-chan): a pillowcase. Pajama-blue sheet, lavender (hair) seam, a dashed
        pink (nightcap) stitch inside it, a crescent moon and two stars sewn on the top right,
        a faint "zzZ" in the bottom right. The tail is a pair of dream bubbles.
      kero (\1, Okidokei-yu): the mantel clock. Cream dial, wooden frame, minute ticks along the top,
        brass screws in the corners, a faint dial in the bottom right whose hands show 11:55
        ("five more minutes"). The tail is a plain wooden wedge.
    Dark looks: the same two balloons at night, as ids 4/5 (normal) and 6/7 (tall) of both scopes
      (balloons4-7, balloonk4-7). The ghost sends \b[4] / \b[6] while SSP is in dark mode and the
      balloon is this one. Their text colors are in text/dark-sakura.txt and text/dark-kero.txt
      (copied as balloon?4s.txt ... balloon?7s.txt). Arrows, markers, input boxes and the
      thumbnail stay as they are.
    Input boxes use the pillowcase without the ornaments; their captions are part of the image.

    The text files (descript.txt, readme.txt, ...) are kept in text/ and copied as they are.
    This script is ASCII only (Windows PowerShell 5.1 reads a BOM-less file as ANSI).
.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File devtools/balloon/make-balloon.ps1
#>
[CmdletBinding()]
param(
    [string]$OutDir = '',
    [string]$TextDir = ''
)

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Definition
$root = (Resolve-Path (Join-Path $here '..\..')).Path
if (-not $OutDir) { $OutDir = Join-Path $root 'ato5fun' }
if (-not $TextDir) { $TextDir = Join-Path $here 'text' }
Add-Type -AssemblyName System.Drawing

$cs = @'
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;

public class Look
{
    public Color FillTop, FillBottom, Frame, Inner, Accent, Ink;
    public bool Clock = false;     // false = pillowcase (sakura), true = mantel clock (kero)
    public bool Ornament = true;   // moon and stars / ticks and screws
    public bool Watermark = true;  // zzZ / faint dial
    public int Sheen = 110;        // alpha of the white light along the top (small for the dark looks)
}

public static class Draw
{
    public static Color C(int r, int g, int b) { return Color.FromArgb(255, r, g, b); }
    public static Color A(int a, Color c) { return Color.FromArgb(a, c.R, c.G, c.B); }

    static GraphicsPath Round(RectangleF rc, float rad)
    {
        GraphicsPath p = new GraphicsPath();
        float d = Math.Max(1f, rad * 2);
        p.AddArc(rc.Left, rc.Top, d, d, 180, 90);
        p.AddArc(rc.Right - d, rc.Top, d, d, 270, 90);
        p.AddArc(rc.Right - d, rc.Bottom - d, d, d, 0, 90);
        p.AddArc(rc.Left, rc.Bottom - d, d, d, 90, 90);
        p.CloseFigure();
        return p;
    }

    // body of the clock balloon with the wooden wedge (dir: 0 none, 1 right, 2 left)
    static GraphicsPath ClockBody(RectangleF rc, float rad, int dir, float tpos)
    {
        GraphicsPath p = new GraphicsPath();
        float L = rc.Left, T = rc.Top, R = rc.Right, B = rc.Bottom, d = rad * 2;
        float half = 8f, tout = 8f;
        p.AddArc(L, T, d, d, 180, 90);
        p.AddArc(R - d, T, d, d, 270, 90);
        if (dir == 1)
        {
            p.AddLine(R, tpos - half, R + tout, tpos + 2f);
            p.AddLine(R + tout, tpos + 2f, R, tpos + half);
        }
        p.AddArc(R - d, B - d, d, d, 0, 90);
        p.AddArc(L, B - d, d, d, 90, 90);
        if (dir == 2)
        {
            p.AddLine(L, tpos + half, L - tout, tpos + 2f);
            p.AddLine(L - tout, tpos + 2f, L, tpos - half);
        }
        p.CloseFigure();
        return p;
    }

    static void Bubble(Graphics g, float cx, float cy, float r, Look t)
    {
        RectangleF e = new RectangleF(cx - r, cy - r, r * 2, r * 2);
        using (SolidBrush b = new SolidBrush(t.FillTop)) g.FillEllipse(b, e);
        using (Pen pen = new Pen(t.Frame, 1.8f)) g.DrawEllipse(pen, e);
        // a glint on the upper left, as on a soap bubble
        if (r > 3f)
            using (Pen pen = new Pen(A(200, t.Inner), 1.1f))
                g.DrawArc(pen, cx - r * 0.55f, cy - r * 0.55f, r * 1.1f, r * 1.1f, 190, 70);
    }

    // four-pointed star
    static void Star(Graphics g, float cx, float cy, float r, Color c)
    {
        float k = r * 0.32f;
        PointF[] pt = new PointF[] {
            new PointF(cx, cy - r), new PointF(cx + k, cy - k), new PointF(cx + r, cy), new PointF(cx + k, cy + k),
            new PointF(cx, cy + r), new PointF(cx - k, cy + k), new PointF(cx - r, cy), new PointF(cx - k, cy - k) };
        using (SolidBrush b = new SolidBrush(c)) g.FillPolygon(b, pt);
    }

    // crescent moon opening to the lower left
    static void Moon(Graphics g, float cx, float cy, float r, Color fill, Color ground)
    {
        using (GraphicsPath outer = new GraphicsPath())
        using (GraphicsPath inner = new GraphicsPath())
        {
            outer.AddEllipse(cx - r, cy - r, r * 2, r * 2);
            inner.AddEllipse(cx - r * 1.45f, cy - r * 0.55f, r * 2, r * 2);
            using (Region reg = new Region(outer))
            {
                reg.Exclude(inner);
                using (SolidBrush b = new SolidBrush(fill)) g.FillRegion(b, reg);
            }
        }
    }

    static FontFamily Family(string[] names)
    {
        foreach (string n in names) { try { return new FontFamily(n); } catch { } }
        return new FontFamily(GenericFontFamilies.Serif);
    }

    public static Bitmap Balloon(int w, int h, RectangleF rc, int dir, float tpos, Look t)
    {
        Bitmap bmp = new Bitmap(w, h, PixelFormat.Format32bppArgb);
        using (Graphics g = Graphics.FromImage(bmp))
        {
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.PixelOffsetMode = PixelOffsetMode.HighQuality;
            g.TextRenderingHint = TextRenderingHint.AntiAlias;
            g.Clear(Color.Transparent);
            if (t.Clock) DrawClock(g, rc, dir, tpos, t); else DrawPillow(g, rc, dir, tpos, t);
        }
        return bmp;
    }

    static void Fill(Graphics g, GraphicsPath p, RectangleF rc, Look t)
    {
        using (LinearGradientBrush br = new LinearGradientBrush(
                new RectangleF(rc.X, rc.Y - 1, rc.Width, rc.Height + 2), t.FillTop, t.FillBottom, 90f))
            g.FillPath(br, p);
        // a soft light along the top, like the sheen of a pillow
        float sh = Math.Min(rc.Height * 0.4f, 70f);
        if (sh > 4f)
        {
            Region keep = g.Clip;
            g.SetClip(p);
            using (LinearGradientBrush br = new LinearGradientBrush(
                    new RectangleF(rc.X, rc.Y - 1, rc.Width, sh + 1),
                    Color.FromArgb(t.Sheen, 255, 255, 255), Color.FromArgb(0, 255, 255, 255), 90f))
            {
                // the last row of the band would wrap around to the first color (a faint line on dark looks)
                br.WrapMode = WrapMode.TileFlipXY;
                g.FillRectangle(br, rc.X, rc.Y, rc.Width, sh);
            }
            g.Clip = keep;
        }
    }

    static void DrawPillow(Graphics g, RectangleF rc, int dir, float tpos, Look t)
    {
        float rad = 18f;
        using (GraphicsPath p = Round(rc, rad))
        {
            Fill(g, p, rc, t);
            if (t.Watermark)
            {
                Region keep = g.Clip;
                g.SetClip(p);
                float size = Math.Min(rc.Height * 0.42f, 64f);
                using (FontFamily ff = Family(new string[] { "Georgia", "Palatino Linotype", "Times New Roman" }))
                using (SolidBrush b = new SolidBrush(A(30, t.Frame)))
                {
                    string[] zs = new string[] { "z", "z", "Z" };
                    float[] sc = new float[] { 0.55f, 0.75f, 1.0f };
                    float x = rc.Right - size * 1.75f, y = rc.Bottom - size * 0.55f;
                    for (int i = 0; i < 3; i++)
                    {
                        using (Font f = new Font(ff, size * sc[i], FontStyle.Italic, GraphicsUnit.Pixel))
                        {
                            float fy = y - size * sc[i] * 0.95f - i * size * 0.18f;
                            g.DrawString(zs[i], f, b, x, fy);
                            x += size * sc[i] * 0.55f;
                        }
                    }
                }
                g.Clip = keep;
            }
            using (Pen pen = new Pen(t.Frame, 2f)) { pen.LineJoin = LineJoin.Round; g.DrawPath(pen, p); }
        }

        // the seam: a dashed stitch a little inside the edge
        float inset = 5.5f;
        RectangleF sr = RectangleF.Inflate(rc, -inset, -inset);
        using (GraphicsPath sp = Round(sr, rad - inset))
        using (Pen pen = new Pen(A(230, t.Inner), 1.4f))
        {
            pen.DashPattern = new float[] { 2.6f, 2.0f };
            pen.DashCap = DashCap.Round;
            g.DrawPath(pen, sp);
        }

        if (t.Ornament)
        {
            // moon and two stars sewn over the seam, top right (above the first line of text)
            float my = sr.Top;
            float mx = sr.Right - 22f;
            using (SolidBrush b = new SolidBrush(t.FillTop))
                g.FillEllipse(b, mx - 22f, my - 3.5f, 30f, 7f);
            Moon(g, mx, my, 6f, t.Accent, t.FillTop);
            Star(g, mx - 12f, my - 0.5f, 3.2f, t.Accent);
            Star(g, mx - 19f, my + 1f, 2.0f, A(220, t.Inner));
        }

        // dream bubbles in place of a tail: a big one against the edge, a small one further out and below
        if (dir == 1 || dir == 2)
        {
            float s = (dir == 1) ? 1f : -1f;
            float edge = (dir == 1) ? rc.Right : rc.Left;
            Bubble(g, edge + s * 2.6f, tpos - 4f, 5.2f, t);
            Bubble(g, edge + s * 6.0f, tpos + 6.5f, 2.6f, t);
        }
    }

    static void DrawClock(Graphics g, RectangleF rc, int dir, float tpos, Look t)
    {
        float rad = 7f;
        using (GraphicsPath p = ClockBody(rc, rad, dir, tpos))
        {
            Fill(g, p, rc, t);

            if (t.Watermark)
            {
                // faint dial in the bottom right; the hands show 11:55
                Region keep = g.Clip;
                g.SetClip(p);
                float r = Math.Min(rc.Height * 0.36f, 40f);
                float cx = rc.Right - r - 10f, cy = rc.Bottom - r * 0.72f;
                Color c = A(34, t.Frame);
                using (Pen pen = new Pen(c, 1.6f)) g.DrawEllipse(pen, cx - r, cy - r, r * 2, r * 2);
                using (Pen pen = new Pen(c, 1.2f))
                    for (int i = 0; i < 12; i++)
                    {
                        double a = Math.PI * 2 * i / 12;
                        float s = (float)Math.Sin(a), co = (float)Math.Cos(a);
                        float r0 = (i % 3 == 0) ? r * 0.74f : r * 0.82f;
                        g.DrawLine(pen, cx + s * r0, cy - co * r0, cx + s * r * 0.9f, cy - co * r * 0.9f);
                    }
                using (Pen pen = new Pen(c, 2.2f))
                {
                    pen.StartCap = LineCap.Round; pen.EndCap = LineCap.Round;
                    double ah = Math.PI * 2 * (11 + 55 / 60.0) / 12;   // hour hand
                    double am = Math.PI * 2 * 55 / 60.0;               // minute hand
                    g.DrawLine(pen, cx, cy, cx + (float)Math.Sin(ah) * r * 0.45f, cy - (float)Math.Cos(ah) * r * 0.45f);
                    pen.Width = 1.6f;
                    g.DrawLine(pen, cx, cy, cx + (float)Math.Sin(am) * r * 0.68f, cy - (float)Math.Cos(am) * r * 0.68f);
                }
                g.Clip = keep;
            }

            // the wooden frame: a thick warm band with a darker outer line
            using (Pen pen = new Pen(t.Frame, 3.2f)) { pen.LineJoin = LineJoin.Round; g.DrawPath(pen, p); }
            using (Pen pen = new Pen(t.Ink, 1f)) { pen.LineJoin = LineJoin.Round; pen.Color = A(150, t.Ink); g.DrawPath(pen, p); }
        }

        float inset = 4.5f;
        RectangleF ir = RectangleF.Inflate(rc, -inset, -inset);
        using (GraphicsPath ip = Round(ir, 3f))
        using (Pen pen = new Pen(A(170, t.Inner), 1f))
            g.DrawPath(pen, ip);

        if (t.Ornament)
        {
            // minute ticks under the top rule: 60 of them, every fifth one longer
            float x0 = ir.Left + 14f, x1 = ir.Right - 14f;
            using (Pen minor = new Pen(A(150, t.Inner), 1f))
            using (Pen major = new Pen(A(220, t.Frame), 1.3f))
                for (int i = 0; i <= 60; i++)
                {
                    float x = x0 + (x1 - x0) * i / 60f;
                    if (i % 5 == 0) g.DrawLine(major, x, ir.Top + 1f, x, ir.Top + 5.5f);
                    else g.DrawLine(minor, x, ir.Top + 1f, x, ir.Top + 3.2f);
                }
            // brass screws in the corners
            float k = 7.5f;
            Screw(g, ir.Left + k - 2f, ir.Top + k - 2f, t);
            Screw(g, ir.Right - k + 2f, ir.Top + k - 2f, t);
            Screw(g, ir.Right - k + 2f, ir.Bottom - k + 2f, t);
            Screw(g, ir.Left + k - 2f, ir.Bottom - k + 2f, t);
        }
    }

    static void Screw(Graphics g, float cx, float cy, Look t)
    {
        float r = 2.4f;
        using (SolidBrush b = new SolidBrush(t.Accent)) g.FillEllipse(b, cx - r, cy - r, r * 2, r * 2);
        using (Pen pen = new Pen(A(200, t.Ink), 0.8f))
        {
            g.DrawEllipse(pen, cx - r, cy - r, r * 2, r * 2);
            g.DrawLine(pen, cx - r * 0.6f, cy + r * 0.6f, cx + r * 0.6f, cy - r * 0.6f);
        }
    }

    // back: Empty = none; otherwise a label of that color is laid under the text first (it breaks the seam)
    public static void Caption(Bitmap b, string text, Color c, float x, float y, float size, string[] fonts, FontStyle st, Color back)
    {
        using (Graphics g = Graphics.FromImage(b))
        {
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.TextRenderingHint = TextRenderingHint.AntiAlias;
            using (FontFamily ff = Family(fonts))
            using (Font f = new Font(ff, size, st, GraphicsUnit.Pixel))
            using (SolidBrush br = new SolidBrush(c))
            {
                if (!back.IsEmpty)
                {
                    SizeF sz = g.MeasureString(text, f);
                    using (SolidBrush bb = new SolidBrush(back))
                        g.FillRectangle(bb, x - 1f, y + sz.Height * 0.2f, sz.Width + 1f, sz.Height * 0.62f);
                }
                g.DrawString(text, f, br, x, y);
            }
        }
    }

    // scroll arrow, 9 x 8: a rounded triangle
    public static Bitmap Arrow(bool up, Color fill, Color edge)
    {
        Bitmap b = new Bitmap(9, 8, PixelFormat.Format32bppArgb);
        using (Graphics g = Graphics.FromImage(b))
        {
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.Clear(Color.Transparent);
            PointF[] p = up
                ? new PointF[] { new PointF(4.5f, 1f), new PointF(8f, 6.5f), new PointF(1f, 6.5f) }
                : new PointF[] { new PointF(4.5f, 7f), new PointF(1f, 1.5f), new PointF(8f, 1.5f) };
            using (SolidBrush br = new SolidBrush(fill)) g.FillPolygon(br, p);
            using (Pen pen = new Pen(edge, 1f)) { pen.LineJoin = LineJoin.Round; g.DrawPolygon(pen, p); }
        }
        return b;
    }

    // SSTP marker, 9 x 9: a star (sakura) or a brass screw head (kero)
    public static Bitmap Marker(bool star, Color fill, Color edge)
    {
        Bitmap b = new Bitmap(9, 9, PixelFormat.Format32bppArgb);
        using (Graphics g = Graphics.FromImage(b))
        {
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.Clear(Color.Transparent);
            if (star)
            {
                Star(g, 4.5f, 4.5f, 4.3f, edge);
                Star(g, 4.5f, 4.5f, 3.0f, fill);
            }
            else
            {
                using (SolidBrush br = new SolidBrush(fill)) g.FillEllipse(br, 0.8f, 0.8f, 7.4f, 7.4f);
                using (Pen pen = new Pen(edge, 1f))
                {
                    g.DrawEllipse(pen, 0.8f, 0.8f, 7.4f, 7.4f);
                    g.DrawLine(pen, 2.6f, 6.4f, 6.4f, 2.6f);
                }
            }
        }
        return b;
    }

    // "connecting" marker, 40 x 14: the sakura one snores (z, zz, zzZ), the kero one ticks
    public static Bitmap Online(int frame, bool clock, Color ink, Color accent)
    {
        Bitmap b = new Bitmap(40, 14, PixelFormat.Format32bppArgb);
        using (Graphics g = Graphics.FromImage(b))
        {
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.TextRenderingHint = TextRenderingHint.AntiAlias;
            g.Clear(Color.Transparent);
            if (!clock)
            {
                using (FontFamily ff = Family(new string[] { "Georgia", "Palatino Linotype", "Times New Roman" }))
                {
                    string[] zs = new string[] { "z", "z", "Z" };
                    float[] sz = new float[] { 8f, 10f, 12.5f };
                    float x = 1f;
                    for (int i = 0; i < 3; i++)
                    {
                        Color c = i < frame ? ink : Color.FromArgb(70, ink);
                        using (Font f = new Font(ff, sz[i], FontStyle.Italic, GraphicsUnit.Pixel))
                        using (SolidBrush br = new SolidBrush(c))
                            g.DrawString(zs[i], f, br, x, 13f - sz[i] * 1.15f - i * 0.8f);
                        x += sz[i] * 0.7f + 1f;
                    }
                }
            }
            else
            {
                // a small dial whose hand moves a quarter turn each frame
                float cx = 7f, cy = 7f, r = 5.6f;
                using (Pen pen = new Pen(ink, 1.2f)) g.DrawEllipse(pen, cx - r, cy - r, r * 2, r * 2);
                double a = Math.PI / 2 * frame;
                using (Pen pen = new Pen(accent, 1.4f))
                {
                    pen.EndCap = LineCap.Round;
                    g.DrawLine(pen, cx, cy, cx + (float)Math.Sin(a) * r * 0.75f, cy - (float)Math.Cos(a) * r * 0.75f);
                }
                using (SolidBrush br = new SolidBrush(ink))
                    for (int i = 0; i < 3; i++)
                        g.FillEllipse(br, 17f + i * 5f, 9f, 2.2f, 2.2f);
            }
        }
        return b;
    }
}
'@
Add-Type -TypeDefinition $cs -ReferencedAssemblies System.Drawing

function RGB($r, $g, $b) { [Draw]::C($r, $g, $b) }

# --- palette (also written down in devtools/README.md) ---------------------
# sakura: pajama blue sheet, hair lavender seam frame, nightcap pink stitch, butter moon, night violet ink
$lookS = New-Object Look
$lookS.FillTop = RGB 250 249 255
$lookS.FillBottom = RGB 232 237 252
$lookS.Frame = RGB 122 86 165
$lookS.Inner = RGB 236 145 186
$lookS.Accent = RGB 240 196 104
$lookS.Ink = RGB 62 47 91
# kero: cream dial, wood frame, dark walnut ink, brass screws
$lookK = New-Object Look
$lookK.Clock = $true
$lookK.FillTop = RGB 254 248 238
$lookK.FillBottom = RGB 245 229 206
$lookK.Frame = RGB 190 125 88
$lookK.Inner = RGB 160 104 74
$lookK.Accent = RGB 222 180 102
$lookK.Ink = RGB 92 56 38
# dark looks (balloon ids 4-7, used while SSP is in dark mode; same shapes, a night palette)
# sakura at night: deep indigo sheet, lighter lavender seam, the same pink stitch and butter moon
$lookSD = New-Object Look
$lookSD.FillTop = RGB 46 42 90
$lookSD.FillBottom = RGB 30 28 66
$lookSD.Frame = RGB 164 134 210
$lookSD.Inner = RGB 236 145 186
$lookSD.Accent = RGB 240 196 104
$lookSD.Ink = RGB 232 228 252
$lookSD.Sheen = 26
# kero at night: dark walnut dial, a warmer and lighter wooden frame, the same brass
$lookKD = New-Object Look
$lookKD.Clock = $true
$lookKD.FillTop = RGB 60 44 36
$lookKD.FillBottom = RGB 40 28 22
$lookKD.Frame = RGB 168 112 78
$lookKD.Inner = RGB 204 152 112
$lookKD.Accent = RGB 222 180 102
$lookKD.Ink = RGB 26 16 12
$lookKD.Sheen = 22
# input boxes: the pillowcase without moon, stars and zzZ
$lookC = New-Object Look
$lookC.FillTop = $lookS.FillTop
$lookC.FillBottom = $lookS.FillBottom
$lookC.Frame = $lookS.Frame
$lookC.Inner = $lookS.Inner
$lookC.Accent = $lookS.Accent
$lookC.Ink = $lookS.Ink
$lookC.Ornament = $false
$lookC.Watermark = $false

$latinFonts = [string[]]@('Georgia', 'Palatino Linotype', 'Times New Roman')

function Save-Png($Bitmap, $Path) {
    $Bitmap.Save($Path, [System.Drawing.Imaging.ImageFormat]::Png)
    $Bitmap.Dispose()
}

# copies a text file as it is (the repository keeps text files with LF; SSP reads them as well)
function Copy-Text([string]$From, [string]$To) {
    [System.IO.File]::WriteAllBytes($To, [System.IO.File]::ReadAllBytes($From))
}

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$OutDir = (Resolve-Path $OutDir).Path

# --- the balloons ------------------------------------------------------------
# name, height, look, tail offset from the bottom, tail direction (1 right, 2 left)
$specs = @(
    , @('balloons0', 196, $lookS, 115, 1)
    , @('balloons1', 196, $lookS, 115, 2)
    , @('balloons2', 420, $lookS, 115, 1)
    , @('balloons3', 420, $lookS, 115, 2)
    , @('balloonk0', 121, $lookK, 58, 1)
    , @('balloonk1', 121, $lookK, 58, 2)
    , @('balloonk2', 196, $lookK, 58, 1)
    , @('balloonk3', 196, $lookK, 58, 2)
    # dark: 4/5 = 0/1 and 6/7 = 2/3 (\b[4] and \b[6] while SSP is in dark mode; the odd ones face the other way)
    , @('balloons4', 196, $lookSD, 115, 1)
    , @('balloons5', 196, $lookSD, 115, 2)
    , @('balloons6', 420, $lookSD, 115, 1)
    , @('balloons7', 420, $lookSD, 115, 2)
    , @('balloonk4', 121, $lookKD, 58, 1)
    , @('balloonk5', 121, $lookKD, 58, 2)
    , @('balloonk6', 196, $lookKD, 58, 1)
    , @('balloonk7', 196, $lookKD, 58, 2)
)
foreach ($s in $specs) {
    $h = [int]$s[1]
    $rc = New-Object System.Drawing.RectangleF(10.0, 1.5, 380.0, ($h - 3.0))
    $bm = [Draw]::Balloon(400, $h, $rc, [int]$s[4], [float]($h - [int]$s[3]), $s[2])
    Save-Png $bm (Join-Path $OutDir ($s[0] + '.png'))
}

# --- input boxes (balloonc0-5) -------------------------------------------------
# 0 Send, 1 Communicate, 2 Teach, 3 Input, 4 Address bar, 5 Textarea (multi-line, SSP 2.9.10)
$capColor = [Draw]::A(230, $lookS.Frame)
$captions = @('Send', 'Communicate', 'Teach', 'Input', 'Address')
for ($i = 0; $i -lt $captions.Count; $i++) {
    $rc = New-Object System.Drawing.RectangleF(1.0, 1.0, 380.0, 46.0)
    $bm = [Draw]::Balloon(382, 48, $rc, 0, 0.0, $lookC)
    [Draw]::Caption($bm, $captions[$i], $capColor, 14.0, 1.5, 11.5, $latinFonts, [System.Drawing.FontStyle]::Italic, $lookC.FillTop)
    Save-Png $bm (Join-Path $OutDir "balloonc$i.png")
}
$rc = New-Object System.Drawing.RectangleF(1.0, 1.0, 380.0, 198.0)
$bm = [Draw]::Balloon(382, 200, $rc, 0, 0.0, $lookC)
[Draw]::Caption($bm, 'Dream diary', $capColor, 14.0, 1.5, 11.5, $latinFonts, [System.Drawing.FontStyle]::Italic, $lookC.FillTop)
Save-Png $bm (Join-Path $OutDir 'balloonc5.png')

# --- arrows and markers --------------------------------------------------------
$violet = $lookS.Frame
$violetDark = RGB 88 60 124
$wood = $lookK.Frame
$walnut = $lookK.Ink
Save-Png ([Draw]::Arrow($true, $violet, $violetDark)) (Join-Path $OutDir 'arrow0.png')
Save-Png ([Draw]::Arrow($false, $violet, $violetDark)) (Join-Path $OutDir 'arrow1.png')
Save-Png ([Draw]::Arrow($true, $wood, $walnut)) (Join-Path $OutDir 'arrowk0.png')
Save-Png ([Draw]::Arrow($false, $wood, $walnut)) (Join-Path $OutDir 'arrowk1.png')
Save-Png ([Draw]::Marker($true, $lookS.Accent, $violet)) (Join-Path $OutDir 'sstp.png')
Save-Png ([Draw]::Marker($false, $lookK.Accent, $walnut)) (Join-Path $OutDir 'sstpk.png')
for ($i = 0; $i -lt 4; $i++) {
    Save-Png ([Draw]::Online($i, $false, $violet, $lookS.Inner)) (Join-Path $OutDir "online$i.png")
    Save-Png ([Draw]::Online($i, $true, $walnut, $wood)) (Join-Path $OutDir "onlinek$i.png")
}

# --- thumbnail for the balloon list ------------------------------------------
# balloons0 with the name in it. .pnr: the top-left pixel (transparent) is the key color.
$text = @{}
foreach ($line in [System.IO.File]::ReadAllLines((Join-Path $TextDir 'thumbnail.txt'), [System.Text.Encoding]::UTF8)) {
    $i = $line.IndexOf('=')
    if ($i -gt 0) { $text[$line.Substring(0, $i)] = $line.Substring($i + 1) }
}
$src = [System.Drawing.Image]::FromFile((Join-Path $OutDir 'balloons0.png'))
$tb = New-Object System.Drawing.Bitmap($src.Width, $src.Height, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$g = [System.Drawing.Graphics]::FromImage($tb)
$g.DrawImage($src, 0, 0, $src.Width, $src.Height)
$g.Dispose(); $src.Dispose()
[Draw]::Caption($tb, $text['title'], [Draw]::A(240, $lookS.Ink), 28.0, 22.0, 30.0, [string[]]@('UD Digi Kyokasho N', 'Yu Gothic', 'MS Gothic'), [System.Drawing.FontStyle]::Regular, [System.Drawing.Color]::Empty)
[Draw]::Caption($tb, $text['sub'], [Draw]::A(220, $violet), 32.0, 64.0, 15.0, $latinFonts, [System.Drawing.FontStyle]::Italic, [System.Drawing.Color]::Empty)
Save-Png $tb (Join-Path $OutDir 'thumbnail.pnr')

# --- text files ---------------------------------------------------------------
$balloonText = Join-Path $TextDir 'ato5fun'
foreach ($f in Get-ChildItem -LiteralPath $balloonText -Filter *.txt -File) {
    Copy-Text $f.FullName (Join-Path $OutDir $f.Name)
}
foreach ($n in @('balloonk0s.txt', 'balloonk1s.txt', 'balloonk2s.txt', 'balloonk3s.txt')) {
    Copy-Text (Join-Path $TextDir 'kero-override.txt') (Join-Path $OutDir $n)
}
foreach ($n in 4..7) {
    Copy-Text (Join-Path $TextDir 'dark-sakura.txt') (Join-Path $OutDir "balloons${n}s.txt")
    Copy-Text (Join-Path $TextDir 'dark-kero.txt') (Join-Path $OutDir "balloonk${n}s.txt")
}
Copy-Text (Join-Path $TextDir 'textarea.txt') (Join-Path $OutDir 'balloonc5s.txt')

Write-Host ("wrote: {0}" -f $OutDir)
