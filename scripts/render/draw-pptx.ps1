<#
.SYNOPSIS
  描画リスト(draw.json) → PPTX（PowerPoint COM バックエンド。判断はせず書き写すだけ）。
  python 版 draw_pptx.py と同じ draw.json を同じ見た目で描く。python-pptx が使えない会社PC用。
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\render\draw-pptx.ps1 -Draw projects\x\build\D1\draw.json
#>
param([Parameter(Mandatory = $true)][string]$Draw)
$ErrorActionPreference = "Stop"
$d = Get-Content -Raw -Encoding UTF8 (Resolve-Path $Draw).Path | ConvertFrom-Json

# --- 定数 -------------------------------------------------------------
$theme = @{ dark1 = 13; light1 = 14; dark2 = 15; light2 = 16; accent1 = 5; accent2 = 6; accent3 = 7; accent4 = 8; accent5 = 9; accent6 = 10 }
# MsoThemeColorIndex: Text1=13, Background1=14, Text2=15, Background2=16, Accent1..6=5..10
$autoShape = @{ rect = 1; round = 5; oval = 9; chevron = 52; pentagon = 51 }
$TITLE = @(1, 3); $SUBTITLE = 4; $FOOTER = 15; $SLDNUM = 13; $DATE = 16; $BODYT = @(2, 7)

function Set-Color($cf, $c) {
  if ($null -eq $c) { return }
  if ($c -is [string]) {
    $h = $c.TrimStart("#"); $cf.RGB = [Convert]::ToInt32($h.Substring(4, 2) + $h.Substring(2, 2) + $h.Substring(0, 2), 16); return
  }
  $cf.ObjectThemeColor = $theme[$c.theme]
  if ($c.b -ne 0) { $cf.Brightness = [double]$c.b }
}

function Set-Text($shape, $t) {
  $tf = $shape.TextFrame
  $tf.WordWrap = -1
  $tf.AutoSize = 0
  $ins = $t.inset
  $tf.MarginLeft = $ins[0]; $tf.MarginTop = $ins[1]; $tf.MarginRight = $ins[2]; $tf.MarginBottom = $ins[3]
  $tf.VerticalAnchor = @{ t = 1; m = 3; b = 4 }[$t.anchor]
  $tr = $tf.TextRange
  $tr.Text = ""
  $n = @($t.paras).Count
  for ($i = 0; $i -lt $n; $i++) {
    $p = $t.paras[$i]
    $runs = @($p.runs)
    for ($ri = 0; $ri -lt $runs.Count; $ri++) {
      $r = $runs[$ri]
      $txt = [string]$r.t
      if ($p.bullet -and $ri -eq 0) { $txt = "• " + $txt }
      $rg = $tr.InsertAfter($txt)
      $rg.Font.Size = [double]$r.size
      $rg.Font.Bold = $(if ($r.bold) { -1 } else { 0 })
      Set-Color $rg.Font.Color $r.color
    }
    if ($i -lt $n - 1) { [void]$tr.InsertAfter("`r") }
  }
  $al = @{ l = 1; c = 2; r = 3 }
  for ($i = 0; $i -lt $n; $i++) {
    $pp = $tr.Paragraphs($i + 1)
    $a = $t.paras[$i].align; if (-not $a) { $a = $t.align }
    $pp.ParagraphFormat.Alignment = $al[$a]
    if ($t.paras[$i].space_before) { $pp.ParagraphFormat.LineRuleBefore = 0; $pp.ParagraphFormat.SpaceBefore = [double]$t.paras[$i].space_before }
  }
}

function Add-Item($slide, $it, $named) {
  switch ($it.k) {
    { $_ -in "shape", "text" } {
      if ($it.k -eq "text") { $s = $slide.Shapes.AddTextbox(1, $it.x, $it.y, $it.w, $it.h) }
      else {
        $s = $slide.Shapes.AddShape($autoShape[$it.shape], $it.x, $it.y, $it.w, $it.h)
        $s.Shadow.Visible = 0
        if ($it.shape -eq "round") { $s.Adjustments.Item(1) = [double]$it.radius }
        if ($it.grad) { $s.Fill.Visible = -1; $s.Fill.TwoColorGradient(1, 1); Set-Color $s.Fill.ForeColor $it.grad.from; Set-Color $s.Fill.BackColor $it.grad.to }
        elseif ($it.fill) { $s.Fill.Visible = -1; $s.Fill.Solid(); Set-Color $s.Fill.ForeColor $it.fill } else { $s.Fill.Visible = 0 }
        if ($it.line) { $s.Line.Visible = -1; Set-Color $s.Line.ForeColor $it.line; $s.Line.Weight = [double]$it.lw; if ($it.dash) { $s.Line.DashStyle = 4 } }
        else { $s.Line.Visible = 0 }
      }
      if ($it.text) { Set-Text $s $it.text }
      if ($it.name) { $s.Name = $it.name; $named[$it.name] = $s }
    }
    "image" {
      if ($it.path -and (Test-Path $it.path)) {
        $pic = $slide.Shapes.AddPicture($it.path, 0, -1, $it.x, $it.y, -1, -1)
        $pic.LockAspectRatio = -1
        $sc = [Math]::Min($it.w / $pic.Width, $it.h / $pic.Height)
        $pic.Width = $pic.Width * $sc
        $pic.Left = $it.x + ($it.w - $pic.Width) / 2; $pic.Top = $it.y + ($it.h - $pic.Height) / 2
        $pic.Name = $it.name
      }
    }
    "line" {
      $c = $slide.Shapes.AddConnector(1, $it.x1, $it.y1, $it.x2, $it.y2)
      Set-Color $c.Line.ForeColor $it.color; $c.Line.Weight = [double]$it.lw
      if ($it.arrow) { $c.Line.EndArrowheadStyle = 2 }
    }
    "connector" {
      $a = $named[$it.from]; $b = $named[$it.to]
      $kind = $(if ($it.type -eq "elbow") { 2 } else { 1 })
      $c = $slide.Shapes.AddConnector($kind, 0, 0, 10, 10)
      $c.ConnectorFormat.BeginConnect($a, [int]$it.from_idx + 1)
      $c.ConnectorFormat.EndConnect($b, [int]$it.to_idx + 1)
      Set-Color $c.Line.ForeColor $it.color; $c.Line.Weight = [double]$it.lw
      if ($it.arrow) { $c.Line.EndArrowheadStyle = 2 }
      $c.Name = $it.name
    }
    "table" {
      $rows = @($it.rows); $nr = $rows.Count; $nc = @($it.col_w).Count
      $total = ($it.row_h | Measure-Object -Sum).Sum
      $gf = $slide.Shapes.AddTable($nr, $nc, $it.x, $it.y, $it.w, $total)
      $tb = $gf.Table
      $tb.ApplyStyle("{2D5ABB26-0587-4C30-8999-92F81FD0307C}", $false)  # No Style, No Grid
      for ($j = 1; $j -le $nc; $j++) { $tb.Columns($j).Width = $it.w * $it.col_w[$j - 1] }
      for ($i = 1; $i -le $nr; $i++) {
        $tb.Rows($i).Height = $it.row_h[$i - 1]
        $head = $it.header -and $i -eq 1
        for ($j = 1; $j -le $nc; $j++) {
          $cell = $tb.Cell($i, $j).Shape
          $cell.Fill.Visible = -1; $cell.Fill.Solid()
          if ($head) { Set-Color $cell.Fill.ForeColor $it.head_fill }
          elseif ($i % 2 -eq 1) { Set-Color $cell.Fill.ForeColor $it.band_fill }
          else { Set-Color $cell.Fill.ForeColor $it.fill }
          $cell.TextFrame.MarginLeft = 10; $cell.TextFrame.MarginRight = 10; $cell.TextFrame.VerticalAnchor = 3
          $row = @($rows[$i - 1])
          $cell.TextFrame.TextRange.Text = $(if ($j -le $row.Count) { [string]$row[$j - 1] } else { "" })
          $cell.TextFrame.TextRange.Font.Size = [double]$it.size
          $cell.TextFrame.TextRange.Font.Bold = $(if ($head -or $j -eq 1) { -1 } else { 0 })
          Set-Color $cell.TextFrame.TextRange.Font.Color $(if ($head) { $it.head_text } else { $it.text })
        }
      }
      $gf.Name = $it.name
    }
  }
}

# --- 本体 -------------------------------------------------------------
$app = New-Object -ComObject PowerPoint.Application
$pres = $app.Presentations.Open($d.template, 0, -1, 0)   # テンプレを複製(Untitled)として開く
try {
  while ($pres.Slides.Count -gt 0) { $pres.Slides.Item(1).Delete() }
  $layouts = @{}
  foreach ($dz in $pres.Designs) { foreach ($l in $dz.SlideMaster.CustomLayouts) { $layouts[$l.Name] = $l } }
  $i = 0
  foreach ($s in $d.slides) {
    $i++
    $slide = $pres.Slides.AddSlide($i, $layouts[$s.layout])
    if ($null -ne $d.footer) { $slide.HeadersFooters.Footer.Visible = -1; $slide.HeadersFooters.Footer.Text = [string]$d.footer }
    try { $slide.HeadersFooters.SlideNumber.Visible = -1 } catch {}
    try { $slide.HeadersFooters.DateAndTime.Visible = $(if ($d.show_date) { -1 } else { 0 }) } catch {}
    $keep = @()
    foreach ($ph in @($slide.Shapes.Placeholders)) {
      $t = [int]$ph.PlaceholderFormat.Type
      if ([int]$ph.PlaceholderFormat.Type -eq 2 -and $ph.Name -like "*Placeholder*" -and $ph.Left -lt 200 -and $ph.Top -lt 100 -and $ph.Height -lt 40) { if ($s.ph.eyebrow) { $ph.TextFrame.TextRange.Text = [string]$s.ph.eyebrow; $keep += $ph.Name } }
      elseif ($TITLE -contains $t -and $s.ph.title) { $ph.TextFrame.TextRange.Text = ([string]$s.ph.title -replace '\*\*',''); $keep += $ph.Name }
      elseif ($t -eq $SUBTITLE -and $s.ph.subtitle) { $ph.TextFrame.TextRange.Text = $s.ph.subtitle; $keep += $ph.Name }
      elseif ($t -in @($FOOTER, $SLDNUM, $DATE)) { $keep += $ph.Name }
      elseif ($s.ph.body -and ($BODYT -contains $t) -and -not ($keep -contains "__body")) {
        $bx = $s.ph.body_box
        $ph.Left = $bx[0]; $ph.Top = $bx[1]; $ph.Width = $bx[2]; $ph.Height = $bx[3]
        $lines = @(); $lv = @()
        foreach ($b in $s.ph.body) { if ($b -is [string]) { $lines += ($b -replace '\*\*',''); $lv += 0 } else { $lines += ([string]$b.text -replace '\*\*',''); $lv += [int]$b.level } }
        $ph.TextFrame.TextRange.Text = ($lines -join "`r")
        for ($k = 1; $k -le $lines.Count; $k++) {
          $pp = $ph.TextFrame.TextRange.Paragraphs($k); $pp.IndentLevel = $lv[$k - 1] + 1
          if ($k -gt 1) { $pp.ParagraphFormat.LineRuleBefore = 0; $pp.ParagraphFormat.SpaceBefore = 10 }
        }
        $keep += $ph.Name; $keep += "__body"
      }
    }
    foreach ($ph in @($slide.Shapes.Placeholders)) { if ($keep -notcontains $ph.Name) { $ph.Delete() } }
    $named = @{}
    foreach ($it in $s.items) { Add-Item $slide $it $named }
    if ($s.animate -eq "rise") {
      foreach ($sh in @($slide.Shapes)) {
        if ($sh.Type -ne 14) {  # 14 = placeholder は除外
          $e = $slide.TimeLine.MainSequence.AddEffect($sh, 10, 0, 3)   # msoAnimEffectFade, after previous
          $e2 = $slide.TimeLine.MainSequence.AddEffect($sh, 42, 0, 2)  # msoAnimEffectAscend(上昇) と同時
        }
      }
    }
    if ($s.notes) { $slide.NotesPage.Shapes.Placeholders(2).TextFrame.TextRange.Text = $s.notes }
  }
  New-Item -ItemType Directory -Force -Path (Split-Path $d.output) | Out-Null
  $pres.SaveAs($d.output, 24)
  Write-Output $d.output
}
finally {
  $pres.Close()
  if ($app.Presentations.Count -eq 0) { $app.Quit() }
}
