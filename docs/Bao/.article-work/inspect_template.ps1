$ErrorActionPreference = 'Stop'
$source = 'D:\Exam\docs\Bao\csnt_format.doc'
$output = 'D:\Exam\docs\Bao\.article-work\template-evidence.json'
$word = $null
$doc = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open($source, $false, $true)

    $paragraphs = @()
    for ($i = 1; $i -le $doc.Paragraphs.Count; $i++) {
        $p = $doc.Paragraphs.Item($i)
        $text = $p.Range.Text -replace "[\r\a]", ''
        if (-not [string]::IsNullOrWhiteSpace($text)) {
            $paragraphs += [pscustomobject]@{
                index = $i
                text = $text.Trim()
                style = [string]$p.Range.Style.NameLocal
                alignment = [int]$p.Alignment
                font = [string]$p.Range.Font.Name
                size = [double]$p.Range.Font.Size
                bold = [int]$p.Range.Font.Bold
                italic = [int]$p.Range.Font.Italic
                spaceBefore = [double]$p.Format.SpaceBefore
                spaceAfter = [double]$p.Format.SpaceAfter
                lineSpacingRule = [int]$p.Format.LineSpacingRule
                leftIndent = [double]$p.Format.LeftIndent
                firstLineIndent = [double]$p.Format.FirstLineIndent
                columns = [int]$p.Range.Sections.Item(1).PageSetup.TextColumns.Count
            }
        }
    }

    $sections = @()
    for ($i = 1; $i -le $doc.Sections.Count; $i++) {
        $s = $doc.Sections.Item($i)
        $sections += [pscustomobject]@{
            index = $i
            pageWidth = [double]$s.PageSetup.PageWidth
            pageHeight = [double]$s.PageSetup.PageHeight
            topMargin = [double]$s.PageSetup.TopMargin
            bottomMargin = [double]$s.PageSetup.BottomMargin
            leftMargin = [double]$s.PageSetup.LeftMargin
            rightMargin = [double]$s.PageSetup.RightMargin
            headerDistance = [double]$s.PageSetup.HeaderDistance
            footerDistance = [double]$s.PageSetup.FooterDistance
            columns = [int]$s.PageSetup.TextColumns.Count
            orientation = [int]$s.PageSetup.Orientation
        }
    }

    $tables = @()
    for ($i = 1; $i -le $doc.Tables.Count; $i++) {
        $t = $doc.Tables.Item($i)
        $tables += [pscustomobject]@{
            index = $i
            rows = [int]$t.Rows.Count
            columns = [int]$t.Columns.Count
            style = [string]$t.Style.NameLocal
            text = (($t.Range.Text -replace "[\r\a]", ' | ').Trim())
        }
    }

    $evidence = [pscustomobject]@{
        source = $source
        pageCount = [int]$doc.ComputeStatistics(2)
        sectionCount = [int]$doc.Sections.Count
        paragraphCount = [int]$doc.Paragraphs.Count
        tableCount = [int]$doc.Tables.Count
        sections = $sections
        paragraphs = $paragraphs
        tables = $tables
    }
    $evidence | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $output -Encoding utf8
}
finally {
    if ($doc -ne $null) { $doc.Close(0) }
    if ($word -ne $null) { $word.Quit() }
    if ($doc -ne $null) { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($doc) }
    if ($word -ne $null) { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($word) }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
