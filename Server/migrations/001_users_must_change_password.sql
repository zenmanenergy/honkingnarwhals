-- Temporary passwords. Safe on a database that already has the column.
SET @sql = IF(
	(SELECT COUNT(*) FROM information_schema.columns
		WHERE table_schema = DATABASE() AND table_name = 'users' AND column_name = 'mustChangePassword') = 0,
	'ALTER TABLE users ADD COLUMN mustChangePassword TINYINT NOT NULL DEFAULT 0 AFTER passwordHash',
	'DO 0');
PREPARE statement FROM @sql;
EXECUTE statement;
DEALLOCATE PREPARE statement;
