-- Pergunta: quanto cada segmento gasta, em média, por cliente a cada mês?
WITH despesa_mensal AS (
    SELECT
        t.id_cliente,
        strftime('%Y-%m', t.data) AS mes,
        SUM(t.valor) AS total
    FROM transacoes t
    JOIN categorias c ON c.id_categoria = t.id_categoria
    WHERE c.tipo = 'despesa'
    GROUP BY t.id_cliente, mes
)
SELECT
    cl.segmento,
    COUNT(DISTINCT cl.id_cliente) AS qtd_clientes,
    ROUND(AVG(d.total), 2) AS gasto_medio_mensal
FROM despesa_mensal d
JOIN clientes cl ON cl.id_cliente = d.id_cliente
GROUP BY cl.segmento
ORDER BY gasto_medio_mensal DESC;
