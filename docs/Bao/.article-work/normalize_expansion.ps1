$root='D:\Exam\docs\Bao\.article-work'
$path=Join-Path $root 'springer_paper.md'
$paper=[IO.File]::ReadAllText($path)
$extra=[IO.File]::ReadAllText((Join-Path $root 'research_expansion.md'))
$groups=[regex]::Split($extra,'(?m)(?=^## )') | Where-Object {$_.Trim()}
foreach($g in $groups){$paper=$paper.Replace($g.Trim(),'')}
foreach($prefix in @('5','6','7','8','9')){
 $section=(@($groups|Where-Object {$_ -match ('^## '+$prefix+'\.')}|ForEach-Object {$_.Trim()}) -join "`r`n`r`n")
 $anchor=switch($prefix){'5'{'# 6 Evaluation Framework'} '6'{'# 7 Statistical Analysis Plan'} '7'{'# 8 Implementation Verification and Data Collection'} '8'{'# 9 Planned Results and Error Analysis'} '9'{'# 10 Discussion'}}
 $index=$paper.IndexOf($anchor)
 $paper=$paper.Insert($index,$section+"`r`n`r`n")
}
$paper=[regex]::Replace($paper,'(\r?\n){4,}',"`r`n`r`n")
[IO.File]::WriteAllText($path,$paper,[Text.UTF8Encoding]::new($false))
