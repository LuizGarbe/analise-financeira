-- Pergunta: como evoluem receita, despesa e saldo mês a mês?
SELECT
    strftime('%Y-%m', t.data) AS mes,
    ROUND(SUM(CASE WHEN c.tipo = 'receita' THEN t.valor ELSE 0 END), 2)  AS receita,
    ROUND(SUM(CASE WHEN c.tipo = 'despesa' THEN t.valor ELSE 0 END), 2)  AS despesa,
    ROUND(SUM(CASE WHEN c.tipo = 'receita' THEN t.valor ELSE -t.valor END), 2) AS saldo
FROM transacoes t
JOIN categorias c ON c.id_categoria = t.id_categoria
GROUP BY mes
ORDER BY mes;
