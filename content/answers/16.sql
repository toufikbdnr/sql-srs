SELECT meeting_id, ldf.person_name, ldf.duration_minutes, rdf.person_name, rdf.duration_minutes
FROM merged_df ldf
INNER JOIN durations_df ddf
USING (meeting_id)
INNER JOIN merged_df rdf
USING (meeting_id)
WHERE ldf.person_name == 'Benjamin'
AND rdf.person_name != 'Benjamin'
