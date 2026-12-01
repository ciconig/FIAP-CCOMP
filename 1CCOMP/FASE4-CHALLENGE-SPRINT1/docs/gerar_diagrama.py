#!/usr/bin/env python3
"""Desenha o diagrama de arquitetura do CMA em SVG.  Uso: python3 gerar_diagrama.py
Depois: rsvg-convert -z 2 arquitetura-cma.svg -o arquitetura-cma.png"""
import os

L, FONTE = 1120, "DejaVu Sans, Arial, sans-serif"
CAMADAS = [  # título, cor de fundo, cor da borda, caixas (título, linhas de texto)
    ("1. Fontes de dados", "#eef3f8", "#5b7a99", [
        ("Equipamentos em campo", ["CFTV, PMV, SAT, SCA e Callbox", "enviam estado e alarmes"]),
        ("Registros de manutenção", ["falhas, reparos, preventivas", "e inspeções"]),
        ("Cadastro de ativos", ["tipo, localização, instalação", "e criticidade"]),
    ]),
    ("2. Aquisição", "#eef6f1", "#4f8a68", [
        ("Coleta e validação", ["recebe os registros, confere campos e datas,", "descarta duplicados e padroniza os nomes"]),
    ]),
    ("3. Organização", "#f6f3ea", "#9a7f3a", [
        ("Base do CMA", ["cadastro  ·  ocorrências  ·  histórico mensal", "busca por identificador, ordenação por indicador"]),
    ]),
    ("4. Análise e decisão", "#f4eef7", "#7a5a95", [
        ("Índice de saúde", ["nota de 0 a 100", "por equipamento"]),
        ("Tendência", ["regressão linear do índice:", "quando cruza o limite"]),
        ("Diagnóstico e prioridade", ["índice × criticidade →", "ação recomendada"]),
    ]),
    ("5. Apresentação", "#f8eeee", "#a05a5a", [
        ("Painel operacional", ["tendências, comparação dos índices", "e mapa dos ativos"]),
        ("Fila de manutenção", ["monitorar, inspecionar,", "programar ou priorizar"]),
    ]),
]
ALT_CAMADA, VAO, MARGEM, ALT_CAIXA = 150, 46, 30, 86

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")

def main():
    p, centros = [], []
    y = 70
    for titulo, fundo, borda, caixas in CAMADAS:
        p.append(f'<rect x="{MARGEM}" y="{y}" width="{L - 2 * MARGEM}" height="{ALT_CAMADA}" rx="12" fill="{fundo}" stroke="{borda}" stroke-width="1.5"/>')
        p.append(f'<text x="{MARGEM + 18}" y="{y + 28}" font-size="16" font-weight="bold" fill="{borda}">{esc(titulo)}</text>')
        util = L - 2 * MARGEM - 40
        larg = min(420, (util - 30 * (len(caixas) - 1)) / len(caixas))
        total = larg * len(caixas) + 30 * (len(caixas) - 1)
        x = (L - total) / 2
        linha = []
        for nome, texto in caixas:
            cy = y + 44
            p.append(f'<rect x="{x:.0f}" y="{cy}" width="{larg:.0f}" height="{ALT_CAIXA}" rx="8" fill="#ffffff" stroke="{borda}" stroke-width="1.5"/>')
            p.append(f'<text x="{x + larg / 2:.0f}" y="{cy + 26}" font-size="15" font-weight="bold" text-anchor="middle" fill="#1f2933">{esc(nome)}</text>')
            for i, t in enumerate(texto):
                p.append(f'<text x="{x + larg / 2:.0f}" y="{cy + 48 + i * 18}" font-size="13" text-anchor="middle" fill="#3e4c59">{esc(t)}</text>')
            linha.append((x, x + larg / 2, x + larg, cy, cy + ALT_CAIXA))
            x += larg + 30
        centros.append(linha)
        y += ALT_CAMADA + VAO
    altura = y - VAO + 40

    def seta(x1, y1, x2, y2, rotulo="", dx=10):
        p.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#52606d" stroke-width="2" marker-end="url(#ponta)"/>')
        if rotulo:
            p.append(f'<text x="{(x1 + x2) / 2 + dx:.0f}" y="{(y1 + y2) / 2 + 5:.0f}" font-size="12" fill="#52606d">{esc(rotulo)}</text>')

    f, aq, base, an, ap = centros
    for c in f:                                    # fontes → coleta
        seta(c[1], c[4], aq[0][1] + (c[1] - L / 2) * 0.35, aq[0][3] - 3)
    seta(aq[0][1], aq[0][4], base[0][1], base[0][3] - 3, "registros conferidos")
    seta(base[0][1] - 150, base[0][4], an[0][1], an[0][3] - 3, "histórico", -70)
    seta(base[0][1] + 150, base[0][4], an[2][1], an[2][3] - 3, "criticidade", 14)
    seta(an[0][2], an[0][3] + 43, an[1][0] - 3, an[1][3] + 43)      # índice → tendência
    seta(an[1][2], an[1][3] + 43, an[2][0] - 3, an[2][3] + 43)      # tendência → diagnóstico
    seta(an[1][1], an[1][4], ap[0][1] + 60, ap[0][3] - 3, "índices e previsão", -125)
    seta(an[2][1], an[2][4], ap[1][1] + 40, ap[1][3] - 3, "prioridades", 12)
    # manutenção feita volta como novo registro
    xr, y0, y1 = L - MARGEM + 22, ap[1][3] + 43, f[1][3] - 24
    p.append(f'<path d="M {ap[1][2]:.0f} {y0} H {xr} V {y1} H {f[1][1]:.0f} V {f[1][3] - 3}" fill="none" stroke="#52606d" stroke-width="2" stroke-dasharray="6 5" marker-end="url(#ponta)"/>')
    p.append(f'<text x="{f[1][1] + 12:.0f}" y="{y1 - 8}" font-size="12" fill="#52606d">a manutenção executada volta como novo registro</text>')

    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{L + 40}" height="{altura}" viewBox="0 0 {L + 40} {altura}" font-family="{FONTE}">'
           '<defs><marker id="ponta" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 z" fill="#52606d"/></marker></defs>'
           f'<rect width="100%" height="100%" fill="#ffffff"/>'
           f'<text x="{MARGEM}" y="34" font-size="20" font-weight="bold" fill="#1f2933">Arquitetura do Centro Inteligente de Monitoramento de Ativos (CMA)</text>'
           + "".join(p) + "</svg>")
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "arquitetura-cma.svg"), "w", encoding="utf-8").write(svg)

if __name__ == "__main__":
    main()
