param([string]$Deck, [string]$OutDir, [int]$Width = 1600, [int]$Height = 900, [string]$Only = "")
New-Item -ItemType Directory -Force $OutDir | Out-Null
$app = New-Object -ComObject PowerPoint.Application
try {
    $p = $app.Presentations.Open($Deck, -1, 0, 0)   # ReadOnly, not Untitled, no window
    $want = if ($Only) { $Only.Split(",") | ForEach-Object { [int]$_ } } else { 1..$p.Slides.Count }
    foreach ($i in $want) {
        $f = Join-Path $OutDir ("slide-{0:D2}.png" -f $i)
        $p.Slides.Item($i).Export($f, "PNG", $Width, $Height)
    }
    "exported $($want.Count) of $($p.Slides.Count)"
    $p.Close()
} finally {
    $app.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($app) | Out-Null
}
