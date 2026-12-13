<#
.SYNOPSIS
  PPT/PPTX の各スライドを PNG に書き出す（PowerPoint COM 使用。pip 不要）。
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\export-slides.ps1 -Path projects\x\inputs\a.pptx -OutDir projects\x\work\slides\a
.NOTES
  PDF は Claude Code の Read ツールで直接（ページ画像として）読めるので変換不要。
  既に開いている PowerPoint があっても、それ以外のプレゼンは閉じない。
#>
param(
  [Parameter(Mandatory = $true)][string]$Path,
  [string]$OutDir,
  [int]$Width = 1600,
  [string]$Slides = ""   # 例 "1,3,5-8"。空なら全スライド
)
$ErrorActionPreference = "Stop"
$full = (Resolve-Path $Path).Path
if (-not $OutDir) {
  $OutDir = Join-Path (Split-Path $full) ("_png_" + [IO.Path]::GetFileNameWithoutExtension($full))
}
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$OutDir = (Resolve-Path $OutDir).Path

function Expand-Range([string]$spec, [int]$max) {
  if (-not $spec) { return 1..$max }
  $r = @()
  foreach ($part in $spec.Split(",")) {
    if ($part -match "^(\d+)-(\d+)$") { $r += [int]$Matches[1]..[int]$Matches[2] }
    elseif ($part.Trim()) { $r += [int]$part }
  }
  return $r | Where-Object { $_ -ge 1 -and $_ -le $max }
}

$app = New-Object -ComObject PowerPoint.Application
$pres = $app.Presentations.Open($full, -1, 0, 0)  # ReadOnly, Untitled=false, WithWindow=false
try {
  $ratio = $pres.PageSetup.SlideHeight / $pres.PageSetup.SlideWidth
  $height = [int]($Width * $ratio)
  $n = $pres.Slides.Count
  foreach ($i in (Expand-Range $Slides $n)) {
    $file = Join-Path $OutDir ("p{0:D2}.png" -f $i)
    $pres.Slides.Item($i).Export($file, "PNG", $Width, $height)
    Write-Output $file
  }
}
finally {
  $pres.Close()
  if ($app.Presentations.Count -eq 0) { $app.Quit() }
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($app) | Out-Null
}
