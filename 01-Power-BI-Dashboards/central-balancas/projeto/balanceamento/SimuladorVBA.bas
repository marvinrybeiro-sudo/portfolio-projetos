
Attribute VB_Name = "ModSimulador"
' Módulo VBA do Simulador de Balanceamento
' Central de Balanças — EMPRESAX

Sub AtualizarHorizonte()
    ' Recalcula o calendário quando os parâmetros mudam.
    ' Como o workbook é gerado por Python, o ideal é regerar.
    MsgBox "Para recalcular com novos parâmetros, rode o script:" & vbCrLf & _
           "python -I balanceamento/scripts/gerar_simulador.py" & vbCrLf & vbCrLf & _
           "Ou altere os valores na aba Parâmetros e use ImportarCSV.", _
           vbInformation, "Simulador de Balanceamento"
End Sub

Sub ImportarCSV()
    Dim fd As FileDialog
    Dim csvPath As String

    Set fd = Application.FileDialog(msoFileDialogFilePicker)
    fd.Title = "Selecione o CSV do cenário"
    fd.Filters.Clear
    fd.Filters.Add "Arquivo CSV", "*.csv"

    If fd.Show = -1 Then
        csvPath = fd.SelectedItems(1)

        ' Limpa a aba Dados
        Dim wsDados As Worksheet
        Set wsDados = ThisWorkbook.Sheets("Dados")
        wsDados.Cells.Clear

        ' Importa o CSV
        Dim qt As QueryTable
        Set qt = wsDados.QueryTables.Add( _
            Connection:="TEXT;" & csvPath, _
            Destination:=wsDados.Range("A1"))

        With qt
            .TextFileParseType = xlDelimited
            .TextFileSemicolonDelimiter = True
            .TextFileCommaDelimiter = False
            .TextFileDecimalSeparator = "."
            .TextFileTextQualifier = xlTextQualifierDoubleQuote
            .Refresh BackgroundQuery:=False
            .Delete
        End With

        MsgBox "CSV importado com sucesso!" & vbCrLf & _
               "Para recalcular o painel, regere o workbook com o script Python.", _
               vbInformation, "Importação"
    End If
End Sub
