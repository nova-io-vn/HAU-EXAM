$ErrorActionPreference='Stop'
$root='D:\Exam\docs\Bao\.article-work'
$path=Join-Path $root 'springer_paper.md'
$paper=[IO.File]::ReadAllText($path)
$extra=[IO.File]::ReadAllText((Join-Path $root 'research_expansion.md'))
$groups=[regex]::Split($extra,'(?m)(?=^## )') | Where-Object {$_.Trim()}
foreach($group in $groups){
 if($group -match '^## 5\.'){$anchor='# 6 Evaluation Framework'}
 elseif($group -match '^## 6\.'){$anchor='# 7 Statistical Analysis Plan'}
 elseif($group -match '^## 7\.'){$anchor='# 8 Implementation Verification and Data Collection'}
 elseif($group -match '^## 8\.'){$anchor='# 9 Planned Results and Error Analysis'}
 else{$anchor='# 10 Discussion'}
 $paper=$paper.Replace($anchor,$group.Trim()+"`r`n`r`n"+$anchor)
}
$urls=@{
1='https://arxiv.org/abs/2005.11401';2='https://doi.org/10.18653/v1/2020.emnlp-main.550';3='https://doi.org/10.18653/v1/2020.findings-emnlp.92';4='https://doi.org/10.18653/v1/2024.eacl-demo.16';5='https://doi.org/10.1109/TLT.2018.2889100';6='https://doi.org/10.1007/s40593-019-00186-y';7='https://doi.org/10.18653/v1/D17-1082';8='https://arxiv.org/abs/1706.03762';9='https://arxiv.org/abs/2312.10997';10='https://doi.org/10.1561/1500000019';11='https://doi.org/10.18653/v1/D19-1410';12='https://doi.org/10.1017/S1351324906004177';13='https://doi.org/10.1145/582415.582418';14='https://openreview.net/forum?id=SkeHuCVFDr';15='https://doi.org/10.1177/001316446002000104';16='https://doi.org/10.1080/01621459.1937.10503522';17='https://doi.org/10.2307/3001968';18='https://www.jstor.org/stable/4615733';19='https://doi.org/10.1145/3571730'
}
$paper=[regex]::Replace($paper,'(?m)^\[(\d+)\].+$',{param($m) $n=[int]$m.Groups[1].Value;if($urls.ContainsKey($n)){return $m.Value+' Source: '+$urls[$n]}else{return $m.Value}})
$paper += "`r`n[21] G. Guinet, B. Omidvar-Tehrani, A. Deoras, and L. Callot, Automated Evaluation of Retrieval-Augmented Language Models with Task-Specific Exam Generation, Proceedings of ICML, PMLR 235, pp. 16773-16801, 2024. Source: https://proceedings.mlr.press/v235/guinet24a.html`r`n"
[IO.File]::WriteAllText($path,$paper,[Text.UTF8Encoding]::new($false))
