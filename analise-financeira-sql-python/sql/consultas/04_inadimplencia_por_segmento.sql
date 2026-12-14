-- Pergunta: qual segmento de clientes tem maior taxa de inadimplência nos empréstimos?
SELECT
    cl.segmento,
    COUNT(*) AS qtd_emprestimos,
    SUM(CASE WHEN e.status = 'atrasado' THEN 1 ELSE 0 END) AS qtd_atrasados,
    ROUND(100.0 * SUM(CASE WHEN e.status = 'atrasado' THEN 1 ELSE 0 END) / COUNT(*), 1)
        AS taxa_inadimplencia_pct,
    ROUND(SUM(e.valor_contratado), 2) AS valor_contratado,
    ROUND(SUM(CASE WHEN e.status = 'atrasado' THEN e.valor_contratado ELSE 0 END), 2)
        AS valor_em_atraso
FROM emprestimos e
JOIN clientes cl ON cl.id_cliente = e.id_cliente
GROUP BY cl.segmento
ORDER BY taxa_inadimplencia_pct DESC;
