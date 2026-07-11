param(
    [Parameter(Mandatory=$true)][string]$DocxPath,
    [Parameter(Mandatory=$true)][string]$PdfPath
)
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open($DocxPath, $false, $true)
    # Update TOC and any other fields before export so the PDF reflects
    # real page numbers rather than an empty/stale TOC field.
    $doc.Fields.Update() | Out-Null
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    $doc.SaveAs([ref]$PdfPath, [ref]17)  # wdFormatPDF = 17
    $doc.Close([ref]$false)
    Write-Output "Converted to $PdfPath"
} finally {
    $word.Quit()
}
