WITH visits AS (
    SELECT s.*, a.check_in, a.check_out
    FROM schedule AS s LEFT JOIN attendance AS a USING (visit_id)
), exceptions AS (
    SELECT visit_id, worker_id,
           CASE WHEN check_in IS NULL AND check_out IS NULL THEN 'missing_both'
                WHEN check_in IS NULL THEN 'missing_check_in'
                ELSE 'missing_check_out' END AS issue,
           '' AS related_visit
    FROM visits WHERE check_in IS NULL OR check_out IS NULL
    UNION ALL
    SELECT a.visit_id, a.worker_id, 'overlap', b.visit_id
    FROM visits AS a JOIN visits AS b
      ON a.worker_id = b.worker_id AND a.visit_id < b.visit_id
     AND a.check_in < b.check_out AND b.check_in < a.check_out
)
SELECT * FROM exceptions ORDER BY visit_id, related_visit;
