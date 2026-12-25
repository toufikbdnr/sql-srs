WITH meetings_benjamin AS (
    SELECT meeting_id,
    rdf.person_name AS colleague,
    rdf.duration_minutes
    FROM merged_df ldf
    INNER JOIN durations_df ddf
    USING (meeting_id)
    INNER JOIN merged_df rdf
    USING (meeting_id)
    WHERE ldf.person_name == 'Benjamin'
    AND rdf.person_name != 'Benjamin'
)
SELECT colleague, MEAN(duration_minutes) AS meeting_duration
FROM meetings_benjamin
GROUP BY colleague