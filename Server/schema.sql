-- One row per person. A person can hold several roles.
CREATE TABLE IF NOT EXISTS users (
	id CHAR(39) NOT NULL PRIMARY KEY,
	firstName VARCHAR(100) NOT NULL DEFAULT '',
	lastName VARCHAR(100) NOT NULL DEFAULT '',
	email VARCHAR(255) NOT NULL DEFAULT '',
	phone VARCHAR(30) NOT NULL DEFAULT '',
	address VARCHAR(300) NOT NULL DEFAULT '',
	age TINYINT UNSIGNED NULL,
	school VARCHAR(200) NOT NULL DEFAULT '',
	isStudent TINYINT NOT NULL DEFAULT 0,
	isParent TINYINT NOT NULL DEFAULT 0,
	isMentor TINYINT NOT NULL DEFAULT 0,
	isAdmin TINYINT NOT NULL DEFAULT 0,
	canSignIn TINYINT NOT NULL DEFAULT 0,
	isScreened TINYINT NOT NULL DEFAULT 0,
	usuallyFridays TINYINT NOT NULL DEFAULT 0,
	passwordHash VARCHAR(255) NULL,
	mustChangePassword TINYINT NOT NULL DEFAULT 0,
	createdAt DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
	INDEX (lastName, firstName),
	INDEX (email)
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS families (
	id CHAR(39) NOT NULL PRIMARY KEY,
	parentId CHAR(39) NOT NULL,
	studentId CHAR(39) NOT NULL,
	UNIQUE (parentId, studentId),
	FOREIGN KEY (parentId) REFERENCES users(id) ON DELETE CASCADE,
	FOREIGN KEY (studentId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS sessions (
	id CHAR(39) NOT NULL PRIMARY KEY,
	userId CHAR(39) NOT NULL,
	tokenHash CHAR(64) NOT NULL UNIQUE,
	kind VARCHAR(6) NOT NULL DEFAULT 'member',
	viewAs VARCHAR(7) NOT NULL DEFAULT '',
	expiresAt DATETIME NOT NULL,
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

-- Times are Norfolk wall-clock time. autoDate is set only on the regular Friday meetings.
CREATE TABLE IF NOT EXISTS meetings (
	id CHAR(39) NOT NULL PRIMARY KEY,
	title VARCHAR(200) NOT NULL,
	startsAt DATETIME NOT NULL,
	endsAt DATETIME NOT NULL,
	status VARCHAR(10) NOT NULL DEFAULT 'suggested',
	autoDate DATE NULL UNIQUE,
	createdBy CHAR(39) NULL,
	INDEX (startsAt),
	FOREIGN KEY (createdBy) REFERENCES users(id) ON DELETE SET NULL
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS rsvps (
	id CHAR(39) NOT NULL PRIMARY KEY,
	meetingId CHAR(39) NOT NULL,
	userId CHAR(39) NOT NULL,
	answer VARCHAR(6) NOT NULL,
	UNIQUE (meetingId, userId),
	FOREIGN KEY (meetingId) REFERENCES meetings(id) ON DELETE CASCADE,
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

-- A student's rough idea, the chat about it, and Claude's draft plan.
CREATE TABLE IF NOT EXISTS ideas (
	id CHAR(39) NOT NULL PRIMARY KEY,
	userId CHAR(39) NOT NULL,
	title VARCHAR(200) NOT NULL,
	status VARCHAR(10) NOT NULL,
	choices TEXT NULL,
	plan MEDIUMTEXT NULL,
	draft MEDIUMTEXT NULL,
	sources TEXT NULL,
	concern TINYINT NOT NULL DEFAULT 0,
	createdAt DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
	updatedAt DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS ideaMessages (
	id CHAR(39) NOT NULL PRIMARY KEY,
	ideaId CHAR(39) NOT NULL,
	seq INT NOT NULL,
	role VARCHAR(7) NOT NULL,
	body TEXT NOT NULL,
	createdAt DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
	UNIQUE (ideaId, seq),
	FOREIGN KEY (ideaId) REFERENCES ideas(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS tasks (
	id CHAR(39) NOT NULL PRIMARY KEY,
	ideaId CHAR(39) NULL,
	title VARCHAR(200) NOT NULL,
	subsystem VARCHAR(50) NOT NULL DEFAULT '',
	details TEXT NULL,
	doneWhen VARCHAR(500) NOT NULL DEFAULT '',
	skill VARCHAR(30) NOT NULL DEFAULT '',
	parts VARCHAR(500) NOT NULL DEFAULT '',
	hours DECIMAL(5,1) NULL,
	priority INT NOT NULL,
	dueDate DATE NULL,
	peopleNeeded TINYINT NOT NULL DEFAULT 1,
	status VARCHAR(6) NOT NULL DEFAULT 'todo',
	stuckReason VARCHAR(100) NOT NULL DEFAULT '',
	statusAt DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
	INDEX (status, priority),
	FOREIGN KEY (ideaId) REFERENCES ideas(id) ON DELETE SET NULL
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS taskWaits (
	id CHAR(39) NOT NULL PRIMARY KEY,
	taskId CHAR(39) NOT NULL,
	waitsOnId CHAR(39) NOT NULL,
	UNIQUE (taskId, waitsOnId),
	FOREIGN KEY (taskId) REFERENCES tasks(id) ON DELETE CASCADE,
	FOREIGN KEY (waitsOnId) REFERENCES tasks(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS taskPeople (
	id CHAR(39) NOT NULL PRIMARY KEY,
	taskId CHAR(39) NOT NULL,
	userId CHAR(39) NOT NULL,
	UNIQUE (taskId, userId),
	FOREIGN KEY (taskId) REFERENCES tasks(id) ON DELETE CASCADE,
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS skills (
	id CHAR(39) NOT NULL PRIMARY KEY,
	userId CHAR(39) NOT NULL,
	skill VARCHAR(30) NOT NULL,
	UNIQUE (userId, skill),
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

-- Text the team writes for Claude: the robot, the shop and this season's priorities.
CREATE TABLE IF NOT EXISTS settings (
	name VARCHAR(30) NOT NULL PRIMARY KEY,
	value TEXT NOT NULL
) DEFAULT CHARSET=utf8mb4;

-- Claude's suggestions about the schedule and task list. Only the latest set is kept.
CREATE TABLE IF NOT EXISTS suggestions (
	id CHAR(39) NOT NULL PRIMARY KEY,
	position INT NOT NULL,
	kind VARCHAR(8) NOT NULL,
	title VARCHAR(200) NOT NULL,
	reason VARCHAR(1000) NOT NULL,
	action TEXT NOT NULL,
	status VARCHAR(9) NOT NULL DEFAULT 'new'
) DEFAULT CHARSET=utf8mb4;

-- What students say they did at a session, and Claude's summary of it.
CREATE TABLE IF NOT EXISTS logs (
	id CHAR(39) NOT NULL PRIMARY KEY,
	meetingId CHAR(39) NULL,
	workDate DATE NOT NULL,
	status VARCHAR(8) NOT NULL,
	summary TEXT NULL,
	nextSteps TEXT NULL,
	choices TEXT NULL,
	concern TINYINT NOT NULL DEFAULT 0,
	updatedAt DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
	FOREIGN KEY (meetingId) REFERENCES meetings(id) ON DELETE SET NULL
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS logPeople (
	id CHAR(39) NOT NULL PRIMARY KEY,
	logId CHAR(39) NOT NULL,
	userId CHAR(39) NOT NULL,
	UNIQUE (logId, userId),
	FOREIGN KEY (logId) REFERENCES logs(id) ON DELETE CASCADE,
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS logMessages (
	id CHAR(39) NOT NULL PRIMARY KEY,
	logId CHAR(39) NOT NULL,
	seq INT NOT NULL,
	userId CHAR(39) NULL,
	role VARCHAR(7) NOT NULL,
	body TEXT NOT NULL,
	createdAt DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
	UNIQUE (logId, seq),
	FOREIGN KEY (logId) REFERENCES logs(id) ON DELETE CASCADE,
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE SET NULL
) DEFAULT CHARSET=utf8mb4;

-- Each phone or computer a person turned notifications on for.
CREATE TABLE IF NOT EXISTS pushSubscriptions (
	id CHAR(39) NOT NULL PRIMARY KEY,
	userId CHAR(39) NOT NULL,
	endpoint VARCHAR(700) NOT NULL,
	endpointHash CHAR(64) NOT NULL,
	p256dh VARCHAR(100) NOT NULL,
	auth VARCHAR(40) NOT NULL,
	UNIQUE (userId, endpointHash),
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

-- Notifications waiting to go, and ones not yet seen (for the number on the app icon).
CREATE TABLE IF NOT EXISTS notices (
	id CHAR(39) NOT NULL PRIMARY KEY,
	userId CHAR(39) NOT NULL,
	body VARCHAR(600) NOT NULL,
	path VARCHAR(200) NOT NULL,
	kind VARCHAR(8) NOT NULL DEFAULT 'tasks',
	urgent TINYINT NOT NULL DEFAULT 0,
	status VARCHAR(7) NOT NULL DEFAULT 'new',
	seen TINYINT NOT NULL DEFAULT 0,
	createdAt DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
	INDEX (status),
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

-- Kinds of notification a person has turned off.
CREATE TABLE IF NOT EXISTS notifyMutes (
	id CHAR(39) NOT NULL PRIMARY KEY,
	userId CHAR(39) NOT NULL,
	kind VARCHAR(8) NOT NULL,
	UNIQUE (userId, kind),
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

-- Reminders already sent, so nothing is sent twice.
CREATE TABLE IF NOT EXISTS reminders (
	name VARCHAR(150) NOT NULL PRIMARY KEY,
	createdAt DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP())
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS parts (
	id CHAR(39) NOT NULL PRIMARY KEY,
	name VARCHAR(200) NOT NULL,
	quantity INT NOT NULL DEFAULT 1,
	reason VARCHAR(500) NOT NULL DEFAULT '',
	status VARCHAR(8) NOT NULL DEFAULT 'needed',
	requestedBy CHAR(39) NULL,
	taskId CHAR(39) NULL,
	createdAt DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
	FOREIGN KEY (requestedBy) REFERENCES users(id) ON DELETE SET NULL,
	FOREIGN KEY (taskId) REFERENCES tasks(id) ON DELETE SET NULL
) DEFAULT CHARSET=utf8mb4;

-- Team chat. A private chat's channel is d.<userId>.<userId>.
-- sentAt is microseconds since 1970, which also orders the messages.
-- A removed message is hidden from everyone but kept here as a record.
CREATE TABLE IF NOT EXISTS chatMessages (
	id CHAR(39) NOT NULL PRIMARY KEY,
	channel VARCHAR(90) NOT NULL,
	userId CHAR(39) NULL,
	body VARCHAR(1000) NOT NULL,
	sentAt BIGINT NOT NULL,
	removedBy CHAR(39) NULL,
	reported TINYINT NOT NULL DEFAULT 0,
	INDEX (channel, sentAt),
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE SET NULL
) DEFAULT CHARSET=utf8mb4;

-- How far each person has read in each channel.
CREATE TABLE IF NOT EXISTS chatReads (
	id CHAR(39) NOT NULL PRIMARY KEY,
	userId CHAR(39) NOT NULL,
	channel VARCHAR(90) NOT NULL,
	readAt BIGINT NOT NULL,
	UNIQUE (userId, channel),
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

-- The second mentor in a private chat that has a student in it.
CREATE TABLE IF NOT EXISTS chatMentors (
	id CHAR(39) NOT NULL PRIMARY KEY,
	channel VARCHAR(90) NOT NULL,
	userId CHAR(39) NOT NULL,
	UNIQUE (channel),
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

-- What is known about each person's copy of the app.
CREATE TABLE IF NOT EXISTS appStatus (
	id CHAR(39) NOT NULL PRIMARY KEY,
	userId CHAR(39) NOT NULL,
	openedAt DATETIME NULL,
	installed TINYINT NOT NULL DEFAULT 0,
	askedAt DATETIME NULL,
	confirmedAt DATETIME NULL,
	UNIQUE (userId),
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

-- A short stretch of work with one goal. One is active at a time.
CREATE TABLE IF NOT EXISTS sprints (
	id CHAR(39) NOT NULL PRIMARY KEY,
	goal VARCHAR(300) NOT NULL,
	startsOn DATE NOT NULL,
	endsOn DATE NOT NULL,
	status VARCHAR(6) NOT NULL DEFAULT 'active',
	review TEXT NULL,
	createdAt DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
	INDEX (status)
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS sprintTasks (
	id CHAR(39) NOT NULL PRIMARY KEY,
	sprintId CHAR(39) NOT NULL,
	taskId CHAR(39) NOT NULL,
	UNIQUE (sprintId, taskId),
	FOREIGN KEY (sprintId) REFERENCES sprints(id) ON DELETE CASCADE,
	FOREIGN KEY (taskId) REFERENCES tasks(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

-- What helped and what got in the way, one per student per sprint.
CREATE TABLE IF NOT EXISTS retroAnswers (
	id CHAR(39) NOT NULL PRIMARY KEY,
	sprintId CHAR(39) NOT NULL,
	userId CHAR(39) NOT NULL,
	helped VARCHAR(500) NOT NULL DEFAULT '',
	inWay VARCHAR(500) NOT NULL DEFAULT '',
	concern TINYINT NOT NULL DEFAULT 0,
	UNIQUE (sprintId, userId),
	FOREIGN KEY (sprintId) REFERENCES sprints(id) ON DELETE CASCADE,
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

-- Sign-ups waiting for an admin. No accounts exist until one is approved. Deciding removes the row.
CREATE TABLE IF NOT EXISTS signups (
	id CHAR(39) NOT NULL PRIMARY KEY,
	studentFirstName VARCHAR(100) NOT NULL,
	studentLastName VARCHAR(100) NOT NULL,
	studentEmail VARCHAR(255) NOT NULL,
	details TEXT NOT NULL,
	passwordHash VARCHAR(255) NOT NULL,
	createdAt DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP())
) DEFAULT CHARSET=utf8mb4;

-- One-time links for choosing a first password. Only the hash of the token is stored.
CREATE TABLE IF NOT EXISTS passwordLinks (
	id CHAR(39) NOT NULL PRIMARY KEY,
	userId CHAR(39) NOT NULL UNIQUE,
	tokenHash CHAR(64) NOT NULL UNIQUE,
	expiresAt DATETIME NOT NULL,
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

-- Small profile pictures, shown in chat. One each, stored as a data URL.
CREATE TABLE IF NOT EXISTS avatars (
	id CHAR(39) NOT NULL PRIMARY KEY,
	userId CHAR(39) NOT NULL UNIQUE,
	image MEDIUMTEXT NOT NULL,
	version BIGINT NOT NULL,
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

-- A student asking to add or remove a parent. A linked parent can read private chats, so an admin decides.
CREATE TABLE IF NOT EXISTS familyRequests (
	id CHAR(39) NOT NULL PRIMARY KEY,
	studentId CHAR(39) NOT NULL,
	kind VARCHAR(6) NOT NULL,
	parentId CHAR(39) NULL,
	details TEXT NOT NULL,
	createdAt DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
	FOREIGN KEY (studentId) REFERENCES users(id) ON DELETE CASCADE,
	FOREIGN KEY (parentId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

-- Who is writing in a chat right now. A row counts for a few seconds after it was last touched.
CREATE TABLE IF NOT EXISTS chatTyping (
	id CHAR(39) NOT NULL PRIMARY KEY,
	userId CHAR(39) NOT NULL,
	channel VARCHAR(90) NOT NULL,
	typedAt BIGINT NOT NULL,
	UNIQUE (userId, channel),
	FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;

-- A photo sent in a chat: a small JPEG as a data URL, shrunk on the sender's phone.
CREATE TABLE IF NOT EXISTS chatPhotos (
	id CHAR(39) NOT NULL PRIMARY KEY,
	messageId CHAR(39) NOT NULL UNIQUE,
	image MEDIUMTEXT NOT NULL,
	width SMALLINT NOT NULL,
	height SMALLINT NOT NULL,
	FOREIGN KEY (messageId) REFERENCES chatMessages(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4;
