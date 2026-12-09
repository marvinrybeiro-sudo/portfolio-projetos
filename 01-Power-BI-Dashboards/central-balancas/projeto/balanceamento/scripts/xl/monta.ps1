param([string]$Destino,[string]$Dados,[string]$Saida)
# Monta a cópia do simulador via Excel (instância própria; fecha só o que abriu).
$ErrorActionPreference='Stop'
$ci=[Globalization.CultureInfo]::InvariantCulture
Add-Type -Namespace W -Name U -MemberDefinition '[DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(System.IntPtr h, out uint p);'
$linhas=Import-Csv -Path $Dados -Delimiter ';' -Encoding UTF8
$n=$linhas.Count
$fim=$n+1
"linhas $n, última linha $fim"
$xl=New-Object -ComObject Excel.Application
$procid=0;[void][W.U]::GetWindowThreadProcessId([IntPtr]$xl.Hwnd,[ref]$procid)
"PID próprio $procid"
$procid | Out-File "$PSScriptRoot\pid.txt"
function DataOA($s){ if([string]::IsNullOrEmpty($s)){return $null}; return ([datetime]::ParseExact($s,'yyyy-MM-dd',$ci)).ToOADate() }
function Num($s){ return [double]::Parse($s,$ci) }
# Copia o formato sem usar a área de transferência (o usuário pode estar com o Excel aberto).
function Fmt($orig,$dest){
  $o=$orig.Cells.Item(1,1)
  $dest.NumberFormat=$o.NumberFormat
  $dest.Font.Name=$o.Font.Name; $dest.Font.Size=$o.Font.Size; $dest.Font.Bold=$o.Font.Bold; $dest.Font.Color=$o.Font.Color
  if($o.Interior.Pattern -eq -4142){ $dest.Interior.Pattern=-4142 } else { $dest.Interior.Color=$o.Interior.Color }
  $dest.HorizontalAlignment=$o.HorizontalAlignment; $dest.VerticalAlignment=$o.VerticalAlignment; $dest.WrapText=$o.WrapText
  foreach($b in 7,8,9,10,11,12){
    $ls=$o.Borders.Item($(if($b -eq 11){10}elseif($b -eq 12){9}else{$b})).LineStyle
    if($ls -ne -4142){ $bd=$dest.Borders.Item($b); $bd.LineStyle=$ls; $x=$o.Borders.Item($(if($b -eq 11){10}elseif($b -eq 12){9}else{$b})); $bd.Weight=$x.Weight; $bd.Color=$x.Color }
  }
}
function Fmt2($orig,$dest){ # par rótulo + valor
  Fmt $orig.Cells.Item(1,1) $dest.Columns.Item(1)
  Fmt $orig.Cells.Item(1,2) $dest.Columns.Item(2)
}
try{
  $xl.Visible=$false;$xl.DisplayAlerts=$false;$xl.AskToUpdateLinks=$false;$xl.AutomationSecurity=3
  $wb=$xl.Workbooks.Open($Destino,0,$false)
  $xl.Calculation=-4135
  $par=$wb.Worksheets.Item('Parâmetros')
  $at=$wb.Worksheets.Item('Atividades')
  $cal=$wb.Worksheets.Item('Calendário HH')
  $res=$wb.Worksheets.Item('Resumo Semanal ISO')
  $eq=$wb.Worksheets.Item('Resumo por Equipe')
  $vis=$wb.Worksheets.Item('Calendário Visual')
  "cores: J2=$($at.Range('J2').Interior.Color) K2=$($at.Range('K2').Interior.Color) C4=$($par.Range('C4').Interior.Color) FilterMode=$($at.FilterMode)"

  # ---------- Parâmetros
  $par.Range('C4').Value2=46363
  $par.Range('B6').Value2='Dias úteis por semana (seg–sex; sábado e domingo não)'
  $par.Range('C6').Value2=5
  Fmt2 $par.Range('B7:C7') $par.Range('B8:C8')
  $par.Range('B8').Value2='Capacidade semanal (HH), avaliada na semana'
  $par.Range('C8').Value2=35
  $par.Range('D11').Formula='=IF(B11="","",$C$8)'
  Fmt2 $par.Range('B7:C7') $par.Range('B18:C18')
  $par.Range('B18').Value2='Validade do certificado dos pesos (dias)'
  $par.Range('C18').Value2=730
  Fmt2 $par.Range('B17:C17') $par.Range('B19:C20')
  $par.Range('B19').Value2='Semanas acima do limite'
  $par.Range('C19').Formula="=COUNTIF('Resumo Semanal ISO'!`$E`$2:`$E`$55,""SOBRECARGA"")"
  $par.Range('B20').Value2='Balanças sem certificado válido'
  $par.Range('C20').Formula='=COUNTIF(Atividades!$AC$2:$AC$100,"VIOLA")'
  $par.Range('B25').Value2="1. A aba 'Atividades' já vem carregada com as 95 atividades de CS-CALIB (60 balanças + 35 rotas de pesos) da aba ATIVIDADES do CONTROLE AUXILIAR DE PLANEJAMENTO (cópia de 06/11/2026). Para adicionar novas, use as linhas em branco logo abaixo."
  $par.Range('B32').Value2="8. Regra (usuário, 06/11/2026): atividades só de segunda a sexta; sábado e domingo não. Limite de 35 HH por semana ISO (C8) e de 7 HH por dia (C22). 'Dia de parada ideal' da balança é obrigatório em toda a série, inclusive semana ISO par/ímpar (AA; C21 conta as linhas fora do dia). Atividade de 14 HH = 2 operações de 7 HH: só a de campo (1ª data, V) cai no dia de parada; o relatório vem depois, até a 1ª segunda seguinte (AI/AJ), e conta na semana e no dia em que cair. A coluna 'Dia Atual' fica vermelha no sábado e no domingo. 'Dia Sugerido', 'Last Service Sugerido' e 'Defasagem Aplicada' (M:O) são a regra antiga, por hash do código: não olham validade nem limites e não devem ser usadas."
  $par.Rows.Item(32).RowHeight=135
  Fmt $par.Range('B33') $par.Range('B34:H34'); [void]$par.Range('B34:H34').Merge()
  $par.Rows.Item(34).RowHeight=120
  $par.Range('B34').Value2="10. Proposta de balanceamento (06/11/2026, inicial, sem feriados, férias ou paradas): a coluna J é calculada (= Data proposta V − Intervalo) só para o calendário gerar a série V + k·Intervalo; o último serviço real fica em T e a Próx. Serviço atual em U. Para testar outra data, altere V (amarela). AH = base do ciclo a informar no sistema (V − I); rotas de pesos 'Aguardando 1º ciclo' (AG) não saem antes de 07/12/2026 e a validade segue o último serviço real (T). Depois de feita, a próxima conta da data feita (data + k·Intervalo), decisão do usuário de 06/11/2026. Validade: C18 dias (730 = 2 anos para todos os pesos), a contar da data da rota de pesos; certificado em até 10 dias. AC checa as datas da balança com rota de pesos contra o último serviço real e a série proposta da rota (C20 conta as violações). As consultas e o modelo de dados internos (fWOs_teclub, Quasar) não foram atualizados nem usados."

  # linhas novas antes de LEGENDA: dia de parada, limite diário e fim de semana
  [void]$par.Range('21:24').EntireRow.Insert()
  Fmt2 $par.Range('B17:C17') $par.Range('B21:C21')
  $par.Range('B21').Value2='Balanças fora do dia de parada'
  $par.Range('C21').Formula='=COUNTIF(Atividades!$AA$2:$AA$100,"Não")'
  Fmt2 $par.Range('B7:C7') $par.Range('B22:C22')
  $par.Range('B22').Value2='Limite diário (HH por dia)'
  $par.Range('C22').Value2=7
  Fmt2 $par.Range('B17:C17') $par.Range('B23:C24')
  $par.Range('B23').Value2='Dias acima do limite diário'
  $par.Range('C23').Formula="=COUNTIF('Calendário HH'!`$Z`$2:`$Z`$367,"">""&`$C`$22)"
  $par.Range('B24').Value2='Atividades em sábado ou domingo'
  $par.Range('C24').Formula='=COUNTIF(Atividades!$X$2:$X$100,"Sáb")+COUNTIF(Atividades!$X$2:$X$100,"Dom")'

  # ---------- Atividades: entradas
  $ent=New-Object 'object[,]' $n,8
  $obs=New-Object 'object[,]' $n,1
  $nov=New-Object 'object[,]' $n,5   # R..V
  $idl=New-Object 'object[,]' $n,1   # Z
  $aux=New-Object 'object[,]' $n,2   # AE, AF
  for($i=0;$i -lt $n;$i++){ $l=$linhas[$i]
    $ent[$i,0]=$l.Asset; $ent[$i,1]=$l.Desc; $ent[$i,2]=$l.Asset; $ent[$i,3]=$l.Ativ; $ent[$i,4]='CS-CALIB'; $ent[$i,5]=(Num $l.Pessoas); $ent[$i,6]=(Num $l.HH); $ent[$i,7]=(Num $l.P)
    $obs[$i,0]=$l.Obs
    $nov[$i,0]=$l.Tipo; $nov[$i,1]=$l.Rota; $nov[$i,2]=(DataOA $l.Ult); $nov[$i,3]=(DataOA $l.Prox); $nov[$i,4]=(DataOA $l.Prop)
    $idl[$i,0]=$l.Ideal
    if($l.DiaN -ne ''){ $aux[$i,0]=(Num $l.DiaN) }
    if($l.Par -ne ''){ $aux[$i,1]=(Num $l.Par) }
  }
  $at.Range("B2:I$fim").Value2=$ent
  $at.Range("P2:P$fim").Value2=$obs
  # formatos das colunas novas antes de escrever
  Fmt $at.Range('Q1') $at.Range('R1:AF1')
  Fmt $at.Range('L2') $at.Range('R2:S100')
  Fmt $at.Range('K2') $at.Range('T2:U100')
  Fmt $at.Range('J2') $at.Range('V2:V100'); $at.Range('V2:V100').Interior.Color=13431551
  Fmt $at.Range('L2') $at.Range('W2:AA100')
  Fmt $at.Range('K2') $at.Range('AB2:AB100')
  Fmt $at.Range('L2') $at.Range('AC2:AF100')
  $at.Range('V2:V100').NumberFormat='dd/mm/yyyy'
  $at.Range('T2:U100').NumberFormat='dd/mm/yyyy'
  $at.Range('AB2:AB100').NumberFormat='dd/mm/yyyy'
  $at.Range('J2:J100').NumberFormat='dd/mm/yyyy'
  $at.Range('W2:W100').NumberFormat='0.00'
  $heads='Tipo','Rota dos pesos vinculada','Último serviço real','Próx. Serviço atual','Data proposta','Deslocamento (sem.)','Dia proposto','Semana ISO','Dia de parada ideal','Atende dia de parada','Certificado válido até','Checagem de validade','Passa da Próx. Serviço','Dia ideal (nº)','Paridade ISO (0 par, 1 ímpar)'
  $c=18; foreach($h in $heads){ $at.Cells.Item(1,$c).Value2=$h; $c++ }
  $at.Range('J1').Value2='Data Último Serviço (calculada: V − I)'
  $at.Range('M1').Value2='Dia Sugerido (hash antigo, não usar)'
  $at.Range('N1').Value2='Last Service Sugerido (hash antigo, não usar)'
  $at.Range('O1').Value2='Defasagem Aplicada (hash antigo, não usar)'
  $at.Range("R2:V$fim").Value2=$nov
  $at.Range("Z2:Z$fim").Value2=$idl
  $at.Range("AE2:AF$fim").Value2=$aux
  Fmt $at.Range('Q1') $at.Range('AG1:AH1')
  $at.Range('AG1').Value2='Situação (v4)'; $at.Range('AH1').Value2='Base do ciclo (sistema) = V − I'
  Fmt $at.Range('L2') $at.Range('AG2:AG100'); Fmt $at.Range('K2') $at.Range('AH2:AH100'); $at.Range('AH2:AH100').NumberFormat='dd/mm/yyyy'
  for($i=0;$i -lt $n;$i++){ $at.Range("AG$($i+2)").Value2=$linhas[$i].Sit }
  $at.Range("AH2:AH$fim").Formula='=V2-I2'
  Fmt $at.Range('Q1') $at.Range('AI1:AJ1'); Fmt $at.Range('L2') $at.Range('AI2:AI100'); Fmt $at.Range('K2') $at.Range('AJ2:AJ100')
  $at.Range('AI1').Value2='Dias do campo ao relatório (14 HH)'; $at.Range('AJ1').Value2='Data do relatório (op. 2)'
  $at.Range('AJ2:AJ100').NumberFormat='dd/mm/yyyy'
  for($i=0;$i -lt $n;$i++){ $rp=$linhas[$i].Rep; if($rp -ne ''){ $at.Range("AI$($i+2)").Value2=[double]$rp } else { $at.Range("AI$($i+2)").Value2=0 } }
  $at.Range("AJ2:AJ$fim").Formula='=IF(AI2>0,V2+AI2,"")'
  $at.Columns.Item(35).ColumnWidth=16; $at.Columns.Item(36).ColumnWidth=18
  $at.Columns.Item(33).ColumnWidth=20; $at.Columns.Item(34).ColumnWidth=16
  # fórmulas das colunas antigas (na planilha paravam na linha 57; K46 faltava)
  foreach($col in 'A','K','L','M','N','O','Q'){ $f=$at.Range("${col}2").Formula2; $at.Range("${col}2:${col}$fim").Formula2=$f }
  $at.Range("J2:J$fim").Formula='=V2-I2'
  $at.Range("W2:W$fim").Formula='=ROUND((V2-U2)/7,2)'
  $at.Range("X2:X$fim").Formula='=CHOOSE(WEEKDAY(V2,2),"Seg","Ter","Qua","Qui","Sex","Sáb","Dom")'
  $at.Range("Y2:Y$fim").Formula='=YEAR(V2-WEEKDAY(V2,3)+3)&"-S"&TEXT(WEEKNUM(V2,21),"00")'
  $at.Range("AD2:AD$fim").Formula='=IF(U2<DATE(2026,11,6),"Atrasada",IF(V2>U2,"Sim","Não"))'
  for($i=0;$i -lt $n;$i++){ $l=$linhas[$i]; $r=$i+2
    if($l.DiaN -ne ''){
      $at.Range("AA$r").Formula="=IF(AND(WEEKDAY(V$r,2)=AE$r,OR(AF$r="""",AND(MOD(WEEKNUM(V$r,21),2)=AF$r,MOD(WEEKNUM(V$r+I$r,21),2)=AF$r))),""Sim"",""Não"")"
    } else { $at.Range("AA$r").Value2=$l.AtLbl }
    if($l.Tipo -eq 'Rota de pesos'){
      $at.Range("AB$r").Formula="=V$r+Parâmetros!`$C`$18"
      $at.Range("AC$r").Value2='NA (rota)'
    } elseif($l.Rota -ne 'NA'){
      $at.Range("AB$r").Formula2="=LET(m,MATCH(`$S$r,`$B`$2:`$B`$100,0),uu,INDEX(`$T`$2:`$T`$100,m),rr,INDEX(`$V`$2:`$V`$100,m),pp,INDEX(`$I`$2:`$I`$100,m),vv,Parâmetros!`$C`$18,IF(`$V$r<rr+10,uu+vv,rr+INT((`$V$r-rr-10)/pp)*pp+vv))"
      $at.Range("AC$r").Formula2="=LET(m,MATCH(`$S$r,`$B`$2:`$B`$100,0),uu,INDEX(`$T`$2:`$T`$100,m),rr,INDEX(`$V`$2:`$V`$100,m),pp,INDEX(`$I`$2:`$I`$100,m),vv,Parâmetros!`$C`$18,lo,uu+vv,hi,rr+10,primd,`$V$r+`$I$r*MAX(0,ROUNDUP((lo+1-`$V$r)/`$I$r,0)),IF(AND(hi>lo+1,primd<hi),""VIOLA"",""OK""))"
    } else {
      $at.Range("AC$r").Value2='NA'
    }
  }
  $at.Columns.Item(18).ColumnWidth=14
  $at.Columns.Item(19).ColumnWidth=28
  foreach($c in 20,21,22,23,24,25,28,29,30,31,32){ $at.Columns.Item($c).ColumnWidth=13 }
  $at.Columns.Item(26).ColumnWidth=22; $at.Columns.Item(27).ColumnWidth=16
  # filtro passa a cobrir as colunas novas
  $at.AutoFilterMode=$false
  [void]$at.Range('A1:AJ100').AutoFilter()
  # formatação de 'Dia Atual': sábado e domingo continuam como alerta (regra segunda a sexta)

  # ---------- Calendário HH: status pela semana
  $cal.Range('F1').Value2='Capacidade Semanal (Geral)'
  $cal.Range('F2:F367').Formula='=Parâmetros!$C$8'
  $cal.Range('G2:G367').Formula='=IF(SUMIF($C$2:$C$367,C2,$E$2:$E$367)>F2,"SOBRECARGA","OK")'
  $cal.Range('I2:I367').Formula='=IF(Parâmetros!$B$11="","",Parâmetros!$C$8)'
  $cal.Range('J2:J367').Formula='=IF(Parâmetros!$B$11="","",IF(SUMIF($C$2:$C$367,C2,$H$2:$H$367)>I2,"SOBRECARGA","OK"))'
  # HH por dia com a divisão de 7 HH/dia: 1º dia até C22 e o resto no dia seguinte
  Fmt $cal.Range('E1') $cal.Range('Z1:AA1')
  $cal.Range('Z1').Value2='HH no dia (até 7 HH/dia; o resto no dia seguinte)'
  $cal.Range('AA1').Value2='Limite diário'
  $base="(IFERROR(INT(Atividades!`$J`$2:`$J`$100),0)>0)*(Atividades!`$I`$2:`$I`$100>0)"
  $f1="SUMPRODUCT($base*(`$A2>=IFERROR(INT(Atividades!`$J`$2:`$J`$100),0))*(MOD(`$A2-IFERROR(INT(Atividades!`$J`$2:`$J`$100),0),Atividades!`$I`$2:`$I`$100+(Atividades!`$I`$2:`$I`$100=0))=0)*IF(Atividades!`$H`$2:`$H`$100>Parâmetros!`$C`$22,Parâmetros!`$C`$22,Atividades!`$H`$2:`$H`$100))"
  $f2="SUMPRODUCT($base*((`$A2-Atividades!`$AI`$2:`$AI`$100)>=IFERROR(INT(Atividades!`$J`$2:`$J`$100),0))*(Atividades!`$AI`$2:`$AI`$100>0)*(MOD(`$A2-Atividades!`$AI`$2:`$AI`$100-IFERROR(INT(Atividades!`$J`$2:`$J`$100),0),Atividades!`$I`$2:`$I`$100+(Atividades!`$I`$2:`$I`$100=0))=0)*(Atividades!`$H`$2:`$H`$100>Parâmetros!`$C`$22)*(Atividades!`$H`$2:`$H`$100-Parâmetros!`$C`$22))"
  $cal.Range('Z2:Z367').Formula2="=$f1+$f2"
  # v5: o total do dia (E) passa a somar operação de campo + relatório na data escolhida; H (único recurso) acompanha
  $cal.Range('E2:E367').Formula2="=$f1+$f2"
  $cal.Range('H2:H367').Formula='=IF(Parâmetros!$B$11="","",E2)'
  $cal.Range('AA2:AA367').Formula='=IF(Z2>Parâmetros!$C$22,"ACIMA","OK")'
  # ---------- Resumos
  $res.Range('D2:D55').Formula="=IF(`$B2>'Calendário HH'!`$A`$367,"""",Parâmetros!`$C`$8)"
  $eq.Range('D1').Value2='Dias em semana com sobrecarga'
  $eq.Range('F2').Formula='=IF($A2="","",C2/(Parâmetros!$C$8*366/7))'
  # ---------- Calendário Visual: destaque no limite (era 70)
  $vfc=$vis.Range('J2:J55').FormatConditions
  [void]$vfc.Item(1).Modify(1,5,'=Parâmetros!$C$8')

  # ---------- Aba Proposta (foto do cenário recomendado)
  $pr=$wb.Worksheets.Add([Type]::Missing,$at)
  $pr.Name='Proposta'
  $cab=Get-Content -Path "$PSScriptRoot\..\..\proposta.csv" -Encoding UTF8 -TotalCount 1
  $csvp=Import-Csv -Path "$PSScriptRoot\..\..\proposta.csv" -Delimiter ';' -Encoding UTF8
  $nomes=$cab.TrimStart([char]0xFEFF).Split(';')
  $m=$nomes.Count
  $mat=New-Object 'object[,]' ($csvp.Count+1),$m
  for($j=0;$j -lt $m;$j++){ $mat[0,$j]=$nomes[$j] }
  $datas='Último serviço','Data atual (Próx. Serviço)','Data proposta','Certificado válido até','Base do ciclo (sistema)','Data do relatório (op. 2)'
  $nums='HH','Período (dias)','Deslocamento (semanas)'
  for($i=0;$i -lt $csvp.Count;$i++){ for($j=0;$j -lt $m;$j++){
      $v=$csvp[$i].($nomes[$j])
      if($datas -contains $nomes[$j]){ $mat[($i+1),$j]=(DataOA $v) }
      elseif($nums -contains $nomes[$j]){ $mat[($i+1),$j]=(Num $v) }
      else { $mat[($i+1),$j]=$v }
  } }
  $ult=$csvp.Count+1
  $ultcol=$pr.Cells.Item(1,$m).Address($false,$false) -replace '\d',''
  $pr.Range("A1:$ultcol$ult").Value2=$mat
  Fmt $at.Range('Q1') $pr.Range("A1:${ultcol}1")
  for($j=0;$j -lt $m;$j++){ if($datas -contains $nomes[$j]){ $pr.Columns.Item($j+1).NumberFormat='dd/mm/yyyy' } }
  [void]$pr.Range("A1:$ultcol$ult").AutoFilter()
  [void]$pr.Columns.Item(1).Resize(1,$m).EntireColumn.AutoFit()
  foreach($j in 1..$m){ if($pr.Columns.Item($j).ColumnWidth -gt 38){ $pr.Columns.Item($j).ColumnWidth=38 } }
  $pr.Rows.Item(1).RowHeight=40
  $pr.Activate(); $xl.ActiveWindow.SplitRow=1; $xl.ActiveWindow.SplitColumn=0; $xl.ActiveWindow.FreezePanes=$true; $xl.ActiveWindow.DisplayGridlines=$false
  $at.Activate()

  # ---------- Recalcula de verdade e confere
  $xl.Calculation=-4105
  $t=Get-Date; $xl.CalculateFullRebuild(); "recálculo: $((Get-Date)-$t)"
  $wb.Save()
  "salvo"
  # exporta valores para a conferência
  $sw=New-Object IO.StreamWriter($Saida,$false,[Text.Encoding]::UTF8)
  $sw.WriteLine('Sec;A;B;C;D;E')
  foreach($r in 2..55){ $sw.WriteLine("R;$($res.Cells.Item($r,1).Text);$($res.Cells.Item($r,2).Value2);$($res.Cells.Item($r,3).Value2);$($res.Cells.Item($r,4).Value2);$($res.Cells.Item($r,5).Value2)") }
  foreach($r in 2..$fim){ $sw.WriteLine("A;$($at.Cells.Item($r,2).Value2);$($at.Cells.Item($r,11).Value2);$($at.Cells.Item($r,22).Value2);$($at.Range("AC$r").Text);$($at.Range("AA$r").Text);$($at.Range("AB$r").Value2);$($at.Cells.Item($r,12).Text)") }
  $sw.WriteLine("P;C4;$($par.Range('C4').Value2);C8;$($par.Range('C8').Value2);C19=$($par.Range('C19').Value2);C20=$($par.Range('C20').Value2);D11=$($par.Range('D11').Value2);C18=$($par.Range('C18').Value2);C21=$($par.Range('C21').Value2);C22=$($par.Range('C22').Value2);C23=$($par.Range('C23').Value2);C24=$($par.Range('C24').Value2);EqC2=$($eq.Range('C2').Value2);EqD2=$($eq.Range('D2').Value2);EqF2=$($eq.Range('F2').Value2)")
  foreach($r in 2..367){ $sw.WriteLine("D;$($cal.Cells.Item($r,1).Value2);$($cal.Cells.Item($r,26).Value2);$($cal.Cells.Item($r,5).Value2)") }
  $sw.Close()
  # erros de fórmula por aba
  foreach($ws in $wb.Worksheets){ $q=0; try{ $q=$ws.UsedRange.SpecialCells(-4123,16).Count }catch{}; "erros $($ws.Name): $q" }
  "gráficos Resumo: $($res.ChartObjects().Count); conexões: $($wb.Connections.Count); CF Atividades L: $($at.Range('L2:L100').FormatConditions.Count)"
  $wb.Close($false)
} finally {
  $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl); [GC]::Collect()
}
