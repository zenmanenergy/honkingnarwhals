# Server setup (Hetzner, nginx)

Run these once, as root on the server. For the dev site, follow `DEV-SETUP.md` instead.

## 1. Packages

Node must be 20.19 or newer (check with `node -v`).

    apt update
    apt install -y nginx mysql-server python3-venv certbot python3-certbot-nginx

## 2. Get the code

    git clone git@github.com:zenmanenergy/honkingnarwhals.git /opt/honkingnarwhals

## 3. Database

    cd /opt/honkingnarwhals
    mysql

In the mysql prompt (pick your own password):

    CREATE DATABASE honkingnarwhals CHARACTER SET utf8mb4;
    CREATE USER 'honkingnarwhals'@'localhost' IDENTIFIED BY 'PICK_A_PASSWORD';
    GRANT SELECT, INSERT, UPDATE, DELETE ON honkingnarwhals.* TO 'honkingnarwhals'@'localhost';
    exit

Then create the tables:

    mysql honkingnarwhals < Server/schema.sql

## 4. Settings

    cp Server/.env.example Server/.env
    nano Server/.env
    chown root:www-data Server/.env
    chmod 640 Server/.env

## 5. Service, then first deploy

    cp docs/honkingnarwhals.service /etc/systemd/system/
    systemctl daemon-reload
    systemctl enable honkingnarwhals
    bash deploy.sh

## 6. nginx and HTTPS

Point DNS A records for honkingnarwhals.com and www at this server first.

    cp docs/nginx.conf /etc/nginx/sites-available/honkingnarwhals
    ln -s /etc/nginx/sites-available/honkingnarwhals /etc/nginx/sites-enabled/
    nginx -t && systemctl reload nginx
    certbot --nginx -d honkingnarwhals.com -d www.honkingnarwhals.com

## 7. Your admin login

    cd /opt/honkingnarwhals/Server
    venv/bin/python CreateAdmin.py steve@roadsteadhighschool.com

Then log in at https://honkingnarwhals.com/admin. Run the same command again to reset the password.

## Site email

Create a mail account for the site and put its SMTP settings in `Server/.env`
(port 587 for STARTTLS, 465 for TLS). Then `systemctl restart honkingnarwhals`.

Signing in does not use email. A person can sign in after you open them in the admin,
check the email, tick "Can sign in" and set a temporary password. They choose their own
the first time. The mail account is for reminders and safety messages.

## Claude and reminders

Put `ANTHROPIC_API_KEY` in `Server/.env`, and check that web search is enabled for
your organization in the Claude Console. Then:

    cp docs/honkingnarwhals-daily.service docs/honkingnarwhals-daily.timer /etc/systemd/system/
    systemctl daemon-reload
    systemctl enable --now honkingnarwhals-daily.timer

The timer checks every 15 minutes for reminders that are due, including a Claude review of the
schedule and tasks on Sunday evening. If you set up an earlier version of the timer, copy the two
files again, then run `systemctl daemon-reload && systemctl restart honkingnarwhals-daily.timer`.

On the Tasks page, a mentor fills in "What Claude should know" before students add ideas.

## Notifications

Run `bash deploy.sh` first so the new Python package is installed. Then:

1. Make the keys:

       cd /opt/honkingnarwhals/Server
       venv/bin/python MakeVapidKeys.py

2. Paste the two lines into `Server/.env`, replacing the empty ones, and set `VAPID_SUBJECT` to
   `mailto:` plus your address. Keep the private key: new keys turn everyone's notifications off.
3. `systemctl restart honkingnarwhals`
4. The server must be able to reach the push services over HTTPS (port 443), including
   `*.push.apple.com`.

`deploy.sh` keeps the database up to date on every run. See `Server/migrations/README.md`.

Held and timed notifications need the timer from the Claude section above.

Each person turns notifications on for themselves; see `docs/NOTIFICATIONS.md`.

## Later updates

    cd /opt/honkingnarwhals
    git pull
    bash deploy.sh

## Starter passwords (no email needed)

On the server, give everyone who has not chosen a password a starter one. It lists them and asks before changing anything.

    cd /opt/honkingnarwhals/Server
    venv/bin/python SetStarterPasswords.py

The starter word is "password". To use another (8 characters or more), add it to the end of the command. People who share an email get the word, a dash and their first name, for example password-ann. Each person must choose their own password at first sign-in. Until they do, anyone who knows their email can claim the account, so run it just before telling people.
