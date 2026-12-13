# Setting up dev.honkingnarwhals.com

The dev site has its own folder, database, service and keys, so nothing here touches the live site.
These steps assume Ubuntu, with nginx answering ports 80 and 443 on the server itself.

## 1. Put the new code in GitHub (on your Windows laptop)

Extract `honkingnarwhals-hetzner.zip` into your clone of the repository, replacing files. Then, in
PowerShell in that folder. Look over what `git status` lists before committing: if a password file or a
Google key `.json` shows up, stop and delete it from the folder.

```
git rm -r --ignore-unmatch website python
git add -A
git status
git commit -m "Move to SvelteKit, Flask and MySQL"
git push
```

Check whether the old Google key was ever committed:

```
git log --all --oneline -- python/.env
```

If that prints anything, delete that service account key in Google Cloud.

## 2. DNS

Add an A record: name `dev`, value the server's IP address. Leave the other records alone, so the
current live site keeps working.

## 3. Check the server

Connect from PowerShell with `ssh root@SERVER_IP`, then:

```
grep PRETTY /etc/os-release
ss -ltnp | grep -E ':(80|443|3306|5012) '
node -v; mysql --version; nginx -v
ssh -T git@github.com
```

Stop here if something other than nginx is on port 80 or 443 (Caddy, for example), or something
is already on 5012. The last command should greet you by your GitHub name.

## 4. Packages

```
apt update
apt install -y nginx mysql-server python3-venv git curl certbot python3-certbot-nginx
```

Skip `mysql-server` if MySQL is already there. If `node -v` was missing or below 20.19:

```
curl -fsSL https://deb.nodesource.com/setup_24.x | bash -
apt install -y nodejs
```

Check first that no other app on this server depends on the older Node.

If a Hetzner firewall is attached to the server, it needs to allow ports 80 and 443.

## 5. Code

```
git clone git@github.com:zenmanenergy/honkingnarwhals.git /opt/honkingnarwhals-dev
cd /opt/honkingnarwhals-dev
```

## 6. Database

Run `mysql`, then paste this with your own password:

```
CREATE DATABASE honkingnarwhals_dev CHARACTER SET utf8mb4;
CREATE USER 'hn_dev'@'localhost' IDENTIFIED BY 'PICK_A_PASSWORD';
GRANT SELECT, INSERT, UPDATE, DELETE ON honkingnarwhals_dev.* TO 'hn_dev'@'localhost';
exit
```

```
mysql honkingnarwhals_dev < Server/schema.sql
```

## 7. Settings

```
cp Server/.env.example Server/.env
nano Server/.env
chown root:www-data Server/.env
chmod 640 Server/.env
```

Set these:

| Setting | Value |
|---|---|
| DATABASE_USER | hn_dev |
| DATABASE_PASSWORD | the one you picked |
| DATABASE_NAME | honkingnarwhals_dev |
| SITE_URL | https://dev.honkingnarwhals.com |
| SMTP_HOST, SMTP_USER, SMTP_PASSWORD, MAIL_FROM | a mail account that can send, port 587 |
| ANTHROPIC_API_KEY | a key from the Claude Console, ideally one just for dev |

Sign-in works without the mail settings. Reminders and safety messages need them.

## 8. Service and first build

```
cp docs/dev/honkingnarwhals-dev.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable honkingnarwhals-dev
bash deploy.sh
```

This is the first time the pages have ever been built. If it stops with an error, copy the last
30 lines or so to Claude.

## 9. nginx and HTTPS

```
cp docs/dev/nginx.conf /etc/nginx/sites-available/honkingnarwhals-dev
ln -s /etc/nginx/sites-available/honkingnarwhals-dev /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
certbot --nginx -d dev.honkingnarwhals.com
```

## 10. Notification keys

```
cd /opt/honkingnarwhals-dev/Server
venv/bin/python MakeVapidKeys.py
nano .env
systemctl restart honkingnarwhals-dev
```

Paste the two printed lines over the empty VAPID lines.

## 11. Admin and timer

```
venv/bin/python CreateAdmin.py steve@roadsteadhighschool.com
cp ../docs/dev/honkingnarwhals-dev-daily.service ../docs/dev/honkingnarwhals-dev-daily.timer /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now honkingnarwhals-dev-daily.timer
```

## 12. Test

- https://dev.honkingnarwhals.com loads with a padlock
- /admin lets you in, and you can add people
- Use test accounts with your own email addresses. Do not load real families into dev
- On your phone, open /install, add it to the Home Screen as "Narwhals Dev" and turn notifications on

The QR code and printable sheet point to the live site, so type the dev address by hand.

## Later updates

```
cd /opt/honkingnarwhals-dev
git pull
bash deploy.sh
```
