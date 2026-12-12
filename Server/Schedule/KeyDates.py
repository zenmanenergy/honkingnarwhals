from datetime import date


def read_dates(cursor):
	"""The mentor's key dates, one per line: 2027-01-09 Kickoff. Lines that do not fit are ignored."""
	cursor.execute("SELECT value FROM settings WHERE name = 'dates'")
	row = cursor.fetchone()
	found = []
	for line in (row['value'] if row else '').splitlines():
		day, _, name = line.strip().partition(' ')
		try:
			found.append((date.fromisoformat(day), name.strip()[:80] or 'Key date'))
		except ValueError:
			continue
	return found
