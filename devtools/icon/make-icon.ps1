# make-icon.ps1 - task tray icons of ato5fun (SSP 2.9.40 or later reads PNG / APNG icons)
#
#   ghost/master/icon/awake.png  still image: the face of surface0 (descript.txt "icon")
#   ghost/master/icon/nap.png    APNG: the sleeping face of surface21 with z -> zZ -> zZz (surface201-203),
#                                0.9 s a frame like animation1 of the shell, so it does not flicker
#                                (descript.txt "icon.minimize", and \![set,tasktrayicon] while napping)
#
# Usage (from the root of the ghost):
#   powershell -NoProfile -ExecutionPolicy Bypass -File devtools/icon/make-icon.ps1 [-Image <image.ps1>]
#
# -Image is image.ps1 of the ukagaka-developer skill. When it is not given, the newest one in the Claude Code
# plugin cache is used. This file is ASCII only so that Windows PowerShell 5.1 reads it correctly.

param(
	[string]$Image = ''
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $root

if ($Image -eq '') {
	$cache = Join-Path $env:USERPROFILE '.claude\plugins\cache\ukagaka-developer'
	$found = Get-ChildItem -Path $cache -Recurse -Filter image.ps1 -ErrorAction SilentlyContinue |
		Where-Object { $_.FullName -like '*skills*ukagaka-developer*scripts*' } |
		Sort-Object LastWriteTime -Descending | Select-Object -First 1
	if (-not $found) { throw 'image.ps1 of ukagaka-developer was not found. Give it with -Image.' }
	$Image = $found.FullName
}

$out = Join-Path $root 'ghost\master\icon'
$work = Join-Path $env:TEMP 'ato5fun-icon'
New-Item -ItemType Directory -Force $out | Out-Null
New-Item -ItemType Directory -Force $work | Out-Null

# The square around the face in the 231x460 surfaces (a tray icon is only 16 to 32 px)
$crop = 'crop 80,38,112,112'
$size = 'resize 64x64 filter=box'

function Invoke-Image([string[]]$ImageArgs) {
	& powershell -NoProfile -ExecutionPolicy Bypass -File $Image @ImageArgs | Out-Null
	if ($LASTEXITCODE -ne 0) { throw "image.ps1 failed: $($ImageArgs -join ' ')" }
}

# awake (still). surface0.png has no nightcap (it is a dressing-up part), so flatten it first
$s0 = Join-Path $work 'surface0.png'
& python (Join-Path $root 'devtools\flatten-surface.py') 0 $s0
if ($LASTEXITCODE -ne 0) { throw 'flatten-surface.py failed (it needs Python 3 with Pillow)' }
Invoke-Image @('edit', $s0, '-Out', (Join-Path $out 'awake.png'), $crop, $size)

# nap (frames: no z, z, zZ, zZz)
$frames = @()
$f0 = Join-Path $work 'nap0.png'
# surface21 is surface0 with a face part (element in surfaces.txt); flatten it into one image first
$s21 = Join-Path $work 'surface21.png'
& python (Join-Path $root 'devtools\flatten-surface.py') 21 $s21
if ($LASTEXITCODE -ne 0) { throw 'flatten-surface.py failed (it needs Python 3 with Pillow)' }
Invoke-Image @('edit', $s21, '-Out', $f0, $crop, $size)
$frames += $f0
foreach ($i in 1..3) {
	# the z parts (64x64) at half size in the upper left corner, over the hair (edged in white to stand out)
	$z = Join-Path $work "z$i.png"
	Invoke-Image @('edit', "shell/master/surface20$i.png", '-Out', $z, 'scale 0.5 filter=box', 'outline 1 color=white')
	$f = Join-Path $work "nap$i.png"
	Invoke-Image @('edit', $f0, '-Out', $f, "paste $z 0,0")
	$frames += $f
}

# --- APNG writer -----------------------------------------------------------

$crcTable = New-Object 'uint32[]' 256
for ($n = 0; $n -lt 256; $n++) {
	[uint32]$c = $n
	for ($k = 0; $k -lt 8; $k++) {
		if ($c -band 1) { $c = [uint32]([uint32]3988292384 -bxor ($c -shr 1)) } else { $c = [uint32]($c -shr 1) }
	}
	$crcTable[$n] = $c
}

function Get-Crc([byte[]]$Bytes) {
	[uint32]$c = [uint32]::MaxValue
	foreach ($b in $Bytes) { $c = [uint32]($crcTable[($c -bxor $b) -band 0xFF] -bxor ($c -shr 8)) }
	return [uint32]($c -bxor [uint32]::MaxValue)
}

function Get-BE32([uint32]$Value) {
	return [byte[]]@((($Value -shr 24) -band 0xFF), (($Value -shr 16) -band 0xFF), (($Value -shr 8) -band 0xFF), ($Value -band 0xFF))
}

function Get-BE16([int]$Value) {
	return [byte[]]@((($Value -shr 8) -band 0xFF), ($Value -band 0xFF))
}

function Write-Chunk([System.IO.Stream]$Stream, [string]$Type, [byte[]]$Data) {
	$typeBytes = [System.Text.Encoding]::ASCII.GetBytes($Type)
	$len = Get-BE32 ([uint32]$Data.Length)
	$Stream.Write($len, 0, 4)
	$body = New-Object byte[] (4 + $Data.Length)
	[Array]::Copy($typeBytes, 0, $body, 0, 4)
	[Array]::Copy($Data, 0, $body, 4, $Data.Length)
	$Stream.Write($body, 0, $body.Length)
	$crc = Get-BE32 (Get-Crc $body)
	$Stream.Write($crc, 0, 4)
}

# Reads a PNG and returns its IHDR data and the IDAT data joined together
function Read-Png([string]$Path) {
	$bytes = [System.IO.File]::ReadAllBytes($Path)
	$pos = 8
	$ihdr = $null
	$idat = New-Object System.IO.MemoryStream
	while ($pos -lt $bytes.Length) {
		$len = ([int]$bytes[$pos] -shl 24) -bor ([int]$bytes[$pos + 1] -shl 16) -bor ([int]$bytes[$pos + 2] -shl 8) -bor [int]$bytes[$pos + 3]
		$type = [System.Text.Encoding]::ASCII.GetString($bytes, $pos + 4, 4)
		$data = New-Object byte[] $len
		[Array]::Copy($bytes, $pos + 8, $data, 0, $len)
		if ($type -eq 'IHDR') { $ihdr = $data }
		elseif ($type -eq 'IDAT') { $idat.Write($data, 0, $len) }
		$pos += 12 + $len
	}
	return @{ IHDR = $ihdr; IDAT = $idat.ToArray() }
}

function Write-Apng([string[]]$Frames, [string]$Path, [int]$DelayMs) {
	$pngs = @($Frames | ForEach-Object { Read-Png $_ })
	$ihdr = $pngs[0].IHDR
	foreach ($p in $pngs) {
		if ([Convert]::ToBase64String($p.IHDR) -ne [Convert]::ToBase64String($ihdr)) { throw 'the frames differ in size or format' }
	}
	$w = ([int]$ihdr[0] -shl 24) -bor ([int]$ihdr[1] -shl 16) -bor ([int]$ihdr[2] -shl 8) -bor [int]$ihdr[3]
	$h = ([int]$ihdr[4] -shl 24) -bor ([int]$ihdr[5] -shl 16) -bor ([int]$ihdr[6] -shl 8) -bor [int]$ihdr[7]
	$fs = [System.IO.File]::Create($Path)
	try {
		$sig = [byte[]]@(0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A)
		$fs.Write($sig, 0, 8)
		Write-Chunk $fs 'IHDR' $ihdr
		# acTL: number of frames, number of plays (0 = forever)
		Write-Chunk $fs 'acTL' ([byte[]]((Get-BE32 ([uint32]$pngs.Count)) + (Get-BE32 0)))
		$seq = 0
		for ($i = 0; $i -lt $pngs.Count; $i++) {
			# fcTL: seq, width, height, x, y, delay_num, delay_den, dispose_op (0 none), blend_op (0 source)
			$fctl = [byte[]]((Get-BE32 $seq) + (Get-BE32 $w) + (Get-BE32 $h) + (Get-BE32 0) + (Get-BE32 0) +
				(Get-BE16 $DelayMs) + (Get-BE16 1000) + [byte[]]@(0, 0))
			Write-Chunk $fs 'fcTL' $fctl
			$seq++
			if ($i -eq 0) {
				Write-Chunk $fs 'IDAT' $pngs[0].IDAT
			}
			else {
				Write-Chunk $fs 'fdAT' ([byte[]]((Get-BE32 $seq) + $pngs[$i].IDAT))
				$seq++
			}
		}
		Write-Chunk $fs 'IEND' ([byte[]]@())
	}
	finally {
		$fs.Close()
	}
}

Write-Apng $frames (Join-Path $out 'nap.png') 900
Remove-Item -Recurse -Force $work
Write-Output "wrote $(Join-Path $out 'awake.png')"
Write-Output "wrote $(Join-Path $out 'nap.png') (APNG, $($frames.Count) frames, 0.9 s each)"
