-- SQLite example. All timestamps are UTC integer seconds.
-- entrants(test_id,arm,user_id,entry_ts) has ONE row per test and user.
-- responses(test_id,user_id,event_ts) may have multiple qualifying events.
-- Bind :experiment, :cut and :horizon. Use only stable assignments.
-- Check instrumentation, orphan responses, missing arms and duplicates upstream.
-- Run on a frozen event-time snapshot. The early forecast itself must be
-- recorded at the cut if the pipeline backfills or corrects past records.
WITH first_response AS (
 SELECT a.test_id,a.arm,a.user_id,a.entry_ts,MIN(b.event_ts) AS first_ts
 FROM entrants a LEFT JOIN responses b
 ON a.test_id=b.test_id AND a.user_id=b.user_id
 AND b.event_ts>=a.entry_ts AND b.event_ts<:horizon
 WHERE a.test_id=:experiment AND a.entry_ts<:horizon AND :cut<:horizon
 GROUP BY a.test_id,a.arm,a.user_id,a.entry_ts
)
SELECT test_id,arm,:cut AS cut_ts,:horizon AS horizon_ts,
 SUM(CASE WHEN entry_ts<:cut THEN 1 ELSE 0 END) AS n_cut,
 SUM(CASE WHEN first_ts<:cut THEN 1 ELSE 0 END) AS s_cut,
 COUNT(*) AS n_end,COUNT(first_ts) AS s_end,
 SUM(CASE WHEN entry_ts<:cut AND first_ts>=:cut THEN 1 ELSE 0 END) AS b_late,
 SUM(CASE WHEN entry_ts>=:cut AND first_ts IS NOT NULL THEN 1 ELSE 0 END) AS a_check
FROM first_response
GROUP BY test_id,arm
ORDER BY test_id,arm;
