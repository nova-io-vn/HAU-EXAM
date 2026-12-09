$ErrorActionPreference = 'Stop'

$source = 'D:\Exam\docs\Bao\.article-work\springer_paper.md'
$figureDir = 'D:\Exam\docs\Bao\.article-work\figures'
$output = 'D:\Exam\docs\Bao\RAG_MCQ_Coverage_Audit_Research.docx'
$work = 'D:\Exam\docs\Bao\.article-work\springer-package'

function XmlEscape([string]$value) {
    if ($null -eq $value) { return '' }
    return [System.Security.SecurityElement]::Escape($value)
}

function RunXml([string]$text, [bool]$bold = $false, [bool]$italic = $false,
                [int]$size = 20, [bool]$superscript = $false) {
    $properties = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman"/>'
    $properties += "<w:sz w:val=`"$size`"/><w:szCs w:val=`"$size`"/>"
    if ($bold) { $properties += '<w:b/><w:bCs/>' }
    if ($italic) { $properties += '<w:i/><w:iCs/>' }
    if ($superscript) { $properties += '<w:vertAlign w:val="superscript"/>' }
    return "<w:r><w:rPr>$properties</w:rPr><w:t xml:space=`"preserve`">$(XmlEscape $text)</w:t></w:r>"
}

function ParagraphXml([string]$text, [string]$style = 'Normal', [string]$align = 'both',
                      [int]$before = 0, [int]$after = 80, [bool]$bold = $false,
                      [bool]$italic = $false, [int]$size = 20, [bool]$firstIndent = $true,
                      [bool]$keepNext = $false) {
    $indent = if ($firstIndent) { '<w:ind w:firstLine="280"/>' } else { '<w:ind w:firstLine="0"/>' }
    $keep = if ($keepNext) { '<w:keepNext/>' } else { '' }
    $pPr = "<w:pPr><w:pStyle w:val=`"$style`"/>$keep<w:jc w:val=`"$align`"/><w:spacing w:before=`"$before`" w:after=`"$after`" w:line=`"240`" w:lineRule=`"auto`"/>$indent</w:pPr>"
    return "<w:p>$pPr$(RunXml $text $bold $italic $size)</w:p>"
}

function LabelParagraphXml([string]$label, [string]$text, [string]$style = 'Abstract') {
    $pPr = "<w:pPr><w:pStyle w:val=`"$style`"/><w:jc w:val=`"both`"/><w:spacing w:after=`"55`" w:line=`"220`" w:lineRule=`"auto`"/><w:ind w:left=`"720`" w:right=`"720`" w:firstLine=`"0`"/></w:pPr>"
    return "<w:p>$pPr$(RunXml $label $true $false 18)$(RunXml (' ' + $text) $false $false 18)</w:p>"
}

function HeadingXml([string]$text, [int]$level) {
    if ($text.EndsWith('continued')) { return '' }
    if ($level -eq 1) {
        return ParagraphXml $text 'Heading1' 'left' 170 80 $true $false 28 $false $true
    }
    return ParagraphXml $text 'Heading2' 'left' 130 55 $true $false 22 $false $true
}

function PageBreakXml {
    return '<w:p><w:pPr><w:spacing w:after="0"/></w:pPr><w:r><w:br w:type="page"/></w:r></w:p>'
}

function CaptionXml([string]$text) {
    return ParagraphXml $text 'Caption' 'center' 45 110 $false $false 17 $false $true
}

function TableXml([string]$caption, [string[]]$headers, [object[][]]$rows, [int[]]$widths) {
    $xml = CaptionXml $caption
    $grid = ($widths | ForEach-Object { "<w:gridCol w:w=`"$_`"/>" }) -join ''
    $xml += '<w:tbl><w:tblPr><w:tblW w:w="6960" w:type="dxa"/><w:tblLayout w:type="fixed"/>' +
            '<w:tblBorders><w:top w:val="single" w:sz="10" w:color="000000"/>' +
            '<w:left w:val="nil"/><w:bottom w:val="single" w:sz="10" w:color="000000"/>' +
            '<w:right w:val="nil"/><w:insideH w:val="single" w:sz="4" w:color="B7B7B7"/>' +
            '<w:insideV w:val="nil"/></w:tblBorders>' +
            '<w:tblCellMar><w:top w:w="70" w:type="dxa"/><w:left w:w="70" w:type="dxa"/>' +
            '<w:bottom w:w="70" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tblCellMar></w:tblPr>' +
            "<w:tblGrid>$grid</w:tblGrid><w:tr><w:trPr><w:tblHeader/></w:trPr>"
    for ($i = 0; $i -lt $headers.Count; $i++) {
        $xml += "<w:tc><w:tcPr><w:tcW w:w=`"$($widths[$i])`" w:type=`"dxa`"/><w:vAlign w:val=`"center`"/></w:tcPr>" +
                (ParagraphXml $headers[$i] 'TableText' 'center' 0 0 $true $false 17 $false $false) + '</w:tc>'
    }
    $xml += '</w:tr>'
    foreach ($row in $rows) {
        $xml += '<w:tr><w:trPr><w:cantSplit/></w:trPr>'
        for ($i = 0; $i -lt $headers.Count; $i++) {
            $align = if ($i -eq 0) { 'left' } else { 'center' }
            if ([string]$row[$i] -match '[:;,]' -and $i -gt 0) { $align = 'left' }
            $xml += "<w:tc><w:tcPr><w:tcW w:w=`"$($widths[$i])`" w:type=`"dxa`"/><w:vAlign w:val=`"center`"/></w:tcPr>" +
                    (ParagraphXml ([string]$row[$i]) 'TableText' $align 0 0 $false $false 17 $false $false) + '</w:tc>'
        }
        $xml += '</w:tr>'
    }
    return $xml + '</w:tbl><w:p><w:pPr><w:spacing w:after="90"/></w:pPr></w:p>'
}

function ResolveTable([string]$name) {
    switch ($name) {
        'conditions' {
            return TableXml 'Table 1. Implemented context conditions.' @('Condition','Source supplied','Experimental purpose') @(
                @('No source','None','Parametric-knowledge baseline'),
                @('Full document','Complete extracted document','Long-context baseline'),
                @('RAG','Top-k scored chunks','Focused evidence condition')
            ) @(1450,2300,3210)
        }
        'trace' {
            return TableXml 'Table 2. Persisted generation-trace evidence.' @('Group','Fields','Purpose') @(
                @('Runtime','provider, model, creation time','Freeze the execution environment'),
                @('Retrieval','method, passage size, overlap, retrieval depth','Reproduce context selection'),
                @('Counts','total passages, selected passages, source/context characters','Measure context and coverage'),
                @('Evidence','chunk index, score, character length','Connect ranking to item outcomes')
            ) @(1250,3000,2710)
        }
        'factors' {
            return TableXml 'Table 3. Proposed controlled factors.' @('Factor','Levels or rule') @(
                @('Context mode','No source; Full document; RAG'),
                @('Chunk size','300; 500; 800 tokens'),
                @('Overlap','0; 50; 80 tokens, always less than chunk size'),
                @('Top-k','1; 3; 5'),
                @('Model family','OpenAI GPT; Google Gemini; exact model IDs frozen per block'),
                @('Generation controls','Matched prompt, language, count, difficulty and taxonomy'),
                @('Replicates','Set after pilot variance and power analysis')
            ) @(1900,5060)
        }
        'rubric' {
            return TableXml 'Table 4. Expert item-quality rubric.' @('Criterion','Question answered','Scale anchor') @(
                @('Correctness','Is the keyed answer supported by the source?','1 major error; 5 fully correct'),
                @('Relevance','Does the item assess the target concept?','1 unrelated; 5 directly aligned'),
                @('Answerability','Can the stem be answered from supplied evidence?','1 impossible; 5 complete'),
                @('Uniqueness','Is exactly one option defensible?','1 multiple/none; 5 unique'),
                @('Distractors','Are incorrect options plausible and diagnostic?','1 trivial; 5 strong'),
                @('Language','Is Vietnamese clear and unambiguous?','1 unclear; 5 publication-ready'),
                @('Difficulty','Does cognitive demand match the request?','1 mismatch; 5 appropriate')
            ) @(1350,3400,2210)
        }
        'results' {
            return TableXml 'Table 5. Simulated example only - replace with measured results before submission.' @('Model','Context','Jobs','Valid %','Grounding / 5','Usable %','Latency s') @(
                @('GPT','No source','60','91.7','3.2','48.3','8.4'),
                @('GPT','Full document','60','93.3','3.8','58.3','12.7'),
                @('GPT','RAG','60','95.0','4.2','68.3','10.1'),
                @('Gemini','No source','60','88.3','3.0','43.3','7.9'),
                @('Gemini','Full document','60','90.0','3.6','53.3','11.8'),
                @('Gemini','RAG','60','93.3','4.0','63.3','9.6')
            ) @(850,1150,600,850,1050,900,850)
        }
        'human-results' {
            return TableXml 'Table 6. Simulated example only - mean five-point ratings, not observed.' @('Model','Condition','Correctness','Distractors','Clarity','Difficulty') @(
                @('GPT','No source','3.4','3.0','4.1','3.6'),
                @('GPT','Full document','3.9','3.2','4.0','3.8'),
                @('GPT','RAG','4.3','3.5','4.1','3.9'),
                @('Gemini','No source','3.1','2.9','4.0','3.5'),
                @('Gemini','Full document','3.7','3.2','3.9','3.7'),
                @('Gemini','RAG','4.1','3.4','4.0','3.8')
            ) @(900,1700,1050,1200,1050,1050)
        }
        default { throw "Unknown table directive: $name" }
    }
}

function ImageXml([string]$relationshipId, [int]$docId, [string]$name, [long]$cx, [long]$cy) {
    return @"
<w:p><w:pPr><w:keepNext/><w:jc w:val="center"/><w:spacing w:before="80" w:after="20"/><w:ind w:firstLine="0"/></w:pPr><w:r><w:drawing>
<wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" distT="0" distB="0" distL="0" distR="0">
<wp:extent cx="$cx" cy="$cy"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="$docId" name="$(XmlEscape $name)"/>
<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>
<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="$docId" name="$(XmlEscape $name)"/><pic:cNvPicPr/></pic:nvPicPr>
<pic:blipFill><a:blip r:embed="$relationshipId" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>
<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="$cx" cy="$cy"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>
</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>
"@
}

if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force }
New-Item -ItemType Directory -Path "$work\_rels", "$work\docProps", "$work\word\_rels", "$work\word\media" -Force | Out-Null

$body = New-Object Text.StringBuilder
[void]$body.Append((ParagraphXml 'Evaluating Retrieval-Augmented Generation for Multiple-Choice Question Generation from Vietnamese Educational Materials' 'Title' 'center' 0 150 $true $false 34 $false $true))
$authorRuns = (RunXml 'Bao Dinh Quoc' $false $false 22) + (RunXml '(1)' $false $false 16 $true) +
              (RunXml ', Trung Tran' $false $false 22) + (RunXml '(2)' $false $false 16 $true)
[void]$body.Append("<w:p><w:pPr><w:pStyle w:val=`"Author`"/><w:keepNext/><w:jc w:val=`"center`"/><w:spacing w:after=`"65`"/><w:ind w:firstLine=`"0`"/></w:pPr>$authorRuns</w:p>")
[void]$body.Append((ParagraphXml '(1) Faculty of Information Technology, Hanoi Architectural University, Hanoi, Vietnam' 'Affiliation' 'center' 0 5 $false $false 18 $false $true))
[void]$body.Append((ParagraphXml '(2) Faculty of Information Technology, Electric Power University, Hanoi, Vietnam' 'Affiliation' 'center' 0 5 $false $false 18 $false $true))
[void]$body.Append((ParagraphXml 'dqbao.dev@gmail.com, trungt@epu.edu.vn' 'Affiliation' 'center' 0 120 $false $false 18 $false $false))

$imageRelationships = New-Object Collections.Generic.List[string]
$imageNumber = 0
$docPrId = 10
$lines = Get-Content -LiteralPath $source -Encoding UTF8
$paragraphBuffer = New-Object Text.StringBuilder

function FlushParagraph {
    if ($paragraphBuffer.Length -gt 0) {
        $text = $paragraphBuffer.ToString().Trim()
        if ($text) { [void]$body.Append((ParagraphXml $text)) }
        [void]$paragraphBuffer.Clear()
    }
}

foreach ($rawLine in $lines) {
    $line = $rawLine.Trim()
    if (-not $line) { FlushParagraph; continue }
    if ($line -eq '<!-- PAGE -->') { FlushParagraph; continue }
    if ($line.StartsWith('ABSTRACT:')) { FlushParagraph; [void]$body.Append((LabelParagraphXml 'Abstract.' $line.Substring(9))); continue }
    if ($line.StartsWith('KEYWORDS:')) { FlushParagraph; [void]$body.Append((LabelParagraphXml 'Keywords:' $line.Substring(9))); continue }
    if ($line.StartsWith('# ')) { FlushParagraph; [void]$body.Append((HeadingXml $line.Substring(2) 1)); continue }
    if ($line.StartsWith('## ')) { FlushParagraph; [void]$body.Append((HeadingXml $line.Substring(3) 2)); continue }
    if ($line -match '^\[\[TABLE:([^\]]+)\]\]$') { FlushParagraph; [void]$body.Append((ResolveTable $Matches[1])); continue }
    if ($line -match '^\[\[FIGURE:([^|]+)\|(.+)\]\]$') {
        FlushParagraph
        $fileName = $Matches[1]
        $caption = $Matches[2]
        $imagePath = Join-Path $figureDir $fileName
        if (-not (Test-Path -LiteralPath $imagePath)) { throw "Missing figure: $imagePath" }
        $imageNumber++
        $docPrId++
        $packageName = "image$imageNumber.png"
        Copy-Item -LiteralPath $imagePath -Destination (Join-Path "$work\word\media" $packageName) -Force
        $rid = "rId$($imageNumber + 3)"
        $imageRelationships.Add("<Relationship Id=`"$rid`" Type=`"http://schemas.openxmlformats.org/officeDocument/2006/relationships/image`" Target=`"media/$packageName`"/>")
        Add-Type -AssemblyName System.Drawing
        $image = [Drawing.Image]::FromFile($imagePath)
        $cx = [long](4.75 * 914400)
        $cy = [long]($cx * $image.Height / $image.Width)
        $maxCy = [long](3.45 * 914400)
        if ($cy -gt $maxCy) { $scale = $maxCy / $cy; $cy = $maxCy; $cx = [long]($cx * $scale) }
        $image.Dispose()
        [void]$body.Append((ImageXml $rid $docPrId $fileName $cx $cy))
        [void]$body.Append((CaptionXml $caption))
        continue
    }
    if ($line -match '^\[\d+\]') {
        FlushParagraph
        [void]$body.Append((ParagraphXml $line 'Reference' 'both' 0 45 $false $false 18 $false $false))
        continue
    }
    if ($paragraphBuffer.Length -gt 0) { [void]$paragraphBuffer.Append(' ') }
    [void]$paragraphBuffer.Append($line)
}
FlushParagraph

$section = '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="500" w:footer="500" w:gutter="0"/><w:cols w:num="1"/><w:docGrid w:linePitch="240"/></w:sectPr>'
$documentXml = @"
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
<w:body>$($body.ToString())$section</w:body></w:document>
"@

$stylesXml = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman"/><w:sz w:val="20"/><w:szCs w:val="20"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="80" w:line="240" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/><w:pPr><w:jc w:val="both"/><w:spacing w:after="55" w:line="220" w:lineRule="auto"/><w:ind w:firstLine="280"/></w:pPr><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:next w:val="Author"/><w:qFormat/><w:pPr><w:keepNext/><w:jc w:val="center"/><w:spacing w:after="150"/><w:ind w:firstLine="0"/></w:pPr><w:rPr><w:b/><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="34"/><w:szCs w:val="34"/><w:color w:val="000000"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Author"><w:name w:val="Author"/><w:basedOn w:val="Normal"/><w:next w:val="Affiliation"/><w:pPr><w:jc w:val="center"/><w:ind w:firstLine="0"/></w:pPr><w:rPr><w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Affiliation"><w:name w:val="Affiliation"/><w:basedOn w:val="Normal"/><w:pPr><w:jc w:val="center"/><w:spacing w:after="5"/><w:ind w:firstLine="0"/></w:pPr><w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Abstract"><w:name w:val="Abstract"/><w:basedOn w:val="Normal"/><w:pPr><w:jc w:val="both"/><w:spacing w:after="80" w:line="230" w:lineRule="auto"/><w:ind w:firstLine="0"/></w:pPr><w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="Heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="170" w:after="80"/><w:ind w:firstLine="0"/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:sz w:val="28"/><w:szCs w:val="28"/><w:color w:val="000000"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="Heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="130" w:after="55"/><w:ind w:firstLine="0"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:sz w:val="22"/><w:szCs w:val="22"/><w:color w:val="000000"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Caption"><w:name w:val="Caption"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:jc w:val="center"/><w:spacing w:before="45" w:after="110" w:line="210" w:lineRule="auto"/><w:ind w:firstLine="0"/></w:pPr><w:rPr><w:sz w:val="17"/><w:szCs w:val="17"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TableText"><w:name w:val="Table Text"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="0" w:line="205" w:lineRule="auto"/><w:ind w:firstLine="0"/></w:pPr><w:rPr><w:sz w:val="17"/><w:szCs w:val="17"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Reference"><w:name w:val="Reference"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="45" w:line="220" w:lineRule="auto"/><w:ind w:left="330" w:hanging="330"/></w:pPr><w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr></w:style>
</w:styles>
'@

$settingsXml = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:zoom w:percent="100"/><w:defaultTabStop w:val="720"/><w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat><w:updateFields w:val="true"/></w:settings>
'@
$fontTableXml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:fonts xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:font w:name="Times New Roman"><w:family w:val="roman"/><w:pitch w:val="variable"/></w:font></w:fonts>'
$contentTypes = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/><Override PartName="/word/fontTable.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.fontTable+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/><Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/></Types>'
$rootRels = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/><Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/></Relationships>'
$documentRels = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/><Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/fontTable" Target="fontTable.xml"/>' + ($imageRelationships -join '') + '</Relationships>'
$coreXml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>Evaluating Retrieval-Augmented Generation for Multiple-Choice Question Generation from Vietnamese Educational Materials</dc:title><dc:creator>Bao Dinh Quoc; Trung Tran</dc:creator><dc:subject>RAG evaluation for Vietnamese MCQ generation in HAU Exam</dc:subject><dc:description>Editable Springer-style research manuscript draft with implementation evidence and open empirical result tables</dc:description><cp:lastModifiedBy>Bao Dinh Quoc; Trung Tran</cp:lastModifiedBy><dcterms:created xsi:type="dcterms:W3CDTF">2026-11-09T00:00:00Z</dcterms:created><dcterms:modified xsi:type="dcterms:W3CDTF">2026-11-09T00:00:00Z</dcterms:modified></cp:coreProperties>'
$appXml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Office Word</Application><Company>Hanoi Architectural University</Company><AppVersion>16.0000</AppVersion></Properties>'

$files = @{
    '[Content_Types].xml' = $contentTypes; '_rels\.rels' = $rootRels; 'word\document.xml' = $documentXml;
    'word\styles.xml' = $stylesXml; 'word\settings.xml' = $settingsXml; 'word\fontTable.xml' = $fontTableXml;
    'word\_rels\document.xml.rels' = $documentRels; 'docProps\core.xml' = $coreXml; 'docProps\app.xml' = $appXml
}
foreach ($entry in $files.GetEnumerator()) {
    $path = Join-Path $work $entry.Key
    $parent = Split-Path -Parent $path
    if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
    [IO.File]::WriteAllText($path, $entry.Value, [Text.UTF8Encoding]::new($false))
}

if (Test-Path -LiteralPath $output) { Remove-Item -LiteralPath $output -Force }
Add-Type -AssemblyName System.IO.Compression.FileSystem
[IO.Compression.ZipFile]::CreateFromDirectory($work, $output, [IO.Compression.CompressionLevel]::Optimal, $false)
Write-Output $output
