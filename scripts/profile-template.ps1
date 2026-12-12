<#
.SYNOPSIS
  テンプレ(.pptx/.potx)を解析して <名前>.layout-catalog.json を作る（PowerPoint COM 版）。
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\profile-template.ps1 -Path _shared\templates\corp.potx
.NOTES
  位置はインチ単位（python 版と揃える）。usage/notes 欄は空。Claude がレイアウト画像を見て埋める。
  レイアウト見本画像も -PreviewDir を指定すると書き出す（各レイアウトで仮スライドを作って Export）。
#>
param(
  [Parameter(Mandatory = $true)][string]$Path,
  [string]$Out,
  [string]$PreviewDir
)
$ErrorActionPreference = "Stop"
$full = (Resolve-Path $Path).Path
if (-not $Out) { $Out = Join-Path (Split-Path $full) ([IO.Path]::GetFileNameWithoutExtension($full) + ".layout-catalog.json") }

$phNames = @{ 1 = "TITLE"; 2 = "BODY"; 3 = "CENTER_TITLE"; 4 = "SUBTITLE"; 7 = "OBJECT"; 8 = "CHART";
  12 = "TABLE"; 13 = "SLIDE_NUMBER"; 15 = "FOOTER"; 16 = "DATE"; 18 = "PICTURE" }
$fixed = @(1, 3, 4, 13, 15, 16)
function In($pt) { return [math]::Round($pt / 72, 2) }

$app = New-Object -ComObject PowerPoint.Application
$pres = $app.Presentations.Open($full, -1, -1, 0)  # ReadOnly, Untitled (potx も開ける)
try {
  $sw = $pres.PageSetup.SlideWidth; $shh = $pres.PageSetup.SlideHeight
  $layouts = @()
  $mi = 0
  foreach ($m in $pres.Designs) {
    $li = 0
    foreach ($lay in $m.SlideMaster.CustomLayouts) {
      $phs = @(); $content = @(); $titles = @(); $footers = @()
      foreach ($sh in $lay.Shapes) {
        if ($sh.Type -ne 14) { continue }
        $t = [int]$sh.PlaceholderFormat.Type
        $phs += [ordered]@{ type = $(if ($phNames.ContainsKey($t)) { $phNames[$t] } else { "$t" }); name = $sh.Name
          pos = @((In $sh.Left), (In $sh.Top), (In $sh.Width), (In $sh.Height)) }
        if ($fixed -notcontains $t) { $content += $sh }
        elseif (@(1, 3, 4) -contains $t) { $titles += $sh }
        else { $footers += $sh }
      }
      if ($content.Count) {
        $l = ($content | ForEach-Object { $_.Left } | Measure-Object -Minimum).Minimum
        $tp = ($content | ForEach-Object { $_.Top } | Measure-Object -Minimum).Minimum
        $r = ($content | ForEach-Object { $_.Left + $_.Width } | Measure-Object -Maximum).Maximum
        $b = ($content | ForEach-Object { $_.Top + $_.Height } | Measure-Object -Maximum).Maximum
        $src = "content placeholders"
      } else {
        $l = $sw * 0.05; $r = $sw * 0.95
        $tp = $(if ($titles.Count) { ($titles | ForEach-Object { $_.Top + $_.Height } | Measure-Object -Maximum).Maximum } else { $shh * 0.18 }) + $shh * 0.02
        $b = $(if ($footers.Count) { ($footers | ForEach-Object { $_.Top } | Measure-Object -Minimum).Minimum } else { $shh * 0.92 }) - $shh * 0.02
        $src = "between title and footer"
      }
      $layouts += [ordered]@{ master = $mi; index = $li; name = $lay.Name; placeholders = $phs
        body_area = [ordered]@{ left = (In $l); top = (In $tp); width = (In ($r - $l)); height = (In ($b - $tp)); source = $src }
        usage = ""; notes = "" }
      if ($PreviewDir) {
        New-Item -ItemType Directory -Force -Path $PreviewDir | Out-Null
        $tmp = $pres.Slides.AddSlide($pres.Slides.Count + 1, $lay)
        $tmp.Export((Join-Path (Resolve-Path $PreviewDir) ("m{0}_l{1:D2}.png" -f $mi, $li)), "PNG", 1280, [int](1280 * $shh / $sw))
        $tmp.Delete()
      }
      $li++
    }
    $mi++
  }
  $theme = $pres.SlideMaster.Theme
  $colors = [ordered]@{}
  $names = @("dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink")
  for ($i = 1; $i -le 12; $i++) {
    $bgr = $theme.ThemeColorScheme.Colors($i).RGB
    $colors[$names[$i - 1]] = "{0:X2}{1:X2}{2:X2}" -f ($bgr -band 0xFF), (($bgr -shr 8) -band 0xFF), (($bgr -shr 16) -band 0xFF)
  }
  $fonts = [ordered]@{
    majorFont = [ordered]@{ latin = $theme.ThemeFontScheme.MajorFont.Item(1).Name; ea = $theme.ThemeFontScheme.MajorFont.Item(2).Name }
    minorFont = [ordered]@{ latin = $theme.ThemeFontScheme.MinorFont.Item(1).Name; ea = $theme.ThemeFontScheme.MinorFont.Item(2).Name }
  }
  $result = [ordered]@{ template = [IO.Path]::GetFileName($full); slide_size_in = @((In $sw), (In $shh))
    existing_slides = $pres.Slides.Count; theme = [ordered]@{ colors = $colors; fonts = $fonts }; layouts = $layouts }
  [IO.File]::WriteAllText($Out, ($result | ConvertTo-Json -Depth 20), (New-Object Text.UTF8Encoding $false))
  Write-Output $Out
}
finally {
  $pres.Close()
  if ($app.Presentations.Count -eq 0) { $app.Quit() }
}
