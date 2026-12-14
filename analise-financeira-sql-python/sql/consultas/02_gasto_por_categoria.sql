-- Pergunta: em quais categorias os clientes mais gastam?
-- Usa função de janela (SUM() OVER) para calcular o percentual de cada categoria.
SELECT
    c.nome AS categoria,
    COUNT(*) AS qtd_transacoes,
    ROUND(SUM(t.valor), 2) AS total,
    ROUND(100.0 * SUM(t.valor) / SUM(SUM(t.valor)) OVER (), 1) AS percentual
FROM transacoes t
JOIN categorias c ON c.id_categoria = t.id_categoria
WHERE c.tipo = 'despesa'
GROUP BY c.nome
ORDER BY total DESC;
