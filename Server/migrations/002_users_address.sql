-- Home address. Safe on a database that already has the column.
SET @sql = IF(
	(SELECT COUNT(*) FROM information_schema.columns
		WHERE table_schema = DATABASE() AND table_name = 'users' AND column_name = 'address') = 0,
	'ALTER TABLE users ADD COLUMN address VARCHAR(300) NOT NULL DEFAULT '''' AFTER phone',
	'DO 0');
PREPARE statement FROM @sql;
EXECUTE statement;
DEALLOCATE PREPARE statement;
