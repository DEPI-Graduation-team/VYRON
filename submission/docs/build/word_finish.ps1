# Opens a .docx in Word, updates the table of contents and all fields, saves it, and exports a PDF preview.
# Usage: powershell -File word_finish.ps1 <docx> <pdf>
param([string]$Docx, [string]$Pdf)
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Docx)
    foreach ($t in $doc.TablesOfContents) { $t.Update() }
    $doc.Fields.Update() | Out-Null
    foreach ($s in $doc.Sections) { foreach ($f in $s.Footers) { $f.Range.Fields.Update() | Out-Null } }
    $doc.Save()
    if ($Pdf) { $doc.SaveAs([ref]$Pdf, [ref]17) }
    "pages: " + $doc.ComputeStatistics(2)
    $doc.Close([ref]0)
} finally { $word.Quit() }
