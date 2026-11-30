UPDATE system_branding
SET system_name = CASE WHEN UPPER(TRIM(system_name)) = 'HAU QM' THEN 'HAU EXAM' ELSE system_name END,
    short_name = CASE WHEN UPPER(TRIM(short_name)) = 'HAU QM' THEN 'HAU EXAM' ELSE short_name END,
    updated_at = CURRENT_TIMESTAMP
WHERE UPPER(TRIM(system_name)) = 'HAU QM' OR UPPER(TRIM(short_name)) = 'HAU QM';
