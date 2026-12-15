-- Repeat the paper's ten-order pattern for 100 batches with globally unique IDs.
WITH RECURSIVE batches(n) AS (
    VALUES (0)
    UNION ALL SELECT n + 1 FROM batches WHERE n < 99
), sample(position, province, cents) AS (
    VALUES (1,'AB',2500), (2,'BC',1900), (3,'AB',4000), (4,'BC',1600),
           (5,'AB',900),  (6,'BC',2100), (7,'AB',1300), (8,'BC',2700),
           (9,'ON',3000), (10,NULL,800)
)
INSERT INTO main.orders (id, province, cents, customer_id)
SELECT 10 * n + position, province, cents, 1 + ((10 * n + position - 1) % 97) FROM batches CROSS JOIN sample;
