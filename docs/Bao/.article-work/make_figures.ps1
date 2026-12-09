Add-Type -AssemblyName System.Drawing

$outDir = 'D:\Exam\docs\Bao\.article-work\figures'
New-Item -ItemType Directory -Path $outDir -Force | Out-Null

function New-Canvas([int]$width = 1600, [int]$height = 900) {
    $bitmap = New-Object Drawing.Bitmap($width, $height)
    $graphics = [Drawing.Graphics]::FromImage($bitmap)
    $graphics.SmoothingMode = [Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $graphics.TextRenderingHint = [Drawing.Text.TextRenderingHint]::ClearTypeGridFit
    $graphics.Clear([Drawing.Color]::White)
    return @($bitmap, $graphics)
}

function Font([float]$size, [Drawing.FontStyle]$style = [Drawing.FontStyle]::Regular) {
    return New-Object Drawing.Font('Segoe UI', $size, $style, [Drawing.GraphicsUnit]::Pixel)
}

function Draw-Text($g, [string]$text, [float]$x, [float]$y, [float]$w, [float]$h,
                   [float]$size = 26, [Drawing.FontStyle]$style = [Drawing.FontStyle]::Regular,
                   [Drawing.Color]$color = [Drawing.Color]::FromArgb(23,32,51),
                   [Drawing.StringAlignment]$align = [Drawing.StringAlignment]::Center) {
    $f = Font $size $style
    $brush = New-Object Drawing.SolidBrush($color)
    $format = New-Object Drawing.StringFormat
    $format.Alignment = $align
    $format.LineAlignment = [Drawing.StringAlignment]::Center
    $format.Trimming = [Drawing.StringTrimming]::EllipsisWord
    $g.DrawString($text, $f, $brush, (New-Object Drawing.RectangleF($x,$y,$w,$h)), $format)
    $format.Dispose(); $brush.Dispose(); $f.Dispose()
}

function Draw-Box($g, [float]$x, [float]$y, [float]$w, [float]$h, [string]$title, [string]$subtitle = '',
                  [Drawing.Color]$fill = [Drawing.Color]::FromArgb(239,246,255),
                  [Drawing.Color]$border = [Drawing.Color]::FromArgb(19,77,139)) {
    $path = New-Object Drawing.Drawing2D.GraphicsPath
    $r = 18.0
    $path.AddArc($x,$y,$r,$r,180,90); $path.AddArc($x+$w-$r,$y,$r,$r,270,90)
    $path.AddArc($x+$w-$r,$y+$h-$r,$r,$r,0,90); $path.AddArc($x,$y+$h-$r,$r,$r,90,90)
    $path.CloseFigure()
    $fillBrush = New-Object Drawing.SolidBrush($fill)
    $pen = New-Object Drawing.Pen($border, 3)
    $g.FillPath($fillBrush,$path); $g.DrawPath($pen,$path)
    Draw-Text $g $title $x ($y+10) $w ($h*0.48) 27 ([Drawing.FontStyle]::Bold)
    if ($subtitle) { Draw-Text $g $subtitle ($x+14) ($y+$h*0.47) ($w-28) ($h*0.43) 19 ([Drawing.FontStyle]::Regular) ([Drawing.Color]::FromArgb(80,95,115)) }
    $pen.Dispose(); $fillBrush.Dispose(); $path.Dispose()
}

function Draw-Arrow($g, [float]$x1, [float]$y1, [float]$x2, [float]$y2, [string]$label = '') {
    $pen = New-Object Drawing.Pen([Drawing.Color]::FromArgb(19,77,139), 4)
    $pen.CustomEndCap = New-Object Drawing.Drawing2D.AdjustableArrowCap(7,8,$true)
    $g.DrawLine($pen,$x1,$y1,$x2,$y2)
    if ($label) { Draw-Text $g $label (($x1+$x2)/2-100) (($y1+$y2)/2-34) 200 30 17 ([Drawing.FontStyle]::Regular) ([Drawing.Color]::FromArgb(19,77,139)) }
    $pen.Dispose()
}

function Save-Canvas($bitmap, $graphics, [string]$name) {
    $graphics.Dispose()
    $path = Join-Path $outDir $name
    $bitmap.Save($path, [Drawing.Imaging.ImageFormat]::Png)
    $bitmap.Dispose()
    Write-Output $path
}

# Figure 1 - Deployed service boundary and evidence path.
$canvas = New-Canvas; $b=$canvas[0]; $g=$canvas[1]
Draw-Text $g 'HAU Exam implementation boundary for RAG-assisted question generation' 80 30 1440 70 36 ([Drawing.FontStyle]::Bold)
Draw-Box $g 70 150 240 130 'React Web' 'Generate page, job monitor, review UI'
Draw-Box $g 390 150 240 130 'API Gateway' 'JWT validation, routing, correlation ID'
Draw-Box $g 720 115 300 130 'AI Service' 'Documents, context modes, provider, AI jobs' ([Drawing.Color]::FromArgb(232,240,254))
Draw-Box $g 720 310 300 130 'Question Service' 'Draft import, taxonomy, review, approval'
Draw-Box $g 1110 115 300 130 'RabbitMQ' 'Requested, completed, failed events' ([Drawing.Color]::FromArgb(248,240,255)) ([Drawing.Color]::FromArgb(104,65,160))
Draw-Box $g 1110 310 300 130 'Notification Service' 'Persistent and realtime job notifications'
Draw-Box $g 190 560 290 140 'Service databases' 'AI jobs and traces remain separate from question records' ([Drawing.Color]::FromArgb(245,247,250)) ([Drawing.Color]::FromArgb(80,95,115))
Draw-Box $g 655 560 290 140 'External AI provider' 'Runtime-selected provider and model' ([Drawing.Color]::FromArgb(240,249,244)) ([Drawing.Color]::FromArgb(35,122,71))
Draw-Box $g 1120 560 290 140 'User and Catalog APIs' 'Identity and subject taxonomy resolved by REST' ([Drawing.Color]::FromArgb(245,247,250)) ([Drawing.Color]::FromArgb(80,95,115))
Draw-Arrow $g 310 215 390 215 'HTTPS'
Draw-Arrow $g 630 215 720 180 'REST'
Draw-Arrow $g 1020 180 1110 180 'events'
Draw-Arrow $g 870 245 870 310 'reference'
Draw-Arrow $g 1110 375 1020 375 'notify'
Draw-Text $g 'persistence' 190 515 290 35 18 ([Drawing.FontStyle]::Regular) ([Drawing.Color]::FromArgb(80,95,115))
Draw-Text $g 'provider adapter' 655 515 290 35 18 ([Drawing.FontStyle]::Regular) ([Drawing.Color]::FromArgb(35,122,71))
Draw-Text $g 'internal REST lookup' 1120 515 290 35 18 ([Drawing.FontStyle]::Regular) ([Drawing.Color]::FromArgb(80,95,115))
Draw-Text $g 'Database ownership is isolated; generated questions enter the normal draft and faculty-review workflow.' 150 760 1300 70 24 ([Drawing.FontStyle]::Italic) ([Drawing.Color]::FromArgb(80,95,115))
Save-Canvas $b $g 'figure-architecture.png'

# Figure 2 - Controlled context conditions.
$canvas = New-Canvas; $b=$canvas[0]; $g=$canvas[1]
Draw-Text $g 'Controlled comparison of three context strategies' 100 35 1400 65 38 ([Drawing.FontStyle]::Bold)
Draw-Box $g 70 150 300 130 'Vietnamese source document' 'Same document, target concept and generation schema'
Draw-Box $g 500 120 300 120 'No source context' 'Instruction and metadata only' ([Drawing.Color]::FromArgb(250,244,244)) ([Drawing.Color]::FromArgb(173,63,63))
Draw-Box $g 500 315 300 120 'Full document context' 'Complete extracted text' ([Drawing.Color]::FromArgb(246,247,250)) ([Drawing.Color]::FromArgb(80,95,115))
Draw-Box $g 500 510 300 120 'RAG' 'Top-k chunks from local hash-cosine retrieval' ([Drawing.Color]::FromArgb(232,240,254)) ([Drawing.Color]::FromArgb(19,77,139))
Draw-Box $g 940 250 280 150 'Same AI model' 'Fixed prompt schema, temperature and item count' ([Drawing.Color]::FromArgb(240,249,244)) ([Drawing.Color]::FromArgb(35,122,71))
Draw-Box $g 1300 250 230 150 'MCQ drafts' 'Validated JSON, never auto-approved'
Draw-Arrow $g 370 215 500 180
Draw-Arrow $g 370 215 500 375
Draw-Arrow $g 370 215 500 570
Draw-Arrow $g 800 180 940 300
Draw-Arrow $g 800 375 940 325
Draw-Arrow $g 800 570 940 350
Draw-Arrow $g 1220 325 1300 325
Draw-Text $g 'Independent variables: context mode, chunk size, overlap and top-k. Outcomes: validity, grounding, item quality, latency and context cost.' 180 720 1240 90 25 ([Drawing.FontStyle]::Italic) ([Drawing.Color]::FromArgb(80,95,115))
Save-Canvas $b $g 'figure-experiment.png'

# Figure 3 - RAG internals.
$canvas = New-Canvas; $b=$canvas[0]; $g=$canvas[1]
Draw-Text $g 'Implemented Hash and cosine retrieval path' 100 35 1400 65 38 ([Drawing.FontStyle]::Bold)
Draw-Box $g 55 210 230 130 'Extracted text' 'Whitespace tokenization'
Draw-Box $g 355 210 250 130 'Chunking' '100-2000 tokens; overlap < size'
Draw-Box $g 675 210 250 130 '256-D hash vector' 'Lowercase Unicode letter and digit tokens'
Draw-Box $g 995 210 250 130 'Cosine ranking' 'Descending score; stable index tie-break'
Draw-Box $g 1315 210 230 130 'Top-k context' '1-20 chunks with source labels'
Draw-Arrow $g 285 275 355 275
Draw-Arrow $g 605 275 675 275
Draw-Arrow $g 925 275 995 275
Draw-Arrow $g 1245 275 1315 275
Draw-Box $g 390 520 330 150 'Generation trace' 'mode, method, provider, model, chunk size, overlap, top-k, counts and scores' ([Drawing.Color]::FromArgb(248,240,255)) ([Drawing.Color]::FromArgb(104,65,160))
Draw-Box $g 880 520 330 150 'Reproducibility record' 'Job-linked metadata in the generation trace table' ([Drawing.Color]::FromArgb(240,249,244)) ([Drawing.Color]::FromArgb(35,122,71))
Draw-Arrow $g 835 340 620 520 'metadata'
Draw-Arrow $g 720 595 880 595 'persist'
Draw-Text $g 'This deterministic lexical baseline is intentionally reported as implemented; it is not described as dense semantic retrieval.' 200 760 1200 70 24 ([Drawing.FontStyle]::Italic) ([Drawing.Color]::FromArgb(80,95,115))
Save-Canvas $b $g 'figure-retriever.png'

# Figure 4 - asynchronous lifecycle.
$canvas = New-Canvas; $b=$canvas[0]; $g=$canvas[1]
Draw-Text $g 'Asynchronous generation, import and academic review lifecycle' 100 35 1400 65 38 ([Drawing.FontStyle]::Bold)
$xs=@(70,355,640,925,1210); $titles=@('Request accepted','AI processing','Structured validation','Draft import','Faculty review'); $subs=@('HTTP 202 and job identifier','Document extraction, context selection, provider call','JSON schema and safe failure','Idempotent reference-based event handling','Approve, reject or request revision');
for($i=0;$i -lt 5;$i++){Draw-Box $g $xs[$i] 210 230 155 $titles[$i] $subs[$i]; if($i -lt 4){Draw-Arrow $g ($xs[$i]+230) 287 $xs[$i+1] 287}}
Draw-Box $g 260 540 300 130 'Failure path' 'Finite retry, DLQ and safe error code' ([Drawing.Color]::FromArgb(250,244,244)) ([Drawing.Color]::FromArgb(173,63,63))
Draw-Box $g 650 540 300 130 'Idempotency' 'eventId, jobId and sourceId prevent duplicates' ([Drawing.Color]::FromArgb(246,247,250)) ([Drawing.Color]::FromArgb(80,95,115))
Draw-Box $g 1040 540 300 130 'Governance' 'AI output remains draft until authorized review' ([Drawing.Color]::FromArgb(240,249,244)) ([Drawing.Color]::FromArgb(35,122,71))
Draw-Arrow $g 755 365 410 540
Draw-Arrow $g 755 365 800 540
Draw-Arrow $g 1325 365 1190 540
Save-Canvas $b $g 'figure-lifecycle.png'

# Figure 5 - metric model.
$canvas = New-Canvas; $b=$canvas[0]; $g=$canvas[1]
Draw-Text $g 'Evaluation model linking retrieval evidence to educational item quality' 70 35 1460 65 36 ([Drawing.FontStyle]::Bold)
Draw-Box $g 80 180 270 145 'Retrieval quality' 'Recall@k, MRR, nDCG@k, context precision'
Draw-Box $g 475 180 270 145 'Structural validity' 'Parse success, option count, one correct answer'
Draw-Box $g 870 180 270 145 'Grounding' 'Answer support, source traceability, unsupported claims'
Draw-Box $g 1265 180 270 145 'Educational quality' 'Relevance, clarity, distractors, difficulty'
Draw-Arrow $g 350 252 475 252
Draw-Arrow $g 745 252 870 252
Draw-Arrow $g 1140 252 1265 252
Draw-Box $g 285 520 360 150 'Operational measures' 'Latency, context characters, provider/model, failures and retries' ([Drawing.Color]::FromArgb(246,247,250)) ([Drawing.Color]::FromArgb(80,95,115))
Draw-Box $g 955 520 360 150 'Human assessment' 'Two blinded reviewers, five-point rubric, agreement statistic' ([Drawing.Color]::FromArgb(248,240,255)) ([Drawing.Color]::FromArgb(104,65,160))
Draw-Arrow $g 650 595 950 595 'joint analysis'
Draw-Text $g 'A retrieved passage is not sufficient evidence of a usable MCQ; the analysis keeps retrieval, grounding and item quality as separate dimensions.' 180 760 1240 70 24 ([Drawing.FontStyle]::Italic) ([Drawing.Color]::FromArgb(80,95,115))
Save-Canvas $b $g 'figure-evaluation.png'
