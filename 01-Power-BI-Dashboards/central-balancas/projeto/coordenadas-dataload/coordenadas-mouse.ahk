#Requires AutoHotkey v2.0
#SingleInstance Force

; F8  = mostra/oculta a caixa com as coordenadas ao lado do cursor
; F9  = copia "*ML(X,Y)" atual para a area de transferencia
; Esc = fecha o script (so com a caixa visivel)

CoordMode "Mouse", "Screen"
CoordMode "ToolTip", "Screen"

ativo := false

F8:: {
    global ativo
    ativo := !ativo
    if ativo
        SetTimer Atualiza, 15
    else {
        SetTimer Atualiza, 0
        ToolTip
    }
}

F9:: {
    MouseGetPos &x, &y
    A_Clipboard := "*ML(" x "," y ")"
}

#HotIf ativo
Esc::ExitApp
#HotIf

Atualiza() {
    MouseGetPos &x, &y
    ; caixa 20 px a direita e 25 px abaixo do cursor
    ToolTip "X: " x "`nY: " y, x + 20, y + 25
}
