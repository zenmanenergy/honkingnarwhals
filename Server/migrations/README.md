# Database changes

`deploy.sh` runs `schema.sql` every time (it only creates tables that are missing), then each `.sql`
file here that has not run on this database, in name order. Applied names are kept in the
`schemaMigrations` table.

Changing an existing table: change `schema.sql`, and add the next numbered file here. A new database
gets the change from `schema.sql` and then runs the file too, so write it to be safe to run on a
database that already has the change. Never edit a file that has already run.
