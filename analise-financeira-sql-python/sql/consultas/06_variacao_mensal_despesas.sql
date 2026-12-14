-- Pergunta: em quais meses a despesa total mais cresceu ou caiu em relação ao mês anterior?
-- Usa LAG() para olhar o valor do mês anterior.
WITH despesa_mensal AS (
    SELECT
        strftime('%Y-%m', t.data) AS mes,
        SUM(t.valor) AS total
    FROM transacoes t
    JOIN categorias c ON c.id_categoria = t.id_categoria
    WHERE c.tipo = 'despesa'
    GROUP BY mes
)
SELECT
    mes,
    ROUND(total, 2) AS despesa,
    ROUND(LAG(total) OVER (ORDER BY mes), 2) AS despesa_mes_anterior,
    ROUND(100.0 * (total - LAG(total) OVER (ORDER BY mes)) / LAG(total) OVER (ORDER BY mes), 1)
        AS variacao_pct
FROM despesa_mensal
ORDER BY mes;
