$ErrorActionPreference = 'Stop'
$docx = 'D:\Exam\docs\Bao\RAG_MCQ_Vietnamese_Educational_Materials_Draft.docx'
$extract = 'D:\Exam\docs\Bao\.article-work\preview-package'
$html = 'D:\Exam\docs\Bao\.article-work\preview.html'
if (Test-Path -LiteralPath $extract) { Remove-Item -LiteralPath $extract -Recurse -Force }
New-Item -ItemType Directory -Path $extract -Force | Out-Null
Add-Type -AssemblyName System.IO.Compression.FileSystem
[IO.Compression.ZipFile]::ExtractToDirectory($docx, $extract)

[xml]$xml = Get-Content -Raw -Encoding utf8 -LiteralPath "$extract\word\document.xml"
$ns = New-Object Xml.XmlNamespaceManager($xml.NameTable)
$ns.AddNamespace('w', 'http://schemas.openxmlformats.org/wordprocessingml/2006/main')

function Encode([string]$value) { return [Net.WebUtility]::HtmlEncode($value) }
function ParagraphHtml($node) {
    $text = (($node.SelectNodes('.//w:t', $ns) | ForEach-Object { $_.'#text' }) -join '')
    if ([string]::IsNullOrWhiteSpace($text)) { return '' }
    $styleNode = $node.SelectSingleNode('./w:pPr/w:pStyle', $ns)
    $style = if ($styleNode) { $styleNode.GetAttribute('val', $ns.LookupNamespace('w')) } else { 'Normal' }
    $tag = switch ($style) { 'Title' { 'h1' } 'Heading1' { 'h2' } 'Heading2' { 'h3' } default { 'p' } }
    $class = $style.ToLowerInvariant()
    return "<$tag class=`"$class`">$(Encode $text)</$tag>"
}
function TableHtml($node) {
    $rows = @()
    foreach ($row in $node.SelectNodes('./w:tr', $ns)) {
        $cells = @()
        foreach ($cell in $row.SelectNodes('./w:tc', $ns)) {
            $text = (($cell.SelectNodes('.//w:t', $ns) | ForEach-Object { $_.'#text' }) -join '')
            $cells += "<td>$(Encode $text)</td>"
        }
        $rows += '<tr>' + ($cells -join '') + '</tr>'
    }
    return '<table>' + ($rows -join '') + '</table>'
}

$front = New-Object Text.StringBuilder
$main = New-Object Text.StringBuilder
$inMain = $false
foreach ($child in $xml.document.body.ChildNodes) {
    if ($child.LocalName -eq 'p' -and $child.SelectSingleNode('./w:pPr/w:sectPr', $ns)) {
        $inMain = $true
        continue
    }
    $fragment = if ($child.LocalName -eq 'p') { ParagraphHtml $child } elseif ($child.LocalName -eq 'tbl') { TableHtml $child } else { '' }
    if ($inMain) { [void]$main.Append($fragment) } else { [void]$front.Append($fragment) }
}

$page = @"
<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box} body{margin:0;background:#d9d9d9;font-family:"Times New Roman",serif;color:#000}
.paper{width:210mm;min-height:297mm;margin:12px auto;background:#fff;padding:18mm 17mm;box-shadow:0 2px 12px #888}
.front{text-align:center}.front h1{font-size:16pt;line-height:1.15;margin:0 0 10pt}.front p{font-size:9pt;line-height:1.2;margin:1pt 0;text-indent:0}.front .author{font-size:11pt;font-weight:700;margin-top:6pt}
.columns{columns:2;column-gap:6mm;margin-top:8pt;font-size:10pt;line-height:1.18;text-align:justify}
.columns p{margin:0 0 5pt;text-indent:12pt}.columns .abstract{font-size:9pt;text-indent:0;margin-bottom:5pt}
h2{font-size:10pt;text-align:center;margin:9pt 0 5pt;break-after:avoid-column} h3{font-size:10pt;text-align:left;font-style:italic;margin:7pt 0 4pt;break-after:avoid-column}
table{border-collapse:collapse;width:100%;font-size:8pt;margin:5pt 0 8pt;break-inside:avoid} td{border:1px solid #b7b7b7;padding:3pt;vertical-align:middle} tr:first-child td{font-weight:700;background:#e7e6e6;text-align:center}
.reference{font-size:8pt;line-height:1.1;text-indent:-12pt!important;padding-left:12pt;margin-bottom:3pt!important}
</style></head><body><div class="paper"><div class="front">$($front.ToString())</div><div class="columns">$($main.ToString())</div></div></body></html>
"@
[IO.File]::WriteAllText($html, $page, [Text.UTF8Encoding]::new($false))
Write-Output $html
