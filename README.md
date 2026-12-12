# Honking Narwhals - FIRST Robotics Team 9214

- `Client/` SvelteKit (static) site and admin pages
- `Server/` Flask API and MySQL
- `docs/` server setup, nginx and systemd files
- `deploy.sh` run on the server after `git pull`

## Running locally (Windows)

Server (needs a local MySQL with Server/schema.sql loaded and a Server/.env):

    cd Server
    py -m venv venv
    venv\Scripts\pip install -r requirements.txt
    venv\Scripts\python app.py

Client:

    cd Client
    npm install
    npm run dev

Open http://localhost:5173.

## One difference from the style guide

Login, signup, sign-in codes, push subscriptions, saving a user and Claude chat messages use POST so that passwords
and personal details are not written to server logs. Settings are POST because the text can be
long. All other routes are GET.
