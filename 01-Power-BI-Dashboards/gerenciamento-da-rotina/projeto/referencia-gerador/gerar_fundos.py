"""Gera as 6 imagens de fundo com o menu lateral (deneb/fundos/menu-<página>.png, 3200 x 1800 = 2x da página).

Protótipo aprovado em 25/11/2026 (prototipos/v3-programacao/lateral.js): lateral #0057A5 de 220 px, item ativo vazado para o fundo da página
(#F3F7F9) com cantos côncavos de 20 px, ícones de traço 24 px e rótulos Arial negrito 16 px. Os botões nativos transparentes vêm de gerar_pagina.py.
Uso:  python -I deneb/gerar_fundos.py     (requer vl-convert-python; só ao mudar o menu; gerar_pagina.py copia os PNG para o relatório)
"""
import pathlib

PASTA = pathlib.Path(__file__).resolve().parent / "fundos"
AZUL, FUNDO = "#0057A5", "#F3F7F9"
LATERAL, TOPO, PASSO, ALT, XL, R, r = 220, 120, 60, 52, 12, 20, 12
ITENS = [
    ("inicio", ["Início"], '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9v11h5v-6h4v6h5V9"/>'),
    ("visao", ["Visão", "Operacional"], '<path d="M10 10V5a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1v5"/><path d="M14 6a6 6 0 0 1 6 6v3"/><path d="M4 15v-3a6 6 0 0 1 6-6"/><rect x="2" y="15" width="20" height="4" rx="1"/>'),
    ("horizonte", ["Horizonte de", "Atividades"], '<path d="M2 19h20"/><path d="M6.5 19a5.5 5.5 0 0 1 11 0"/><path d="M12 6v3"/><path d="M4.9 10.4 6.8 12"/><path d="M19.1 10.4 17.2 12"/>'),
    ("eam", ["Atividades eAM"], '<rect x="8" y="2" width="8" height="4" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="M9 12h6"/><path d="M9 16h6"/>'),
    ("programacao", ["Programação", "semanal"], '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M3 9h18"/><path d="M8 2v4"/><path d="M16 2v4"/><path d="M8 13h.01"/><path d="M12 13h.01"/><path d="M16 13h.01"/><path d="M8 17h.01"/><path d="M12 17h.01"/>'),
    ("ajuda", ["Como usar"], '<circle cx="12" cy="12" r="9.5"/><path d="M9.1 9.2a3 3 0 0 1 5.8 1c0 2-2.9 2.6-2.9 2.6"/><path d="M12 17h.01"/>'),
]


def svg(ativo):
    y0 = TOPO + ativo * PASSO
    y1 = y0 + ALT
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900"><rect width="1600" height="900" fill="{FUNDO}"/>',
         f'<path fill="{AZUL}" d="M0 0H{LATERAL}V{y0 - R}A{R} {R} 0 0 1 {LATERAL - R} {y0}H{XL + r}A{r} {r} 0 0 0 {XL} {y0 + r}V{y1 - r}'
         f'A{r} {r} 0 0 0 {XL + r} {y1}H{LATERAL - R}A{R} {R} 0 0 1 {LATERAL} {y1 + R}V900H0Z"/>']
    for i, (_, linhas, icone) in enumerate(ITENS):
        cor = AZUL if i == ativo else "#FFFFFF"
        y = TOPO + i * PASSO
        p.append(f'<g transform="translate(20 {y + 14})" fill="none" stroke="{cor}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{icone}</g>')
        for k, linha in enumerate(linhas):
            base = y + 26 + 5.5 + (k - (len(linhas) - 1) / 2) * 18
            p.append(f'<text x="60" y="{base}" font-family="Arial" font-weight="bold" font-size="16" fill="{cor}">{linha}</text>')
    return "".join(p) + "</svg>"


if __name__ == "__main__":
    import vl_convert as vlc
    PASTA.mkdir(exist_ok=True)
    for i, (nome, _, _) in enumerate(ITENS):
        (PASTA / f"menu-{nome}.png").write_bytes(vlc.svg_to_png(svg(i), scale=2, ppi=72))
        print("gravado", f"fundos/menu-{nome}.png")
