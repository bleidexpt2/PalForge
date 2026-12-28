# Gera a arte original do PalForge em assets/ (banner, logo e ícone).
# Uso, na raiz do projeto: powershell -File arte/gerar_arte.ps1
Add-Type -AssemblyName System.Drawing
$ErrorActionPreference = 'Stop'
$out = Join-Path (Split-Path $PSScriptRoot -Parent) 'assets'
New-Item -ItemType Directory -Force $out | Out-Null

function Cor($hex, $a = 255) { [Drawing.Color]::FromArgb($a, [Drawing.ColorTranslator]::FromHtml($hex)) }
function Pincel($hex, $a = 255) { New-Object Drawing.SolidBrush (Cor $hex $a) }
function P($x, $y) { New-Object Drawing.PointF([single]$x, [single]$y) }
function Tela($w, $h) {
    $b = New-Object Drawing.Bitmap($w, $h, [Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [Drawing.Graphics]::FromImage($b); $g.SmoothingMode = 'AntiAlias'
    return $b, $g
}
function Brilho($g, $x, $y, $r, $hex, $a) {
    $path = New-Object Drawing.Drawing2D.GraphicsPath; $path.AddEllipse([single]($x - $r), [single]($y - $r), [single](2 * $r), [single](2 * $r))
    $b = New-Object Drawing.Drawing2D.PathGradientBrush $path
    $b.CenterColor = Cor $hex $a; $b.SurroundColors = @(Cor $hex 0); $g.FillPath($b, $path)
}
function Colinas($g, $W, $H, $base, $amp, $passo, $fase, $hex) {
    $pts = @(P -100 ($H + 80))
    for ($x = -100; $x -le $W + 100; $x += $passo) {
        $pts += P $x ($base - $amp * ([Math]::Sin($x / 210 + $fase) * 0.6 + [Math]::Sin($x / 83 + $fase * 2) * 0.4))
    }
    $pts += P ($W + 100) ($H + 80)
    $g.FillClosedCurve((Pincel $hex), [Drawing.PointF[]]$pts, 'Winding', 0.3)
}
function Pinheiro($g, $x, $y, $h, $hex) {
    foreach ($i in 0..2) {
        $w = $h * (0.26 + 0.1 * $i); $t = $y - $h + $h * 0.24 * $i
        $g.FillPolygon((Pincel $hex), [Drawing.PointF[]]@((P $x $t), (P ($x - $w) ($t + $h * 0.46)), (P ($x + $w) ($t + $h * 0.46))))
    }
    $g.FillRectangle((Pincel '#3b2f2a'), [single]($x - $h * 0.05), [single]($y - $h * 0.08), [single]($h * 0.1), [single]($h * 0.12))
}
# Esfera da forja: metade ciano, metade grafite, com um martelo no centro.
function Esfera($g, $x, $y, $r) {
    Brilho $g $x $y ($r * 1.7) '#58d8ff' 110
    $rect = New-Object Drawing.RectangleF([single]($x - $r), [single]($y - $r), [single](2 * $r), [single](2 * $r))
    $cima = New-Object Drawing.Drawing2D.LinearGradientBrush($rect, (Cor '#8cecff'), (Cor '#1487b8'), 60)
    $baixo = New-Object Drawing.Drawing2D.LinearGradientBrush($rect, (Cor '#2d4b5e'), (Cor '#10222e'), 60)
    $g.FillEllipse($baixo, $rect); $g.FillPie($cima, $rect.X, $rect.Y, $rect.Width, $rect.Height, 170, 180)
    $g.DrawArc((New-Object Drawing.Pen((Cor '#ffc53d'), [single]($r * 0.13))), [single]($x - $r * 0.98), [single]($y - $r * 0.28), [single]($r * 1.96), [single]($r * 0.56), 12, 156)
    $g.DrawEllipse((New-Object Drawing.Pen((Cor '#e8fbff' 210), [single]($r * 0.06))), $rect)
    $e = $g.Save(); $g.TranslateTransform([single]$x, [single]$y); $g.RotateTransform(-35)
    $g.FillRectangle((Pincel '#ffe3a1'), [single](-$r * 0.09), [single](-$r * 0.3), [single]($r * 0.18), [single]($r * 0.9))
    $g.FillRectangle((Pincel '#ffffff'), [single](-$r * 0.42), [single](-$r * 0.55), [single]($r * 0.84), [single]($r * 0.36))
    $g.Restore($e)
    $g.FillEllipse((Pincel '#ffffff' 120), [single]($x - $r * 0.68), [single]($y - $r * 0.72), [single]($r * 0.3), [single]($r * 0.2))
}

# ---------- Banner ----------
# Uma imagem por escala do Windows (100%, 125%, 150%, 200%).
$W = 2600; $H = 340
foreach ($escala in 100, 125, 150, 200) {
$k = 0.6 * $escala / 100
$bmp, $g = Tela ([int]($W * $k)) ([int]($H * $k))
$g.PixelOffsetMode = 'HighQuality'; $g.ScaleTransform([single]$k, [single]$k)
$ceu = New-Object Drawing.Drawing2D.LinearGradientBrush((P 0 0), (P 0 $H), (Cor '#0e2c44'), (Cor '#ffd58a'))
$mix = New-Object Drawing.Drawing2D.ColorBlend 4
$mix.Colors = @((Cor '#0e2c44'), (Cor '#1c6a8e'), (Cor '#63bcc4'), (Cor '#ffd58a')); $mix.Positions = [single[]](0, 0.38, 0.62, 1)
$ceu.InterpolationColors = $mix; $g.FillRectangle($ceu, -5, -5, $W + 10, $H + 10)

$rnd = New-Object Random 7
1..110 | ForEach-Object { $s = 1 + $rnd.NextDouble() * 2; $g.FillEllipse((Pincel '#ffffff' ($rnd.Next(60, 190))), [single]$rnd.Next(1200, $W), [single]$rnd.Next(0, 130), [single]$s, [single]$s) }
Brilho $g 2290 230 330 '#fff0c0' 190

# Árvore gigante no horizonte
$tr = '#2b7f93'
$g.FillPolygon((Pincel $tr), [Drawing.PointF[]]@((P 2262 300), (P 2280 150), (P 2250 95), (P 2292 125), (P 2330 90), (P 2304 150), (P 2324 300)))
foreach ($e in @(@(2180, 62, 130, 62), @(2230, 28, 140, 74), @(2300, 48, 130, 66), @(2215, 84, 90, 44), @(2310, 88, 85, 42))) {
    $g.FillEllipse((Pincel '#379fae'), [single]$e[0], [single]$e[1], [single]$e[2], [single]$e[3])
    $g.FillEllipse((Pincel '#7fe3dc' 120), [single]($e[0] + 14), [single]($e[1] + 5), [single]($e[2] * 0.6), [single]($e[3] * 0.4))
}
Brilho $g 2292 90 150 '#a8fff2' 70

# Ilhas flutuantes
foreach ($i in @(@(1900, 105, 1.0), @(2480, 120, 0.8), @(1700, 160, 0.55))) {
    $x, $y, $s = $i
    $g.FillPolygon((Pincel '#5a6f7d'), [Drawing.PointF[]]@((P ($x - 70 * $s) $y), (P ($x + 70 * $s) $y), (P ($x + 28 * $s) ($y + 42 * $s)), (P ($x + 4 * $s) ($y + 72 * $s)), (P ($x - 30 * $s) ($y + 38 * $s))))
    $g.FillEllipse((Pincel '#69c07a'), [single]($x - 74 * $s), [single]($y - 13 * $s), [single](148 * $s), [single](26 * $s))
    Pinheiro $g ($x - 22 * $s) ($y - 2) (46 * $s) '#2f8460'
    Pinheiro $g ($x + 14 * $s) ($y - 2) (60 * $s) '#39966b'
}

Colinas $g $W $H 238 30 40 1.1 '#4b9da6'
Colinas $g $W $H 268 24 40 3.0 '#3c8f7e'
Colinas $g $W $H 296 18 40 5.2 '#2c7658'
foreach ($x in 1560, 1610, 1790, 1985, 2030, 2140, 2400, 2450, 2560) { Pinheiro $g $x (308 + ($x % 7)) (52 + ($x % 23)) '#1d5a47' }
Colinas $g $W $H 326 9 40 0.4 '#184a3c'
Esfera $g 2080 212 34

# Escurece a esquerda para o texto
$fade = New-Object Drawing.Drawing2D.LinearGradientBrush((P 1350 0), (P 2150 0), (Cor '#0a1822'), (Cor '#0a1822' 0))
$g.SmoothingMode = 'None'
$g.FillRectangle((Pincel '#0a1822'), -5, -5, 1360, $H + 10); $g.FillRectangle($fade, 1355, -5, 793, $H + 10)
$base = New-Object Drawing.Drawing2D.LinearGradientBrush((P 0 279), (P 0 $H), (Cor '#0a1822' 0), (Cor '#0a1822' 235))
$g.FillRectangle($base, -5, 280, $W + 10, 70)
$bmp.Save((Join-Path $out "banner_$escala.png")); $g.Dispose(); $bmp.Dispose()
}

# ---------- Logo e ícone ----------
$bmp, $g = Tela 64 64; Esfera $g 32 32 24; $bmp.Save((Join-Path $out 'logo.png')); $g.Dispose(); $bmp.Dispose()

$ms = New-Object IO.MemoryStream; $bw = New-Object IO.BinaryWriter $ms
$tams = 16, 32, 48, 256; $imgs = @()
foreach ($t in $tams) {
    $bmp, $g = Tela $t $t; Esfera $g ($t / 2) ($t / 2) ($t * 0.44); $g.Dispose()
    $m = New-Object IO.MemoryStream; $w2 = New-Object IO.BinaryWriter $m
    $w2.Write([int]40); $w2.Write([int]$t); $w2.Write([int](2 * $t)); $w2.Write([int16]1); $w2.Write([int16]32)
    1..6 | ForEach-Object { $w2.Write([int]0) }
    $d = $bmp.LockBits((New-Object Drawing.Rectangle(0, 0, $t, $t)), 'ReadOnly', 'Format32bppArgb')
    $linha = New-Object byte[] ($t * 4)
    for ($y = $t - 1; $y -ge 0; $y--) { [Runtime.InteropServices.Marshal]::Copy([IntPtr]($d.Scan0.ToInt64() + $y * $d.Stride), $linha, 0, $linha.Length); $w2.Write($linha) }
    $bmp.UnlockBits($d); $bmp.Dispose()
    $w2.Write((New-Object byte[] ([Math]::Ceiling($t / 32) * 4 * $t)))
    $imgs += , $m.ToArray()
}
$bw.Write([int16]0); $bw.Write([int16]1); $bw.Write([int16]$tams.Count); $pos = 6 + 16 * $tams.Count
for ($i = 0; $i -lt $tams.Count; $i++) {
    $lado = [byte]($tams[$i] % 256); $bw.Write($lado); $bw.Write($lado); $bw.Write([int16]0); $bw.Write([int16]1); $bw.Write([int16]32)
    $bw.Write([int]$imgs[$i].Length); $bw.Write([int]$pos); $pos += $imgs[$i].Length
}
foreach ($i in $imgs) { $bw.Write([byte[]]$i) }
[IO.File]::WriteAllBytes((Join-Path $out 'palforge.ico'), $ms.ToArray())
