param([string]$Arq,[string]$Dir)
$xl=New-Object -ComObject Excel.Application
try{ $xl.Visible=$false;$xl.DisplayAlerts=$false;$xl.AskToUpdateLinks=$false;$xl.AutomationSecurity=3
 $wb=$xl.Workbooks.Open($Arq,0,$true); $ws=$wb.Worksheets.Item(10); $ws.Name
 [void]$ws.ChartObjects(1).Chart.Export("$Dir\grafico.png"); $wb.Close($false)
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl); [GC]::Collect() }
