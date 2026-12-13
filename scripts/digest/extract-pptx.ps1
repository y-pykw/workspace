<#
.SYNOPSIS
  PPTX からテキストと図形構造を JSON 抽出（PowerPoint COM 版。extract_pptx.py が使えない時用）。
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\extract-pptx.ps1 -Path projects\x\inputs\a.pptx -Out projects\x\work\a.json
.NOTES
  位置はポイント(pt)単位。コネクタは接続先の図形名を出す（アーキ図の関係復元用）。
#>
param(
  [Parameter(Mandatory = $true)][string]$Path,
  [string]$Out
)
$ErrorActionPreference = "Stop"
$full = (Resolve-Path $Path).Path

$phNames = @{ 1 = "TITLE"; 2 = "BODY"; 3 = "CENTER_TITLE"; 4 = "SUBTITLE"; 7 = "OBJECT"; 8 = "CHART";
  12 = "TABLE"; 13 = "SLIDE_NUMBER"; 15 = "FOOTER"; 16 = "DATE"; 18 = "PICTURE" }

function Get-ShapeInfo($sh) {
  $d = [ordered]@{
    name = $sh.Name; type = [int]$sh.Type
    pos  = @([math]::Round($sh.Left, 1), [math]::Round($sh.Top, 1), [math]::Round($sh.Width, 1), [math]::Round($sh.Height, 1))
  }
  if ($sh.Type -eq 14) {
    $t = [int]$sh.PlaceholderFormat.Type
    $d.placeholder = if ($phNames.ContainsKey($t)) { $phNames[$t] } else { "$t" }
  }
  if ($sh.HasTextFrame -and $sh.TextFrame.HasText) {
    $paras = @()
    $tr = $sh.TextFrame.TextRange
    for ($i = 1; $i -le $tr.Paragraphs().Count; $i++) {
      $p = $tr.Paragraphs($i)
      $txt = $p.Text.Trim()
      if ($txt) { $paras += [ordered]@{ level = $p.IndentLevel - 1; text = $txt } }
    }
    if ($paras.Count) { $d.paragraphs = $paras }
  }
  if ($sh.HasTable) {
    $rows = @()
    $tb = $sh.Table
    for ($r = 1; $r -le $tb.Rows.Count; $r++) {
      $row = @()
      for ($c = 1; $c -le $tb.Columns.Count; $c++) { $row += $tb.Cell($r, $c).Shape.TextFrame.TextRange.Text }
      $rows += , $row
    }
    $d.table = $rows
  }
  if ($sh.Connector) {
    $cf = $sh.ConnectorFormat
    $d.connects = [ordered]@{
      from = $(if ($cf.BeginConnected) { $cf.BeginConnectedShape.Name } else { $null })
      to   = $(if ($cf.EndConnected) { $cf.EndConnectedShape.Name } else { $null })
    }
  }
  if ($sh.Type -eq 6) {
    $kids = @()
    foreach ($k in $sh.GroupItems) { $kids += Get-ShapeInfo $k }
    $d.children = $kids
  }
  return $d
}

$app = New-Object -ComObject PowerPoint.Application
$pres = $app.Presentations.Open($full, -1, 0, 0)
try {
  $slides = @()
  foreach ($s in $pres.Slides) {
    $shapes = @()
    foreach ($sh in $s.Shapes) { $shapes += Get-ShapeInfo $sh }
    $notes = ""
    try { $notes = $s.NotesPage.Shapes.Placeholders(2).TextFrame.TextRange.Text } catch {}
    $slides += [ordered]@{ index = $s.SlideIndex; layout = $s.CustomLayout.Name; shapes = $shapes; notes = $notes }
  }
  $result = [ordered]@{
    file = [IO.Path]::GetFileName($full)
    slide_size_pt = @($pres.PageSetup.SlideWidth, $pres.PageSetup.SlideHeight)
    slides = $slides
  }
  $json = $result | ConvertTo-Json -Depth 20
  if ($Out) { [IO.File]::WriteAllText((Join-Path (Get-Location) $Out), $json, (New-Object Text.UTF8Encoding $false)); Write-Output $Out }
  else { Write-Output $json }
}
finally {
  $pres.Close()
  if ($app.Presentations.Count -eq 0) { $app.Quit() }
}
