-- Pergunta: quais são os 10 clientes com maior saldo acumulado (receitas - despesas)?
WITH saldo_cliente AS (
    SELECT
        t.id_cliente,
        SUM(CASE WHEN c.tipo = 'receita' THEN t.valor ELSE -t.valor END) AS saldo
    FROM transacoes t
    JOIN categorias c ON c.id_categoria = t.id_categoria
    GROUP BY t.id_cliente
)
SELECT
    cl.nome,
    cl.segmento,
    cl.cidade,
    ROUND(s.saldo, 2) AS saldo
FROM saldo_cliente s
JOIN clientes cl ON cl.id_cliente = s.id_cliente
ORDER BY s.saldo DESC
LIMIT 10;
