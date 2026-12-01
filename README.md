# Saúde da base de clientes: análise de churn com SQL e Python

Análise de cancelamento (churn) de uma operadora de telecom usando a base pública **Telco Customer Churn** (IBM), com 7.043 clientes. A ideia foi responder a pergunta que um time de Customer Success faria: **quem está saindo, por quê, e onde agir primeiro?**

*English summary at the end.*

## Ferramentas

- **SQL (SQLite)**: todas as métricas saem das consultas em [`sql/analise_churn.sql`](sql/analise_churn.sql)
- **Python (pandas + matplotlib)**: carga, tratamento dos dados e gráficos em [`src/analise.py`](src/analise.py)

## Tratamento dos dados

- A coluna `TotalCharges` vem como texto e tem 11 linhas em branco. São clientes com 0 meses de casa (ainda não pagaram nenhuma fatura), então converti para número e preenchi com 0.
- Conferi que não há `customerID` duplicado.

## Visão geral

| Clientes | Cancelaram | Taxa de churn | Receita mensal perdida |
|---|---|---|---|
| 7.043 | 1.869 | **26,5%** | **US$ 139.130,85** (30,5% da receita mensal) |

## O que os dados mostram

**1. O contrato mensal concentra o churn.** 42,7% dos clientes com contrato mensal cancelaram, contra 11,3% no anual e 2,8% no de 2 anos. Só o contrato mensal responde por US$ 120.847,10 da receita mensal perdida (87% do total).

![Churn por contrato](images/01_churn_por_contrato.png)

**2. Os primeiros meses são os mais críticos.** Mais da metade (52,9%) dos clientes com até 6 meses de casa cancelou. Depois de 4 anos, a taxa cai para 9,5%.

![Churn por tempo de casa](images/02_churn_por_tempo_de_casa.png)

**3. Pagamento automático retém mais.** Quem paga com cheque eletrônico cancela 45,3% das vezes; no cartão ou transferência automática, a taxa fica entre 15% e 17%.

![Churn por forma de pagamento](images/03_churn_por_pagamento.png)

**4. Suporte técnico e segurança online fazem diferença.** Entre clientes com internet, quem não tem nenhum dos dois serviços cancela 49%. Com os dois, 9%.

![Churn por suporte](images/04_churn_por_suporte.png)

## Onde agir: clientes em risco hoje

Cruzei os três sinais mais fortes (contrato mensal, até 12 meses de casa e sem suporte técnico). Esse perfil teve **61% de churn** no histórico. Hoje ainda há **531 clientes ativos** nele, somando **US$ 32.904,05 de receita mensal em risco**.

### Recomendações para o time de Customer Success

1. **Onboarding reforçado nos primeiros 6 meses**: contato proativo no 1º e no 3º mês para garantir que o cliente está usando o serviço e tirar dúvidas antes que virem motivo de cancelamento.
2. **Oferta de migração para contrato anual** para os 531 clientes em risco, com algum benefício (desconto ou suporte técnico incluso).
3. **Incentivo ao pagamento automático**, já que quem paga por cheque eletrônico cancela quase 3 vezes mais.

> Os números mostram associação, não causa. O próximo passo seria testar as ações acima (por exemplo, com um grupo de controle) para medir o efeito real na retenção.

## Como rodar

```bash
pip install pandas matplotlib
python src/analise.py
```

O script imprime o resultado de cada consulta e salva os gráficos em `images/`.

## Fonte dos dados

Telco Customer Churn, base de exemplo publicada pela IBM: [github.com/IBM/telco-customer-churn-on-icp4d](https://github.com/IBM/telco-customer-churn-on-icp4d)

---

## English summary

Churn analysis of a telecom customer base (IBM Telco Customer Churn, 7,043 customers) using SQL (SQLite) and Python (pandas, matplotlib).

- Overall churn rate: **26.5%**, representing **US$ 139,130.85** in lost monthly revenue.
- Month-to-month contracts churn at 42.7% (vs. 2.8% for two-year contracts).
- Customers in their first 6 months churn at 52.9%.
- Electronic check payers churn at 45.3%, versus 15–17% for automatic payments.
- **531 active customers** match the highest-risk profile (month-to-month, up to 12 months tenure, no tech support), which had a 61% historical churn rate. They represent **US$ 32,904.05** in monthly revenue at risk.

Recommendations: stronger onboarding in the first 6 months, annual-plan offers for at-risk customers and incentives for automatic payment.
