-- Which role an admin is looking at the site as, per device. Safe on a database that already has the column.
SET @sql = IF(
	(SELECT COUNT(*) FROM information_schema.columns
		WHERE table_schema = DATABASE() AND table_name = 'sessions' AND column_name = 'viewAs') = 0,
	'ALTER TABLE sessions ADD COLUMN viewAs VARCHAR(7) NOT NULL DEFAULT '''' AFTER kind',
	'DO 0');
PREPARE statement FROM @sql;
EXECUTE statement;
DEALLOCATE PREPARE statement;
