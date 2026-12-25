-- Compare product mix with the category and country subtotals.
SELECT COALESCE(country, 'All countries') AS market,
       COALESCE(category, 'All categories') AS category_group,
       COUNT(*) AS orders, SUM(revenue) AS revenue
FROM softcart.orders
GROUP BY GROUPING SETS ((country, category), (country), (category), ())
ORDER BY GROUPING(country, category), country, category;

-- Annual totals and country breakdown, with a grand total.
SELECT sale_year, country, SUM(revenue) AS revenue,
       GROUPING(sale_year, country) AS subtotal_mask
FROM softcart.orders
GROUP BY ROLLUP (sale_year, country)
ORDER BY sale_year, country;

-- Average order value for all combinations of year and market.
SELECT sale_year, country, ROUND(AVG(revenue), 2) AS mean_order_value
FROM softcart.orders
GROUP BY CUBE (sale_year, country)
ORDER BY sale_year, country;

-- Refresh this snapshot after changing the fact table.
REFRESH MATERIALIZED VIEW softcart.country_totals;
SELECT * FROM softcart.country_totals ORDER BY revenue DESC, country;
