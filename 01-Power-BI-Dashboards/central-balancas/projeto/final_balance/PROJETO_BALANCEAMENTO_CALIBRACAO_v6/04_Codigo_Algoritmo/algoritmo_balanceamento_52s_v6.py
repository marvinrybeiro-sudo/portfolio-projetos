#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Algoritmo de Balanceamento de Rotas de Calibracao (52 Semanas - Base v3 NOVAFOLHA)
Autor: Engenharia de Manutencao & Confiabilidade
Descricao:
    Resolve o escalonamento ciclico multi-periodicidade (7, 84, 168 e 336 dias)
    para 95 atividades (35 rotas de pesos + 59 balancas + 1 atividade semanal 7 HH),
    respeitando teto semanal <= 35.0 HH, dias uteis, dia ideal da semana,
    paridade ISO (PAR/IMPAR) e precedencia metrologica (Pesos -> Balancas <= 336d).
"""

import json
import random
import numpy as np
import pandas as pd


def carregar_dados_e_restricoes(caminho_excel: str, data_inicio: str = "2026-12-14"):
    df = pd.read_excel(caminho_excel, sheet_name="Planilha1")
    start_date = pd.Timestamp(data_inicio)

    items = []
    for idx, row in df.iterrows():
        tag = str(row["Asset Number"]).strip()
        tipo = str(row["tipo atividade"]).strip()
        period = int(row["Period."])
        hh = float(row["HH"])
        ult_orig = pd.to_datetime(row["Data Último Serviço"])
        prox_orig = pd.to_datetime(row["Próx. Serviço"])
        ideal_raw = str(row["dia da semanal ideal"]).strip() if pd.notna(row["dia da semanal ideal"]) else "Livre"
        peso_link = str(row["rota dos pesos"]).strip() if pd.notna(row["rota dos pesos"]) else None
        if tipo == "peso":
            peso_link = None

        low = ideal_raw.lower()
        req_wd = None
        if "segunda" in low:
            req_wd = 0
        elif "terça" in low or "terca" in low:
            req_wd = 1
        elif "quarta" in low:
            req_wd = 2
        elif "quinta" in low:
            req_wd = 3
        elif "sexta" in low:
            req_wd = 4

        req_iso = None
        if "impar" in low or "ímpar" in low:
            req_iso = "IMPAR"
        elif "par" in low:
            req_iso = "PAR"

        valid_first_dates = []
        for offset in range(period):
            cand = start_date + pd.Timedelta(days=offset)
            if cand.weekday() > 4:
                continue
            if req_wd is not None and cand.weekday() != req_wd:
                continue
            iso_wk = cand.isocalendar()[1]
            if req_iso == "PAR" and iso_wk % 2 != 0:
                continue
            if req_iso == "IMPAR" and iso_wk % 2 != 1:
                continue
            valid_first_dates.append(cand)

        items.append({
            "idx": idx,
            "tag": tag,
            "tipo": tipo,
            "diretoria": str(row["Diretoria"]).strip(),
            "period": period,
            "hh": hh,
            "ult_orig": ult_orig,
            "prox_orig": prox_orig,
            "ideal_raw": ideal_raw,
            "peso_link": peso_link,
            "valid_first_dates": valid_first_dates,
            "first_date": valid_first_dates[0]
        })

    return items, start_date


def verificar_precedencia(items, tag_to_item, state_first) -> bool:
    for it in items:
        if it["tipo"] == "balança" and it["peso_link"]:
            p_tag = it["peso_link"]
            b_first = state_first[it["tag"]]
            p_first = state_first[p_tag]
            p_period = tag_to_item[p_tag]["period"]
            diff = (b_first - p_first).days
            if diff > 0:
                last_p = p_first + pd.Timedelta(days=(diff // p_period) * p_period)
                if last_p == b_first:
                    last_p -= pd.Timedelta(days=p_period)
            else:
                k_back = int(np.ceil((1 - diff) / p_period))
                last_p = p_first - pd.Timedelta(days=k_back * p_period)
            gap_days = (b_first - last_p).days
            if gap_days <= 0 or gap_days > 336:
                return False
    return True


def avaliar_estado(items, start_date, state_first, teto_semanal: float = 35.0):
    wk = np.zeros(52)
    dy = np.zeros(366)
    # Atividade semanal obrigatoria ROTA-CALIB-SEM-001 (7.0 HH toda quarta-feira)
    for d in range(2, 366, 7):
        dy[d] += 7.0
        if d < 364:
            wk[d // 7] += 7.0

    gap_pen = 0.0
    for it in items:
        f_dt = state_first[it["tag"]]
        p = it["period"]
        hh = it["hh"]
        d0 = (f_dt - start_date).days
        for d in range(d0, 366, p):
            dy[d] += hh
            if d < 364:
                wk[d // 7] += hh
        if it["tipo"] == "balança":
            gap_pen += abs((f_dt - it["prox_orig"]).days) / 365.0

    over_cap = np.sum(np.maximum(0.0, wk - teto_semanal)) * 10000.0
    day_over_count = np.sum(dy > 7.0)
    day_over_hh = np.sum(np.maximum(0.0, dy - 7.0))
    var_pen = np.sum((wk - np.mean(wk)) ** 2) * 2.5
    peak_pen = np.sum(wk >= teto_semanal) * 18.0
    valley_pen = np.sum(np.maximum(0.0, 28.0 - wk)) * 20.0
    custo = over_cap + var_pen + peak_pen + valley_pen + day_over_count * 12.0 + day_over_hh * 3.0 + gap_pen * 0.25
    return custo, wk, dy


def otimizar_balanceamento(caminho_excel: str, iteracoes: int = 12000, seed: int = 123):
    items, start_date = carregar_dados_e_restricoes(caminho_excel)
    tag_to_item = {it["tag"]: it for it in items}

    # Alocacao inicial viavel respeitando precedencia
    state = {}
    for it in items:
        if it["tipo"] == "peso":
            state[it["tag"]] = it["valid_first_dates"][0]
    for it in items:
        if it["tipo"] == "balança":
            for cand in it["valid_first_dates"]:
                state[it["tag"]] = cand
                if verificar_precedencia(items, tag_to_item, state):
                    break

    best_score, best_wk, best_dy = avaliar_estado(items, start_date, state)
    random.seed(seed)

    for _ in range(iteracoes):
        it = random.choice(items)
        if len(it["valid_first_dates"]) <= 1:
            continue
        old_dt = state[it["tag"]]
        cand_dt = random.choice(it["valid_first_dates"])
        if cand_dt == old_dt:
            continue
        state[it["tag"]] = cand_dt
        if not verificar_precedencia(items, tag_to_item, state):
            state[it["tag"]] = old_dt
            continue
        sc, wk, dy = avaliar_estado(items, start_date, state)
        if sc <= best_score and np.max(wk) <= 35.0:
            best_score, best_wk, best_dy = sc, wk, dy
        else:
            state[it["tag"]] = old_dt

    resultado = {}
    for it in items:
        f_dt = state[it["tag"]]
        u_dt = f_dt - pd.Timedelta(days=it["period"])
        resultado[it["tag"]] = {
            "ult_sug": u_dt.strftime("%Y-%m-%d"),
            "prox_sug": f_dt.strftime("%Y-%m-%d")
        }
    return resultado, best_wk, best_dy


if __name__ == "__main__":
    sol, wk, dy = otimizar_balanceamento("../02_Bases_Dados/v3 NOVAFOLHA DE DADOS ATV.xlsx")
    print(f"Total HH 52 semanas: {wk.sum():.1f} | Media: {wk.mean():.2f} | Min: {wk.min():.1f} | Max: {wk.max():.1f}")
    with open("resultado_balanceamento_v6.json", "w", encoding="utf-8") as f:
        json.dump(sol, f, indent=2)
