"""Analise de churn: carrega o CSV no SQLite, roda as consultas de sql/analise_churn.sql
e gera os graficos da pasta images/."""
from pathlib import Path
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parents[1]
CSV = RAIZ / "data" / "Telco-Customer-Churn.csv"
SQL = RAIZ / "sql" / "analise_churn.sql"
IMG = RAIZ / "images"

# --- Carga e tratamento ---
df = pd.read_csv(CSV)
# TotalCharges vem como texto e tem 11 linhas em branco (clientes com 0 meses de casa)
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0.0)
assert df["customerID"].is_unique, "customerID duplicado"

con = sqlite3.connect(":memory:")
df.to_sql("clientes", con, index=False)

# --- Consultas SQL ---
consultas = [q.strip() for q in SQL.read_text(encoding="utf-8").split(";") if "SELECT" in q]
resultados = []
for q in consultas:
    titulo = [l for l in q.splitlines() if l.startswith("--")][-1].lstrip("- ").strip()
    tabela = pd.read_sql_query(q, con)
    resultados.append((titulo, tabela))
    print(f"\n## {titulo}\n{tabela.to_string(index=False)}")

# --- Graficos ---
COR = "#2563EB"
COR_DESTAQUE = "#DC2626"

def barras(tabela, x, y, titulo, arquivo, destaque=0, rotulo_x=""):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    cores = [COR_DESTAQUE if i == destaque else COR for i in range(len(tabela))]
    barras_ = ax.bar(tabela[x].astype(str), tabela[y], color=cores)
    ax.bar_label(barras_, fmt="%.1f%%", padding=3)
    ax.set_title(titulo, loc="left", fontsize=13, fontweight="bold")
    ax.set_ylabel("Taxa de churn (%)")
    ax.set_xlabel(rotulo_x)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(0, tabela[y].max() * 1.2)
    fig.tight_layout()
    fig.savefig(IMG / arquivo, dpi=150)
    plt.close(fig)

r = dict(resultados)
contrato = r["2) Churn por tipo de contrato"]
contrato["contrato"] = contrato["contrato"].map({"Month-to-month": "Mensal", "One year": "1 ano", "Two year": "2 anos"})
barras(contrato, "contrato", "taxa_churn_pct", "Contrato mensal concentra o churn", "01_churn_por_contrato.png")

tempo = r["3) Churn por tempo de casa (faixas em meses)"]
tempo["faixa_tempo_casa"] = tempo["faixa_tempo_casa"].str[4:]
barras(tempo, "faixa_tempo_casa", "taxa_churn_pct", "O risco é maior nos primeiros 6 meses", "02_churn_por_tempo_de_casa.png")

pagto = r["4) Churn por forma de pagamento"]
pagto["forma_pagamento"] = pagto["forma_pagamento"].map({
    "Electronic check": "Cheque eletrônico", "Mailed check": "Cheque por correio",
    "Bank transfer (automatic)": "Transferência\n(automática)", "Credit card (automatic)": "Cartão\n(automático)"})
barras(pagto, "forma_pagamento", "taxa_churn_pct", "Pagamento automático retém mais", "03_churn_por_pagamento.png")

suporte = r["5) Suporte tecnico e seguranca online (so clientes com internet)"]
suporte["combo"] = ("Suporte: " + suporte["suporte_tecnico"].map({"Yes": "sim", "No": "não"})
                    + "\nSegurança: " + suporte["seguranca_online"].map({"Yes": "sim", "No": "não"}))
barras(suporte, "combo", "taxa_churn_pct", "Sem suporte e sem segurança, o churn dispara", "04_churn_por_suporte.png")

print("\nGraficos salvos em", IMG)
