# Notifications

## Turning them on

The quick way: scan the code on `Client/static/install-sheet.pdf` (also at
honkingnarwhals.com/install-sheet.pdf once deployed). It opens honkingnarwhals.com/install, which
shows the steps for that phone.

iPhone and iPad (iOS 16.4 or newer), in whichever browser you use:

1. Open honkingnarwhals.com/install.
2. Tap Share (it may be behind the three dots), then Add to Home Screen, then Add.
3. Open Narwhals from the Home Screen.
4. Sign in with your email and password. The first time, use the temporary password a mentor
   gave you, then choose your own.
5. Tap Get notifications on this device, then Turn on notifications, then Allow.
6. Tap Send a test.

If there is no Add to Home Screen, use Safari.

Android: the same page offers an Install button, or use the browser menu. Windows: sign in, open
Notifications and tap Turn on notifications.

The user admin pages have their own login: use Admin sign in at the bottom of the sign-in page.

## What arrives

Tapping a notification opens the page it is about. There are no reply buttons; answer on that page.

| Who | When |
|---|---|
| Students | New task, someone joins it, check passed or sent back, due or overdue, are you coming, tomorrow's task, log what you did, session confirmed or cancelled, idea and parts updates |
| Parents | Is your student coming (if they have no app), can you be the adult, session log written |
| Mentors | Safety concerns, stuck and to-check tasks, today's roll call, missing screened adults, new sign-ups, parts requests, Claude's suggestions |
| Everyone | Sunday week ahead, a week and a day before key dates, mentor messages |

Automatic messages wait between 21:00 and 07:00 unless urgent. People can turn off kinds of
message; mentor messages and safety concerns cannot be turned off.

## Without the app

Urgent messages, including ones a mentor sends from the Notifications page, go by email.
Safety concerns are always emailed to mentors as well. Everything else waits on the website.

## The concern flag

Claude is asked to flag injuries, dangers and worries about a student in idea and log chats.
It can miss things. It does not replace a mentor reading the chats or adults in the shop.

## Chat

| Channel | Who is in it | Who can post |
|---|---|---|
| Students and mentors | Students, mentors, admins | Everyone in it |
| Parents and mentors | Parents, mentors, admins | Everyone in it |
| Announcements | Everyone | Mentors and admins |

In channels, people can remove their own messages and mentors can remove any.
A removed message is hidden but stays in the `chatMessages` table as a record. Report tells every
mentor by notification and email. Claude does not read the chat, so nothing is flagged on its own:
a mentor needs to look in.

Each person gets one notification per channel until they open it, can turn each channel off, and
gets none between 21:00 and 07:00 until morning. Chat is never emailed. Text only for now.

### Private chats

| Between | Also in the chat | Who else can read it |
|---|---|---|
| Two students | A screened mentor | Both students' parents, admins |
| Student and screened mentor | A second screened mentor | The student's parents, admins |
| Student and own parent | Nobody | The student's other parents |
| Adults only | Nobody | Nobody |

A student needs a linked parent with the app (notifications on) before private messages open, and
the second mentor needs the app too. The second mentor is chosen automatically: whoever is in the
fewest chats. Students cannot message other students' parents. Nothing in a chat with a student can
be removed. Parents are told when their child is in a new private chat, then once about new messages
until they look. A report goes to mentors who are not in that chat (or, if there are none, to the
parents), and any mentor can then read it. Parents and admins keep access if an account is turned off.

Messages are stored on the team server and are not end to end encrypted, so whoever runs the
server can read the database.

## Who has the app

Mentors see this at `/who` (linked from the dashboard): who has the Home Screen app, who has
notifications only in a browser, who is not set up, and which students have no parent with the app.
"Send check" sends a notification the person taps, which proves it arrives. "Email the steps" sends
the install link to everyone not set up, at most once a day. In a chat, mentors can see who has
seen the last message.

"Notifications on" means the phone registered and no send has failed since. If someone deletes the
app, the server only learns of it the next time it sends them something, so send a check when in doubt.
