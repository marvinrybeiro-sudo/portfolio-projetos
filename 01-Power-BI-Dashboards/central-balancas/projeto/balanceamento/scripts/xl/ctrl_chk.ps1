param([string]$Arq,[string]$Saida)
$ErrorActionPreference='Stop'
$xl=New-Object -ComObject Excel.Application
try{ $xl.Visible=$false;$xl.DisplayAlerts=$false;$xl.AskToUpdateLinks=$false;$xl.AutomationSecurity=3
 $wb=$xl.Workbooks.Open($Arq,0,$true)
 $ws=$wb.Worksheets.Item('ATIVIDADES'); $lo=$ws.ListObjects.Item('tb_atividades')
 "tabela $($lo.Range.Address()) colunas $($lo.ListColumns.Count): " + (($lo.ListColumns|%{$_.Name}) -join ' | ')
 "M1 fmt cabecalho vs L1: $($ws.Range('M1').Interior.ColorIndex)/$($ws.Range('L1').Interior.ColorIndex); M2 fmt $($ws.Range('M2').NumberFormat) J2 fmt $($ws.Range('J2').NumberFormat); autofilter $($ws.AutoFilterMode)"
 $e=0; foreach($w in $wb.Worksheets){ try{ $e+=$w.UsedRange.SpecialCells(-4123,16).Count }catch{} }; "erros de fórmula no arquivo: $e"
 $sw=New-Object IO.StreamWriter($Saida,$false,[Text.Encoding]::UTF8)
 foreach($r in 2..96){ $sw.WriteLine("$($ws.Cells.Item($r,1).Value2);$($ws.Cells.Item($r,8).Value2);$($ws.Cells.Item($r,3).Value2);$($ws.Cells.Item($r,10).Value2);$($ws.Cells.Item($r,13).Value2);$($ws.Cells.Item($r,14).Value2);$($ws.Cells.Item($r,13).Text)") }
 $sw.Close(); $wb.Close($false)
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl); [GC]::Collect() }
