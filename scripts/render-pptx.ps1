<#
.SYNOPSIS
  deck.json → PPTX（PowerPoint COM 版。python-pptx が使えない時用。本物の PowerPoint で作るのでマスター準拠が確実）。
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\render-pptx.ps1 -Deck projects\x\spec\D1_x\deck.json
.NOTES
  - タイトル/サブタイトルはプレースホルダー、フッター/ページ番号は HeadersFooters（マスター設定）で入れる。
  - 本文エリアの内側に図形・表・画像を置く。色はテーマカラー。
  - diagram は SVG を挿入する（render_diagram.py で生成。PowerPoint で「図形に変換」すれば編集可）。
    PyYAML が無い環境では図データを .json で書くこと。
  - 相対パスは deck.json のフォルダ → -Base（既定: カレント）の順で解決。
#>
param(
  [Parameter(Mandatory = $true)][string]$Deck,
  [string]$Base = "."
)
$ErrorActionPreference = "Stop"
$deckPath = (Resolve-Path $Deck).Path
$deckDir = Split-Path $deckPath
$Base = (Resolve-Path $Base).Path
$spec = Get-Content -Raw -Encoding UTF8 $deckPath | ConvertFrom-Json

function Resolve-Rel([string]$p) {
  if ([IO.Path]::IsPathRooted($p)) { return $p }
  $a = Join-Path $deckDir $p; if (Test-Path $a) { return (Resolve-Path $a).Path }
  return (Join-Path $Base $p)
}
$theme = @{ dark1 = 1; light1 = 2; dark2 = 3; light2 = 4; accent1 = 5; accent2 = 6; accent3 = 7; accent4 = 8; accent5 = 9; accent6 = 10 }
function Set-Color($colorFormat, [string]$c) {
  if (-not $c) { return }
  if ($theme.ContainsKey($c.ToLower())) { $colorFormat.ObjectThemeColor = $theme[$c.ToLower()] }
  else { $h = $c.TrimStart("#"); $colorFormat.RGB = [Convert]::ToInt32($h.Substring(4, 2) + $h.Substring(2, 2) + $h.Substring(0, 2), 16) }
}
$TITLE = @(1, 3); $SUB = 4; $FOOT = @(13, 15, 16); $PIC = 18

$app = New-Object -ComObject PowerPoint.Application
if ($spec.template) { $pres = $app.Presentations.Open((Resolve-Rel $spec.template), 0, -1, 0) }  # Untitled = テンプレを複製として開く
else { $pres = $app.Presentations.Add(0) }
try {
  while ($pres.Slides.Count -gt 0) { $pres.Slides.Item(1).Delete() }
  $layouts = @(); foreach ($d in $pres.Designs) { foreach ($l in $d.SlideMaster.CustomLayouts) { $layouts += $l } }
  function Find-Layout($s) {
    if ($null -ne $s.layout_index) { return $layouts[[int]$s.layout_index] }
    if ($s.layout) {
      foreach ($l in $layouts) { if ($l.Name -eq $s.layout) { return $l } }
      foreach ($l in $layouts) { if ($l.Name -like "*$($s.layout)*") { return $l } }
      throw "レイアウト '$($s.layout)' が見つかりません。候補: $(($layouts | ForEach-Object { $_.Name }) -join ', ')"
    }
    return $layouts[[math]::Min(1, $layouts.Count - 1)]
  }
  $sw = $pres.PageSetup.SlideWidth; $sh = $pres.PageSetup.SlideHeight
  $i = 0
  foreach ($s in $spec.slides) {
    $i++
    $slide = $pres.Slides.AddSlide($i, (Find-Layout $s))
    # フッター・ページ番号はマスター設定で（位置はマスター準拠）
    if ($null -ne $spec.footer) { $slide.HeadersFooters.Footer.Visible = -1; $slide.HeadersFooters.Footer.Text = [string]$spec.footer }
    if ($spec.show_slide_number -ne $false) { try { $slide.HeadersFooters.SlideNumber.Visible = -1 } catch {} }
    # 本文エリア
    $content = @(); $titleBottom = $sh * 0.18
    foreach ($ph in $slide.Shapes.Placeholders) {
      $t = [int]$ph.PlaceholderFormat.Type
      if ($TITLE -contains $t -or $t -eq $SUB) { $titleBottom = [math]::Max($titleBottom, $ph.Top + $ph.Height) }
      elseif ($FOOT -notcontains $t) { $content += $ph }
    }
    if ($content.Count) {
      $L = ($content | ForEach-Object { $_.Left } | Measure-Object -Minimum).Minimum
      $T = ($content | ForEach-Object { $_.Top } | Measure-Object -Minimum).Minimum
      $W = ($content | ForEach-Object { $_.Left + $_.Width } | Measure-Object -Maximum).Maximum - $L
      $H = ($content | ForEach-Object { $_.Top + $_.Height } | Measure-Object -Maximum).Maximum - $T
    } else { $L = $sw * 0.05; $T = $titleBottom + $sh * 0.02; $W = $sw * 0.9; $H = $sh * 0.9 - $T }

    $used = @()
    foreach ($ph in $slide.Shapes.Placeholders) {
      $t = [int]$ph.PlaceholderFormat.Type
      if ($TITLE -contains $t -and $null -ne $s.title) { $ph.TextFrame.TextRange.Text = $s.title; $used += $ph.Name }
      elseif ($t -eq $SUB -and $null -ne $s.subtitle) { $ph.TextFrame.TextRange.Text = $s.subtitle; $used += $ph.Name }
    }
    $free = @($content)
    if ($null -ne $s.body -and $free.Count) {
      $ph = $free[0]; $free = @($free | Select-Object -Skip 1)
      $lines = @(); $levels = @()
      foreach ($it in $s.body) {
        if ($it -is [string]) { $lines += $it; $levels += 0 } else { $lines += $it.text; $levels += [int]$it.level }
      }
      $ph.TextFrame.TextRange.Text = ($lines -join "`r")
      for ($k = 1; $k -le $lines.Count; $k++) { $ph.TextFrame.TextRange.Paragraphs($k).IndentLevel = $levels[$k - 1] + 1 }
      $used += $ph.Name
      if ($s.diagram -or $s.shapes -or $s.table -or $s.image) { $T = $ph.Top + $ph.Height; $H = [math]::Max($H - $ph.Height, $H * 0.4) }
    }
    if ($s.image) {
      $img = Resolve-Rel $s.image
      if ($free.Count -and [int]$free[0].PlaceholderFormat.Type -eq $PIC) { $pic = $slide.Shapes.AddPicture($img, 0, -1, $free[0].Left, $free[0].Top, $free[0].Width, $free[0].Height) }
      else {
        $pic = $slide.Shapes.AddPicture($img, 0, -1, $L, $T)
        $pic.LockAspectRatio = -1
        if ($pic.Width / $pic.Height -gt $W / $H) { $pic.Width = $W } else { $pic.Height = $H }
        $pic.Left = $L + ($W - $pic.Width) / 2; $pic.Top = $T + ($H - $pic.Height) / 2
      }
    }
    if ($s.diagram) {
      $src = Resolve-Rel $s.diagram
      $svg = [IO.Path]::ChangeExtension($src, ".svg")
      & python (Join-Path $PSScriptRoot "render_diagram.py") $src -o $svg | Out-Null
      $pic = $slide.Shapes.AddPicture($svg, 0, -1, $L, $T)
      $pic.LockAspectRatio = -1
      if ($pic.Width / $pic.Height -gt $W / $H) { $pic.Width = $W } else { $pic.Height = $H }
      $pic.Left = $L + ($W - $pic.Width) / 2; $pic.Top = $T + ($H - $pic.Height) / 2
      $pic.Name = "diagram:" + [IO.Path]::GetFileNameWithoutExtension($src)
    }
    if ($s.table) {
      $hdr = @($s.table.header); $rows = @($s.table.rows)
      $nr = $rows.Count + $(if ($hdr.Count) { 1 } else { 0 })
      $nc = [math]::Max($hdr.Count, (($rows | ForEach-Object { @($_).Count }) | Measure-Object -Maximum).Maximum)
      $tb = $slide.Shapes.AddTable($nr, $nc, $L, $T, $W, [math]::Min($H, 28 * $nr)).Table
      $r0 = 0
      if ($hdr.Count) { for ($c = 0; $c -lt $hdr.Count; $c++) { $tb.Cell(1, $c + 1).Shape.TextFrame.TextRange.Text = [string]$hdr[$c] }; $r0 = 1 }
      for ($r = 0; $r -lt $rows.Count; $r++) { $row = @($rows[$r]); for ($c = 0; $c -lt $row.Count; $c++) { $tb.Cell($r + $r0 + 1, $c + 1).Shape.TextFrame.TextRange.Text = [string]$row[$c] } }
      $fs = $(if ($s.table.font_size) { $s.table.font_size } else { 12 })
      for ($r = 1; $r -le $nr; $r++) { for ($c = 1; $c -le $nc; $c++) { $tb.Cell($r, $c).Shape.TextFrame.TextRange.Font.Size = $fs } }
    }
    if ($s.shapes) {
      $kind = @{ box = 5; rect = 1; circle = 9; chevron = 52; pentagon = 51 }  # msoAutoShapeType
      foreach ($it in $s.shapes) {
        $typ = $(if ($it.type) { $it.type } else { "box" })
        if ($typ -eq "arrow") {
          $c = $slide.Shapes.AddConnector(1, $L + $it.from[0] * $W, $T + $it.from[1] * $H, $L + $it.to[0] * $W, $T + $it.to[1] * $H)
          $c.Line.EndArrowheadStyle = 2; Set-Color $c.Line.ForeColor $(if ($it.color) { $it.color } else { "dark1" })
          $c.Line.Weight = $(if ($it.width) { $it.width } else { 2 }); continue
        }
        $x = $L + $it.x * $W; $y = $T + $it.y * $H; $w = $it.w * $W; $h = $it.h * $H
        if ($typ -eq "text") {
          $tbx = $slide.Shapes.AddTextbox(1, $x, $y, $w, $h); $tbx.TextFrame.WordWrap = -1
          $tbx.TextFrame.TextRange.Text = $(if ($it.paragraphs) { ($it.paragraphs | ForEach-Object { if ($_ -is [string]) { $_ } else { $_.text } }) -join "`r" } else { $it.text })
          if ($it.size) { $tbx.TextFrame.TextRange.Font.Size = $it.size }
          if ($it.text_color) { Set-Color $tbx.TextFrame.TextRange.Font.Color $it.text_color }
          continue
        }
        $shp = $slide.Shapes.AddShape($(if ($kind.ContainsKey($typ)) { $kind[$typ] } else { 5 }), $x, $y, $w, $h)
        Set-Color $shp.Fill.ForeColor $(if ($it.color) { $it.color } else { "accent1" })
        if ($it.line) { Set-Color $shp.Line.ForeColor $it.line } else { $shp.Line.Visible = 0 }
        $shp.TextFrame.TextRange.Text = [string]$it.text
        $shp.TextFrame.TextRange.Font.Size = $(if ($it.size) { $it.size } else { 14 })
        Set-Color $shp.TextFrame.TextRange.Font.Color $(if ($it.text_color) { $it.text_color } else { "light1" })
      }
    }
    # 使わなかった本文系プレースホルダーを削除
    $toDelete = @()
    foreach ($ph in $slide.Shapes.Placeholders) {
      $t = [int]$ph.PlaceholderFormat.Type
      if ($FOOT -notcontains $t -and $used -notcontains $ph.Name) { $toDelete += $ph }
    }
    foreach ($ph in $toDelete) { $ph.Delete() }
    if ($s.notes) { $slide.NotesPage.Shapes.Placeholders(2).TextFrame.TextRange.Text = $s.notes }
  }
  $out = $(if ([IO.Path]::IsPathRooted($spec.output)) { $spec.output } else { Join-Path $Base $spec.output })
  New-Item -ItemType Directory -Force -Path (Split-Path $out) | Out-Null
  if ((Test-Path $out) -and -not $spec.overwrite) { throw "$out は既に存在します。版番号を上げてください（上書き禁止）。" }
  $pres.SaveAs($out, 24)  # ppSaveAsOpenXMLPresentation
  Write-Output $out
}
finally {
  $pres.Close()
  if ($app.Presentations.Count -eq 0) { $app.Quit() }
}
