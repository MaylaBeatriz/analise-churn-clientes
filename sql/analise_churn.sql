-- Analise de churn - base Telco Customer Churn (IBM)
-- Tabela: clientes (carregada a partir de data/Telco-Customer-Churn.csv)

-- 1) Visao geral: clientes, taxa de churn e receita mensal perdida
SELECT
    COUNT(*)                                                     AS clientes,
    SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END)               AS clientes_cancelados,
    ROUND(AVG(CASE WHEN Churn = 'Yes' THEN 1.0 ELSE 0 END) * 100, 1) AS taxa_churn_pct,
    ROUND(SUM(MonthlyCharges), 2)                                AS receita_mensal_total,
    ROUND(SUM(CASE WHEN Churn = 'Yes' THEN MonthlyCharges ELSE 0 END), 2) AS receita_mensal_perdida
FROM clientes;

-- 2) Churn por tipo de contrato
SELECT
    Contract                                                     AS contrato,
    COUNT(*)                                                     AS clientes,
    ROUND(AVG(CASE WHEN Churn = 'Yes' THEN 1.0 ELSE 0 END) * 100, 1) AS taxa_churn_pct,
    ROUND(SUM(CASE WHEN Churn = 'Yes' THEN MonthlyCharges ELSE 0 END), 2) AS receita_mensal_perdida
FROM clientes
GROUP BY Contract
ORDER BY taxa_churn_pct DESC;

-- 3) Churn por tempo de casa (faixas em meses)
SELECT
    CASE
        WHEN tenure <= 6  THEN '01) 0-6 meses'
        WHEN tenure <= 12 THEN '02) 7-12 meses'
        WHEN tenure <= 24 THEN '03) 13-24 meses'
        WHEN tenure <= 48 THEN '04) 25-48 meses'
        ELSE                   '05) 49-72 meses'
    END                                                          AS faixa_tempo_casa,
    COUNT(*)                                                     AS clientes,
    ROUND(AVG(CASE WHEN Churn = 'Yes' THEN 1.0 ELSE 0 END) * 100, 1) AS taxa_churn_pct
FROM clientes
GROUP BY faixa_tempo_casa
ORDER BY faixa_tempo_casa;

-- 4) Churn por forma de pagamento
SELECT
    PaymentMethod                                                AS forma_pagamento,
    COUNT(*)                                                     AS clientes,
    ROUND(AVG(CASE WHEN Churn = 'Yes' THEN 1.0 ELSE 0 END) * 100, 1) AS taxa_churn_pct
FROM clientes
GROUP BY PaymentMethod
ORDER BY taxa_churn_pct DESC;

-- 5) Suporte tecnico e seguranca online (so clientes com internet)
SELECT
    TechSupport                                                  AS suporte_tecnico,
    OnlineSecurity                                               AS seguranca_online,
    COUNT(*)                                                     AS clientes,
    ROUND(AVG(CASE WHEN Churn = 'Yes' THEN 1.0 ELSE 0 END) * 100, 1) AS taxa_churn_pct
FROM clientes
WHERE InternetService <> 'No'
GROUP BY TechSupport, OnlineSecurity
ORDER BY taxa_churn_pct DESC;

-- 6) Clientes ativos em risco: contrato mensal, ate 12 meses de casa e sem suporte tecnico
SELECT
    COUNT(*)                                                     AS clientes_ativos_em_risco,
    ROUND(SUM(MonthlyCharges), 2)                                AS receita_mensal_em_risco
FROM clientes
WHERE Churn = 'No'
  AND Contract = 'Month-to-month'
  AND tenure <= 12
  AND TechSupport = 'No';

-- 7) Taxa de churn historica desse mesmo perfil (para validar o criterio de risco)
SELECT
    COUNT(*)                                                     AS clientes_no_perfil,
    ROUND(AVG(CASE WHEN Churn = 'Yes' THEN 1.0 ELSE 0 END) * 100, 1) AS taxa_churn_pct
FROM clientes
WHERE Contract = 'Month-to-month'
  AND tenure <= 12
  AND TechSupport = 'No';
