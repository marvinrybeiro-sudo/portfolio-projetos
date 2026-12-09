param([string]$Arq)
# Testes negativos sem salvar (instância própria, somente leitura): validade, dia de parada, paridade, limite diário, fim de semana, limite semanal.
$ErrorActionPreference='Stop'
$xl=New-Object -ComObject Excel.Application
try{
 $xl.Visible=$false;$xl.DisplayAlerts=$false;$xl.AskToUpdateLinks=$false;$xl.AutomationSecurity=3
 $wb=$xl.Workbooks.Open($Arq,0,$true)
 $at=$wb.Worksheets.Item('Atividades');$par=$wb.Worksheets.Item(3);$res=$wb.Worksheets.Item('Resumo Semanal ISO')
 function Lin($a){ $l=2; while($at.Cells.Item($l,2).Value2 -ne $a){$l++}; return $l }
 function Est(){ "C19=$($par.Range('C19').Value2) C20=$($par.Range('C20').Value2) C21=$($par.Range('C21').Value2) C23=$($par.Range('C23').Value2) C24=$($par.Range('C24').Value2)" }
 "base: C18=$($par.Range('C18').Value2) C22=$($par.Range('C22').Value2) $(Est)"
 # 1. validade: Z05-BL-003 a 3 dias da sua rota de pesos (certificado anterior vencido)
 $l=Lin 'SCAL-LC11-Z05-BL-003'; $m=Lin 'AR-LC11-INST-Z05-001'
 $v0=$at.Cells.Item($l,22).Value2; $rv=$at.Cells.Item($m,22).Value2
 $at.Cells.Item($m,22).Value2=$v0-3; $xl.Calculate()
 "rota 3 dias antes da balança: AC=$($at.Range("AC$l").Text) | $(Est) (espera VIOLA, C20=1)"
 $at.Cells.Item($m,22).Value2=$rv; $xl.Calculate()
 # 2. parâmetro de validade
 $par.Range('C18').Value2=300; $xl.Calculate(); "validade 300: $(Est) (espera C20 > 0)"
 $par.Range('C18').Value2=730; $xl.Calculate()
 # 3. fora do dia de parada
 $l=Lin 'SCAL-LC16-Z06-BL-006'; $v0=$at.Cells.Item($l,22).Value2
 $at.Cells.Item($l,22).Value2=$v0+1; $xl.Calculate()
 "Z06-BL-006 um dia depois: AA=$($at.Range("AA$l").Text) | $(Est) (espera Não, C21=1)"
 $at.Cells.Item($l,22).Value2=$v0; $xl.Calculate()
 # 4. paridade: MOAGEM em terça de 2026 (a série seguinte troca de paridade)
 $l=Lin 'SCAL-LC22-Z03-BL-021'; $v0=$at.Cells.Item($l,22).Value2
 $at.Cells.Item($l,22).Value2=46365; $xl.Calculate()
 "Z03-BL-021 na terça 08/12/2026 (S50 par; 2027 fica ímpar): AA=$($at.Range("AA$l").Text) | $(Est) (espera Não)"
 $at.Cells.Item($l,22).Value2=$v0; $xl.Calculate()
 # 5. limite diário: rota de 7 HH no mesmo dia de outra atividade de 7 HH
 $l=Lin 'AR-LC16-INST-Z06-003'; $v0=$at.Cells.Item($l,22).Value2
 $k=Lin 'SCAL-LC16-Z06-BL-006'; $at.Cells.Item($l,22).Value2=$at.Cells.Item($k,22).Value2; $xl.Calculate()
 "rota no mesmo dia da Z06-BL-006: $(Est) (espera C23 >= 1)"
 # 6. fim de semana
 $at.Cells.Item($l,22).Value2=$at.Cells.Item($k,22).Value2+4; $xl.Calculate()
 "rota no sábado: X=$($at.Range("X$l").Text) | $(Est) (espera C24=1)"
 $at.Cells.Item($l,22).Value2=$v0; $xl.Calculate()
 # 7. semana acima de 35
 $l=Lin 'SCAL-LC04-Z30-BL-001'; $v0=$at.Cells.Item($l,22).Value2
 $at.Cells.Item($l,22).Value2=$res.Cells.Item(5,2).Value2; $xl.Calculate()
 "Z30 na 4ª semana: total=$($res.Cells.Item(5,3).Value2) status=$($res.Cells.Item(5,5).Value2) | $(Est) (espera SOBRECARGA)"
 $at.Cells.Item($l,22).Value2=$v0; $xl.Calculate()
 "restaurado: $(Est)"
 $wb.Close($false)
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl); [GC]::Collect() }
