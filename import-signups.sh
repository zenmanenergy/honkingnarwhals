#!/usr/bin/env bash
# One-off import of the old sign-ups. Contains students' details: do NOT commit it, and delete it afterwards.
# Run on the server as root:  bash import-signups.sh
set -euo pipefail
SITE="${SITE:-/opt/honkingnarwhals}"
OUT="${OUT:-/root/temporary-passwords-$(date +%Y%m%d-%H%M%S).csv}"
PYTHON="${PYTHON:-$SITE/Server/venv/bin/python}"
umask 077
cd "$SITE/Server"

OUT="$OUT" "$PYTHON" - <<'PY'
import csv, os, secrets, sys
sys.path.insert(0, os.getcwd())
sys.dont_write_bytecode = True
from dotenv import load_dotenv
load_dotenv('.env')
from werkzeug.security import generate_password_hash
from _Lib.Database import ConnectToDatabase
from _Lib.UUID import NewUUID

# submitted, first, last, email, phone, age, school, then parents as (first, last, email, phone)
SIGNUPS = [
	('2026-01-26 22:29:07', 'Andrew', 'Anderson', 'eandrewaiv@gmail.com', '(757) 746-5202', 15, 'Williamsburg Classical Academy',
		('Drew', 'Anderson', 'Fifollet@gmail.com', '(757) 746-5202'), ('Mary Ellen', 'Tomlin', 'maryellentomlin@gmail.com', '(202) 352-2176')),
	('2026-01-29 21:39:04', 'Aurell', 'Porter', 'ajpdaking@gmail.com', '', 17, 'Granby High School',
		('Tramaine', 'Porter', 'ptrgotdis1985@gmail.com', '(757) 763-7828'), ('Monique', 'Selby', 'moehoney38@gmail.com', '(757) 920-2121')),
	('2026-09-21 15:17:01', 'David', 'Ott', 'david.n.ott@outlook.com', '(657) 570-2238', 17, 'Homeschool',
		('Melissa', 'Ott', 'melissa.a.ott@gmail.com', '(360) 710-3783'), ('Peter', 'Ott', 'peternott@hotmail.com', '(360) 710-4019')),
	('2026-09-22 00:35:32', 'Kieffer', 'Colton', '426292@vbstudenta.com', '(858) 605-8741', 17, 'Ocean Lakes',
		('Jaclyn', 'Colton', 'jaccysophia@gmail.com', '(801) 822-1442'), ('Gregg', 'Colton', 'greggcolton@gmail.com', '(801) 822-1443')),
	('2026-09-24 19:26:35', 'Mateo', 'Rodriguez', 'teoshark777@gmail.com', '(757) 292-7410', 17, 'Nansemond River High School',
		('Maurice', 'Holmes', 'mateosparents@gmail.com', '(757) 613-2544'), ('Elizabeth', 'Rodriguez', 'mateosparents@gmail.com', '(757) 239-1365')),
	('2026-10-04 19:04:58', 'Kelsey', 'Gardner-Anderson', 'fenntastic10@gmail.com', '(757) 271-7783', 17, 'Maury High School',
		('Sean', 'Anderson', 'sean.r.anderson70@gmail.com', '(757) 277-2631'), ('Michele', 'Gardner', 'michele.j.gardner@gmail.com', '(757) 277-8901')),
	('2026-10-29 21:47:40', 'Stephanie', 'Menjivar', 'edmenjivarmd@outlook.com', '(757) 600-7955', 14, 'Nansemond River High School',
		('Eduardo', 'Menjivar', 'edmenjivarmd@outlook.com', '(757) 600-7955'), ('Danielle', 'Menjivar', 'dani.chasemd@gmail.com', '(757) 582-3589')),
	('2026-11-06 19:23:07', 'Sage', 'Rodgers', 'BSSRodgers@gmail.com', '(616) 919-1860', 16, 'Homeschool',
		('Nicole', 'Rodgers', 'rodgers.nicole.h@gmail.com', '(616) 856-9955'), ('Brandon', 'Rodgers', 'BrandonSRodgers@gmail.com', '(616) 893-9507')),
]

# No 0/o or 1/l/i, so they can be read out and typed on a phone.
LETTERS = 'abcdefghjkmnpqrstuvwxyz23456789'
passwords = []
added = 0


def temporary():
	return '-'.join(''.join(secrets.choice(LETTERS) for _ in range(4)) for _ in range(2))


def person(cursor, role, submitted, first, last, email, phone, age=None, school=''):
	"""Same name and email means the same person, so running this twice adds nothing."""
	global added
	email = email.lower()
	column = 'isStudent' if role == 'Student' else 'isParent'
	cursor.execute('SELECT id, passwordHash, isAdmin FROM users WHERE email = %s AND LOWER(firstName) = LOWER(%s) AND LOWER(lastName) = LOWER(%s) LIMIT 1', (email, first, last))
	row = cursor.fetchone()
	if row:
		user_id = row['id']
		cursor.execute(f'UPDATE users SET {column} = 1, canSignIn = 1 WHERE id = %s', (user_id,))
	else:
		user_id = NewUUID('USR')
		added += 1
		cursor.execute(f'INSERT INTO users (id, firstName, lastName, email, phone, age, school, {column}, canSignIn, createdAt) VALUES (%s, %s, %s, %s, %s, %s, %s, 1, 1, %s)',
			(user_id, first, last, email, phone, age, school, submitted))
	# A password someone already has is never replaced, and admins are left alone.
	if not row or (not row['passwordHash'] and not row['isAdmin']):
		password = temporary()
		cursor.execute('UPDATE users SET passwordHash = %s, mustChangePassword = 1 WHERE id = %s', (generate_password_hash(password), user_id))
		passwords.append([role, first, last, email, phone, password])
	return user_id


cursor, connection = ConnectToDatabase()
try:
	for submitted, first, last, email, phone, age, school, *parents in SIGNUPS:
		student = person(cursor, 'Student', submitted, first, last, email, phone, age, school)
		for parent in parents:
			parent_id = person(cursor, 'Parent', submitted, *parent)
			cursor.execute('SELECT id FROM families WHERE parentId = %s AND studentId = %s', (parent_id, student))
			if not cursor.fetchone():
				cursor.execute('INSERT INTO families (id, parentId, studentId) VALUES (%s, %s, %s)', (NewUUID('FAM'), parent_id, student))
	# The list is written before the save, so there is never a password nobody has.
	if passwords:
		with open(os.environ['OUT'], 'x', newline='') as file:
			writer = csv.writer(file)
			writer.writerow(['role', 'first name', 'last name', 'email', 'phone', 'temporary password'])
			writer.writerows(passwords)
	connection.commit()
finally:
	connection.close()

print(f'People added: {added}. Temporary passwords made: {len(passwords)}.')
if passwords:
	print(f"Passwords are in {os.environ['OUT']}")
PY
