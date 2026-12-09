param([string]$Arq,[string]$Dir)
$ErrorActionPreference='Stop'
$xl=New-Object -ComObject Excel.Application
try{
 $xl.Visible=$false;$xl.DisplayAlerts=$false;$xl.AskToUpdateLinks=$false;$xl.AutomationSecurity=3
 $wb=$xl.Workbooks.Open($Arq,0,$true)
 $itens=@(@(3,'B2:H34','par'),@(4,'A1:AF24','ativ'),@(5,'A1:S24','prop'),@(10,'A1:U30','res'),@(7,'A1:J30','vis'))
 foreach($i in $itens){
  $ws=$wb.Worksheets.Item($i[0])
  "$($i[2]) => aba $($ws.Name)"
  $ws.PageSetup.PrintArea=$i[1]
  $ws.PageSetup.Zoom=$false; $ws.PageSetup.FitToPagesWide=1; $ws.PageSetup.FitToPagesTall=1; $ws.PageSetup.Orientation=2
  $ws.ExportAsFixedFormat(0,"$Dir\$($i[2]).pdf")
 }
 $wb.Close($false)
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl); [GC]::Collect() }
