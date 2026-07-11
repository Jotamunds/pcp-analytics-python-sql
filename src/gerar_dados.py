"""Gera bases fictícias e determinísticas para o projeto PCP Analytics."""
from __future__ import annotations

from pathlib import Path
import argparse
import numpy as np
import pandas as pd

try:
    from .config import RAW_DIR, RANDOM_SEED, REFERENCE_DATE
except ImportError:
    from config import RAW_DIR, RANDOM_SEED, REFERENCE_DATE


def _datas_aleatorias(rng: np.random.Generator, inicio: str, fim: str, n: int) -> pd.Series:
    inicio_ts = pd.Timestamp(inicio)
    fim_ts = pd.Timestamp(fim)
    dias = (fim_ts - inicio_ts).days
    return pd.Series(inicio_ts + pd.to_timedelta(rng.integers(0, dias + 1, size=n), unit="D"))


def gerar_ordens(rng: np.random.Generator, n: int = 620) -> pd.DataFrame:
    centros = ["CT-CORTE", "CT-USINAGEM", "CT-ESTAMPARIA", "CT-PINTURA", "CT-MONTAGEM", "CT-EMBALAGEM"]
    produtos = [f"PRD-{i:03d}" for i in range(1, 31)]

    criacao = _datas_aleatorias(rng, "2025-01-01", "2026-05-31", n)
    espera_inicio = rng.integers(0, 8, size=n)
    duracao_planejada = rng.integers(2, 16, size=n)
    inicio_plan = criacao + pd.to_timedelta(espera_inicio, unit="D")
    fim_plan = inicio_plan + pd.to_timedelta(duracao_planejada, unit="D")

    status = rng.choice(
        ["concluida", "em_producao", "atrasada", "planejada"],
        size=n,
        p=[0.70, 0.11, 0.12, 0.07],
    )

    quantidade_planejada = rng.integers(40, 1001, size=n)
    quantidade_realizada = np.zeros(n, dtype=int)
    inicio_real = pd.Series(pd.NaT, index=range(n), dtype="datetime64[ns]")
    fim_real = pd.Series(pd.NaT, index=range(n), dtype="datetime64[ns]")

    for i, st in enumerate(status):
        atraso_inicio = int(rng.integers(-1, 5))
        inicio_real.iloc[i] = inicio_plan.iloc[i] + pd.Timedelta(days=atraso_inicio)

        if st == "concluida":
            atraso_fim = int(rng.choice(
                np.arange(-4, 13),
                p=[0.04,0.06,0.10,0.18,0.28,0.10,0.07,0.05,0.035,0.025,0.02,0.015,0.01,0.007,0.004,0.002,0.002]
            ))
            fim_real.iloc[i] = fim_plan.iloc[i] + pd.Timedelta(days=atraso_fim)
            realizacao = rng.normal(0.99, 0.045)
            quantidade_realizada[i] = max(0, int(round(quantidade_planejada[i] * realizacao)))
        elif st == "em_producao":
            progresso = rng.uniform(0.20, 0.88)
            quantidade_realizada[i] = int(round(quantidade_planejada[i] * progresso))
            # Posiciona ordens em produção próximas da data de referência.
            alvo_fim = pd.Timestamp(REFERENCE_DATE) + pd.Timedelta(days=int(rng.integers(-5, 21)))
            deslocamento = alvo_fim - fim_plan.iloc[i]
            criacao.iloc[i] += deslocamento
            inicio_plan.iloc[i] += deslocamento
            fim_plan.iloc[i] += deslocamento
            inicio_real.iloc[i] = inicio_plan.iloc[i] + pd.Timedelta(days=max(0, atraso_inicio))
        elif st == "atrasada":
            progresso = rng.uniform(0.05, 0.72)
            quantidade_realizada[i] = int(round(quantidade_planejada[i] * progresso))
            # Mantém atrasos em aberto entre 1 e 90 dias, evitando casos irreais de vários anos.
            alvo_fim = pd.Timestamp(REFERENCE_DATE) - pd.Timedelta(days=int(rng.integers(1, 91)))
            deslocamento = alvo_fim - fim_plan.iloc[i]
            criacao.iloc[i] += deslocamento
            inicio_plan.iloc[i] += deslocamento
            fim_plan.iloc[i] += deslocamento
            inicio_real.iloc[i] = inicio_plan.iloc[i] + pd.Timedelta(days=max(0, atraso_inicio))
        else:  # planejada
            quantidade_realizada[i] = 0
            inicio_real.iloc[i] = pd.NaT
            alvo_inicio = pd.Timestamp(REFERENCE_DATE) + pd.Timedelta(days=int(rng.integers(1, 46)))
            deslocamento = alvo_inicio - inicio_plan.iloc[i]
            criacao.iloc[i] += deslocamento
            inicio_plan.iloc[i] += deslocamento
            fim_plan.iloc[i] += deslocamento

    df = pd.DataFrame({
        "ordem_id": [f"OP-{i:05d}" for i in range(1, n + 1)],
        "produto_id": rng.choice(produtos, size=n),
        "centro_trabalho": rng.choice(centros, size=n, p=[0.12,0.18,0.16,0.12,0.28,0.14]),
        "data_criacao": criacao,
        "data_planejada_inicio": inicio_plan,
        "data_planejada_fim": fim_plan,
        "data_real_inicio": inicio_real,
        "data_real_fim": fim_real,
        "quantidade_planejada": quantidade_planejada,
        "quantidade_realizada": quantidade_realizada,
        "status": status,
    })
    return df.sort_values("data_criacao").reset_index(drop=True)


def gerar_apontamentos(rng: np.random.Generator, ordens: pd.DataFrame) -> pd.DataFrame:
    motivos = [
        "Falta de material", "Quebra de máquina", "Reprogramação da produção",
        "Problema de qualidade", "Falta de mão de obra", "Ferramental indisponível", "Outros"
    ]
    probabilidades = [0.32, 0.22, 0.15, 0.12, 0.09, 0.07, 0.03]
    observacoes = {
        "Falta de material": "Componente não disponível no momento da programação.",
        "Quebra de máquina": "Equipamento aguardando manutenção corretiva.",
        "Reprogramação da produção": "Prioridade alterada devido à demanda urgente.",
        "Problema de qualidade": "Lote retido para inspeção ou retrabalho.",
        "Falta de mão de obra": "Capacidade reduzida no turno planejado.",
        "Ferramental indisponível": "Ferramenta em manutenção ou compartilhada.",
        "Outros": "Ocorrência operacional não classificada.",
    }

    registros = []
    atraso_id = 1
    ref = pd.Timestamp(REFERENCE_DATE)
    for _, op in ordens.iterrows():
        dias_atraso = 0
        if op["status"] == "concluida" and pd.notna(op["data_real_fim"]):
            dias_atraso = max(0, (op["data_real_fim"] - op["data_planejada_fim"]).days)
        elif op["status"] == "atrasada":
            dias_atraso = max(1, (ref - op["data_planejada_fim"]).days)

        if dias_atraso <= 0:
            continue

        qtd_registros = 1 if rng.random() < 0.78 else 2
        horas_totais = max(2.0, dias_atraso * float(rng.uniform(5.5, 9.5)))
        pesos = rng.dirichlet(np.ones(qtd_registros))

        for j in range(qtd_registros):
            motivo = rng.choice(motivos, p=probabilidades)
            data_apontamento = op["data_planejada_fim"] + pd.Timedelta(days=min(dias_atraso, j + 1))
            registros.append({
                "apontamento_id": f"ATR-{atraso_id:05d}",
                "ordem_id": op["ordem_id"],
                "motivo_atraso": motivo,
                "horas_atraso": round(horas_totais * float(pesos[j]), 1),
                "data_apontamento": data_apontamento,
                "observacao": observacoes[motivo],
            })
            atraso_id += 1

    return pd.DataFrame(registros)


def gerar_materiais(rng: np.random.Generator, n: int = 140) -> pd.DataFrame:
    familias = ["Aço", "Alumínio", "Plásticos", "Fixadores", "Embalagens", "Componentes comprados", "Químicos"]
    unidades = ["UN", "KG", "M", "L"]
    consumo = np.round(rng.gamma(shape=2.1, scale=4.5, size=n) + 0.2, 2)
    dias_seguranca = rng.integers(5, 21, size=n)
    estoque_seguranca = np.round(consumo * dias_seguranca, 2)

    fator_estoque = rng.lognormal(mean=0.05, sigma=0.60, size=n)
    estoque_atual = np.round(estoque_seguranca * fator_estoque, 2)
    custo_unitario = np.round(rng.lognormal(mean=3.2, sigma=1.0, size=n), 2)
    lead_time = rng.integers(3, 46, size=n)

    ultima_mov = _datas_aleatorias(rng, "2025-01-01", REFERENCE_DATE, n)
    sem_mov = rng.choice(np.arange(n), size=int(n * 0.12), replace=False)
    ultima_mov.iloc[sem_mov] = _datas_aleatorias(rng, "2024-01-01", "2024-12-31", len(sem_mov)).values

    return pd.DataFrame({
        "material_id": [f"MAT-{i:04d}" for i in range(1, n + 1)],
        "descricao": [f"Material industrial {i:03d}" for i in range(1, n + 1)],
        "familia": rng.choice(familias, size=n),
        "unidade": rng.choice(unidades, size=n, p=[0.55,0.25,0.12,0.08]),
        "estoque_atual": estoque_atual,
        "estoque_seguranca": estoque_seguranca,
        "consumo_medio_diario": consumo,
        "custo_unitario": custo_unitario,
        "lead_time_reposicao_dias": lead_time,
        "ultima_movimentacao": ultima_mov,
    }).sort_values("material_id")


def gerar_pedidos(rng: np.random.Generator, n: int = 360) -> pd.DataFrame:
    produtos = [f"PRD-{i:03d}" for i in range(1, 31)]
    clientes = [f"Cliente {i:03d}" for i in range(1, 61)]
    pedido_data = _datas_aleatorias(rng, "2025-01-01", "2026-06-20", n)
    prazo = rng.integers(5, 46, size=n)
    data_prometida = pedido_data + pd.to_timedelta(prazo, unit="D")
    status = rng.choice(
        ["entregue", "aberto", "parcial", "atrasado", "cancelado"],
        size=n,
        p=[0.62, 0.13, 0.10, 0.11, 0.04],
    )
    data_entrega = pd.Series(pd.NaT, index=range(n), dtype="datetime64[ns]")

    for i, st in enumerate(status):
        if st == "entregue":
            variacao = int(rng.integers(-7, 13))
            data_entrega.iloc[i] = data_prometida.iloc[i] + pd.Timedelta(days=variacao)
        elif st == "atrasado" and data_prometida.iloc[i] >= pd.Timestamp(REFERENCE_DATE):
            data_prometida.iloc[i] = pd.Timestamp("2026-06-15") - pd.Timedelta(days=int(rng.integers(0, 15)))
        elif st in {"aberto", "parcial"} and data_prometida.iloc[i] < pd.Timestamp(REFERENCE_DATE):
            # Parte da carteira deve continuar dentro do prazo.
            if rng.random() < 0.65:
                data_prometida.iloc[i] = pd.Timestamp("2026-07-01") + pd.Timedelta(days=int(rng.integers(0, 35)))

    cliente_escolhido = rng.choice(clientes, size=n)
    return pd.DataFrame({
        "pedido_id": [f"PED-{i:05d}" for i in range(1, n + 1)],
        "cliente_id": [f"CLI-{int(c.split()[-1]):03d}" for c in cliente_escolhido],
        "cliente": cliente_escolhido,
        "produto_id": rng.choice(produtos, size=n),
        "data_pedido": pedido_data,
        "data_prometida": data_prometida,
        "data_entrega": data_entrega,
        "quantidade": rng.integers(5, 501, size=n),
        "valor_unitario": np.round(rng.lognormal(mean=4.6, sigma=0.55, size=n), 2),
        "status": status,
    }).sort_values("data_pedido")


def salvar_csv(df: pd.DataFrame, caminho: Path) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(caminho, index=False, date_format="%Y-%m-%d", encoding="utf-8-sig")


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera as bases fictícias do projeto PCP Analytics.")
    parser.add_argument("--seed", type=int, default=RANDOM_SEED, help="Semente para geração determinística.")
    args = parser.parse_args()

    rng = np.random.default_rng(args.seed)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    ordens = gerar_ordens(rng)
    apontamentos = gerar_apontamentos(rng, ordens)
    materiais = gerar_materiais(rng)
    pedidos = gerar_pedidos(rng)

    salvar_csv(ordens, RAW_DIR / "ordens_producao.csv")
    salvar_csv(apontamentos, RAW_DIR / "apontamentos_atraso.csv")
    salvar_csv(materiais, RAW_DIR / "materiais.csv")
    salvar_csv(pedidos, RAW_DIR / "pedidos.csv")

    print("Bases geradas com sucesso:")
    for nome, df in {
        "ordens_producao": ordens,
        "apontamentos_atraso": apontamentos,
        "materiais": materiais,
        "pedidos": pedidos,
    }.items():
        print(f"- {nome}: {len(df):,} linhas")


if __name__ == "__main__":
    main()
