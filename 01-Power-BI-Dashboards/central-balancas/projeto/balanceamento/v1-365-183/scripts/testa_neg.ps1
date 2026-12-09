param([string]$Arq)
$ErrorActionPreference='Stop'
$xl=New-Object -ComObject Excel.Application
try{
 $xl.Visible=$false;$xl.DisplayAlerts=$false;$xl.AskToUpdateLinks=$false;$xl.AutomationSecurity=3
 $wb=$xl.Workbooks.Open($Arq,0,$true)
 $at=$wb.Worksheets.Item('Atividades');$par=$wb.Worksheets.Item(3);$res=$wb.Worksheets.Item('Resumo Semanal ISO')
 $l=2; while($at.Cells.Item($l,2).Value2 -ne 'SCAL-LC04-Z30-BL-001'){$l++}
 $m=2; while($at.Cells.Item($m,2).Value2 -ne 'AR-LC04-INST-Z30-001'){$m++}
 "antes: Z30 V=$($at.Cells.Item($l,22).Value2) AC=$($at.Range("AC$l").Text) AB=$($at.Range("AB$l").Value2) rota V=$($at.Cells.Item($m,22).Value2) C19=$($par.Range('C19').Value2) C20=$($par.Range('C20').Value2)"
 $rv=$at.Cells.Item($m,22).Value2
 $at.Cells.Item($l,22).Value2=$rv+3
 $xl.Calculate()
 "balança 3 dias depois da rota: AC=$($at.Range("AC$l").Text) C20=$($par.Range('C20').Value2) (espera VIOLA, 1)"
 $at.Cells.Item($l,22).Value2=$rv+10
 $xl.Calculate()
 "balança 10 dias depois da rota: AC=$($at.Range("AC$l").Text) C20=$($par.Range('C20').Value2) (espera OK, 0)"
 # empurra outra atividade para a semana cheia
 $at.Cells.Item($l,22).Value2=$res.Cells.Item(5,2).Value2
 $xl.Calculate()
 "Z30 na 4ª semana (linha 5): total=$($res.Cells.Item(5,3).Value2) status=$($res.Cells.Item(5,5).Value2) C19=$($par.Range('C19').Value2)"
 $wb.Close($false)
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl); [GC]::Collect() }
