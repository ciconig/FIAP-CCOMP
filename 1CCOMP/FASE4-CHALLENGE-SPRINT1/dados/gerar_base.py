#!/usr/bin/env python3
"""Gera a base de dados simulada do CMA (Challenge Motiva, Sprint 1).

Uso:  python3 gerar_base.py

Grava, na mesma pasta:
  ativos.csv       cadastro dos 18 equipamentos
  ocorrencias.csv  falhas, manutenções e inspeções de 12 meses
  historico.csv    resumo mensal de cada equipamento, calculado a partir das ocorrências

A semente é fixa: rodar de novo produz exatamente os mesmos arquivos.
Todos os valores são simulados. Nenhum dado é da Motiva.
"""
import calendar
import csv
import math
import os
import random
from datetime import date, timedelta

SEMENTE = 2026
INICIO = date(2025, 12, 1)       # primeiro dia do período simulado
MESES = 12                       # dez/2025 a nov/2026
FIM = date(2026, 11, 30)         # data de referência do cadastro

# Como cada cenário se comporta. Os valores são (no primeiro mês, no último mês) e
# crescem em linha reta entre os dois: é isso que cria a degradação ao longo do tempo.
CENARIOS = {
    #              falhas por mês   alarmes por mês   horas por reparo
    "normal":     ((0.06, 0.06),    (2, 2),           (3, 3)),
    "degradacao": ((0.15, 1.75),    (3, 19),          (4, 14)),
    "critico":    ((1.80, 3.00),    (18, 30),         (20, 40)),
}

# Trechos usados só para dar localização aos ativos: (km, latitude, longitude) do
# começo e do fim. As coordenadas são aproximadas e saem por interpolação entre os dois.
RODOVIAS = {
    "SP-348": ((13, -23.50, -46.75), (173, -22.48, -47.45)),
    "SP-330": ((11, -23.50, -46.74), (100, -22.90, -47.10)),
}

FALHAS = {
    "CFTV": ["perda do sinal de vídeo", "falha na fonte de alimentação",
             "imagem degradada (lente suja ou fora de foco)", "falha de comunicação com o CCO"],
    "PMV": ["módulos de LED apagados", "falha de comunicação com o CCO",
            "falha na fonte de alimentação", "mensagem não atualiza"],
    "SAT": ["laço indutivo sem leitura", "contagem de veículos inconsistente",
            "falha de comunicação com o CCO"],
    "SCA": ["sensor de chuva sem leitura", "anemômetro travado",
            "falha no registrador de dados", "sensor de visibilidade sujo"],
    "Callbox": ["sem tom de chamada", "bateria com carga baixa",
                "botão de emergência não responde", "painel solar sem geração"],
}

INSPECAO = {
    "normal": ["sem anomalias"],
    "degradacao": ["sem anomalias", "desgaste observado", "desgaste observado", "reparo recomendado"],
    "critico": ["reparo recomendado", "substituição recomendada"],
}

# id, tipo, rodovia, km, sentido, local, criticidade, instalação, cenário, observação
# A criticidade é o impacto de ficar sem o equipamento naquele ponto, não a condição dele.
ATIVOS = [
    ("CFTV-001", "CFTV", "SP-348", 23, "norte", "trecho urbano de tráfego intenso", "alta", "2019-03-11", "normal", ""),
    ("CFTV-002", "CFTV", "SP-348", 48, "sul", "serra, sujeito a neblina", "alta", "2017-08-02", "degradacao", ""),
    ("CFTV-003", "CFTV", "SP-330", 62, "norte", "trecho rural", "baixa", "2021-05-20", "normal", ""),
    ("CFTV-004", "CFTV", "SP-330", 26, "sul", "acesso a marginal", "média", "2016-11-07", "critico", ""),
    ("CFTV-005", "CFTV", "SP-348", 95, "norte", "praça de pedágio", "média", "2020-02-17", "normal", "muitos_alarmes"),
    ("PMV-001", "PMV", "SP-348", 30, "norte", "antes de saída para rota alternativa", "alta", "2018-06-25", "normal", ""),
    ("PMV-002", "PMV", "SP-348", 52, "sul", "serra, sujeito a neblina", "alta", "2015-09-14", "critico", "fora_de_operacao"),
    ("PMV-003", "PMV", "SP-330", 38, "norte", "trecho urbano", "média", "2019-10-01", "degradacao", ""),
    ("PMV-004", "PMV", "SP-330", 88, "sul", "trecho rural", "baixa", "2022-01-12", "normal", ""),
    ("SAT-001", "SAT", "SP-348", 40, "norte", "trecho de tráfego intenso", "média", "2018-04-09", "normal", ""),
    ("SAT-002", "SAT", "SP-330", 55, "sul", "trecho rural", "baixa", "2016-07-18", "degradacao", ""),
    ("SAT-003", "SAT", "SP-348", 120, "norte", "trecho rural", "baixa", "2021-09-06", "normal", ""),
    ("SCA-001", "SCA", "SP-348", 50, "sul", "serra, sujeito a neblina", "alta", "2017-12-04", "normal", ""),
    ("SCA-002", "SCA", "SP-330", 72, "norte", "baixada sujeita a alagamento", "média", "2018-02-26", "degradacao", ""),
    ("SCA-003", "SCA", "SP-348", 150, "sul", "trecho rural", "baixa", "2020-08-10", "normal", ""),
    ("CBX-001", "Callbox", "SP-348", 49, "sul", "serra, sem sinal de celular", "alta", "2016-05-23", "degradacao", ""),
    ("CBX-002", "Callbox", "SP-330", 80, "norte", "trecho rural", "baixa", "2014-10-13", "critico", ""),
    ("CBX-003", "Callbox", "SP-348", 110, "norte", "trecho rural", "média", "2019-07-29", "normal", ""),
]


def poisson(media):
    """Sorteia uma contagem (0, 1, 2…) cuja média é `media`. Método de Knuth."""
    limite, k, p = math.exp(-media), 0, 1.0
    while True:
        p *= random.random()
        if p <= limite:
            return k
        k += 1


def entre(faixa, t):
    """Valor entre o começo e o fim da faixa; t vai de 0 (primeiro mês) a 1 (último)."""
    return faixa[0] + (faixa[1] - faixa[0]) * t


def meses_do_periodo():
    ano, mes = INICIO.year, INICIO.month
    for _ in range(MESES):
        yield ano, mes
        ano, mes = (ano + 1, 1) if mes == 12 else (ano, mes + 1)


def coordenada(rodovia, km):
    (km0, lat0, lon0), (km1, lat1, lon1) = RODOVIAS[rodovia]
    f = (km - km0) / (km1 - km0)
    return round(lat0 + (lat1 - lat0) * f, 5), round(lon0 + (lon1 - lon0) * f, 5)


def simular(ativo):
    """Devolve (ocorrencias, alarmes_por_mes, ultima_preventiva_antes) de um equipamento."""
    ident, tipo, *_, cenario, obs = ativo
    falhas, alarmes, reparo = CENARIOS[cenario]
    ocorrencias, alarmes_mes = [], []

    # Preventiva a cada 6 meses. Os críticos estão com ela vencida: a última foi antes do período.
    atraso = random.randint(240, 330) if cenario == "critico" else random.randint(20, 150)
    ultima_antes = INICIO - timedelta(days=atraso)
    if cenario != "critico":
        d = ultima_antes + timedelta(days=182)
        while d <= FIM:
            if d >= INICIO:
                ocorrencias.append((d, "manutencao_preventiva", "revisão programada", 2.0))
            d += timedelta(days=182)

    # Inspeção de rotina a cada 3 meses, com o mês inicial variando por equipamento.
    desloc = random.randrange(3)
    for i, (ano, mes) in enumerate(meses_do_periodo()):
        t = i / (MESES - 1)
        dias = calendar.monthrange(ano, mes)[1]
        if i % 3 == desloc:
            dia = date(ano, mes, random.randint(1, dias))
            ocorrencias.append((dia, "inspecao", random.choice(INSPECAO[cenario]), 1.0))

        media_alarmes = 14 if obs == "muitos_alarmes" else entre(alarmes, t)
        alarmes_mes.append(poisson(media_alarmes))

        for _ in range(poisson(entre(falhas, t))):
            dia = date(ano, mes, random.randint(1, dias))
            # duração sorteada em torno da média do cenário, em passos de meia hora
            horas = round(random.uniform(0.5, 1.5) * entre(reparo, t) * 2) / 2
            ocorrencias.append((dia, "falha", random.choice(FALHAS[tipo]), horas))
            conserto = dia + timedelta(days=int(horas // 24))
            if conserto <= FIM:
                ocorrencias.append((conserto, "manutencao_corretiva", "reparo após falha", horas))

    if obs == "fora_de_operacao":
        # Falha ainda aberta na data de referência: sem registro de conserto.
        inicio = FIM - timedelta(days=4)
        horas = 24.0 * ((FIM - inicio).days + 1)
        ocorrencias.append((inicio, "falha", "painel apagado, aguardando peça", horas))

    ocorrencias.sort(key=lambda o: (o[0], o[1]))
    return ocorrencias, alarmes_mes, ultima_antes


def resumo_mensal(ident, ocorrencias, alarmes_mes, ultima_preventiva):
    """Uma linha por mês, calculada só a partir das ocorrências do equipamento."""
    linhas = []
    for i, (ano, mes) in enumerate(meses_do_periodo()):
        dias = calendar.monthrange(ano, mes)[1]
        horas_mes = dias * 24
        do_mes = [o for o in ocorrencias if (o[0].year, o[0].month) == (ano, mes)]
        falhas = [o for o in do_mes if o[1] == "falha"]
        parado = min(sum(o[3] for o in falhas), horas_mes)
        fim_mes = date(ano, mes, dias)
        for o in ocorrencias:
            if o[1] == "manutencao_preventiva" and o[0] <= fim_mes:
                ultima_preventiva = max(ultima_preventiva, o[0])
        linhas.append({
            "ativo_id": ident,
            "mes": f"{ano}-{mes:02d}",
            "horas_mes": horas_mes,
            "horas_indisponivel": parado,
            "disponibilidade_pct": round(100 * (1 - parado / horas_mes), 1),
            "alarmes": alarmes_mes[i],
            "falhas": len(falhas),
            "horas_reparo_media": round(parado / len(falhas), 1) if falhas else 0.0,
            "dias_desde_preventiva": (fim_mes - ultima_preventiva).days,
        })
    return linhas


def estado_final(ocorrencias, obs):
    """Estado na data de referência: falha aberta, ou duas ou mais falhas nos últimos 30 dias."""
    if obs == "fora_de_operacao":
        return "fora de operação"
    recentes = [o for o in ocorrencias if o[1] == "falha" and (FIM - o[0]).days < 30]
    return "operando com restrição" if len(recentes) >= 2 else "operando"


def gravar(nome, campos, linhas):
    caminho = os.path.join(os.path.dirname(os.path.abspath(__file__)), nome)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)


def main():
    random.seed(SEMENTE)
    cadastro, historico, registros = [], [], []
    for ativo in ATIVOS:
        ident, tipo, rodovia, km, sentido, local, criticidade, instalacao, cenario, obs = ativo
        ocorrencias, alarmes_mes, ultima_antes = simular(ativo)
        lat, lon = coordenada(rodovia, km)
        cadastro.append({
            "ativo_id": ident, "tipo": tipo, "rodovia": rodovia, "km": km, "sentido": sentido,
            "local": local, "latitude": lat, "longitude": lon, "data_instalacao": instalacao,
            "criticidade": criticidade, "estado_operacional": estado_final(ocorrencias, obs),
            "cenario_simulado": cenario,
        })
        historico += resumo_mensal(ident, ocorrencias, alarmes_mes, ultima_antes)
        registros += [(d, ident, t, desc, h) for d, t, desc, h in ocorrencias]

    registros.sort(key=lambda r: (r[0], r[1]))
    ocorrencias_csv = [
        {"ocorrencia_id": f"OC-{n:04d}", "ativo_id": ident, "data": d.isoformat(),
         "tipo": t, "descricao": desc, "duracao_h": h}
        for n, (d, ident, t, desc, h) in enumerate(registros, 1)
    ]

    gravar("ativos.csv", list(cadastro[0]), cadastro)
    gravar("historico.csv", list(historico[0]), historico)
    gravar("ocorrencias.csv", list(ocorrencias_csv[0]), ocorrencias_csv)

    # Conferência: as falhas do resumo mensal têm de bater com as ocorrências.
    assert sum(h["falhas"] for h in historico) == sum(o["tipo"] == "falha" for o in ocorrencias_csv)

    print(f"{len(cadastro)} ativos, {len(historico)} linhas de histórico, {len(ocorrencias_csv)} ocorrências\n")
    print(f"{'ativo':9} {'cenário':11} {'crit.':6} {'disp. 1º mês':>12} {'disp. último':>12} {'falhas':>7} {'alarmes':>8}  estado")
    for a in cadastro:
        h = [x for x in historico if x["ativo_id"] == a["ativo_id"]]
        print(f"{a['ativo_id']:9} {a['cenario_simulado']:11} {a['criticidade']:6} "
              f"{h[0]['disponibilidade_pct']:>11}% {h[-1]['disponibilidade_pct']:>11}% "
              f"{sum(x['falhas'] for x in h):>7} {sum(x['alarmes'] for x in h):>8}  {a['estado_operacional']}")


if __name__ == "__main__":
    main()
