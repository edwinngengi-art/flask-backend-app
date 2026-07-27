# Reflective API

Reflective API is a secure Flask backend for a personal journaling app. It supports user signup, login, logout, session-based authentication, and a private journal entry resource that is owned by each user.

## Features
- User registration and login
- Session-based authentication with `/me` and `/logout`
- Private journal entries with full CRUD support
- Pagination on the entry list route
- Protected access so users can only see their own data

## Installation
1. Create and activate a virtual environment
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
2. Install dependencies
   ```bash
   pip install flask==3.0.3 flask-sqlalchemy==3.1.1 Werkzeug==3.0.3 flask-bcrypt==1.0.1 flask-migrate==4.0.0 flask-restful==0.3.9 marshmallow==3.20.1 faker==15.3.2 pytest==8.4.2
   ```
3. Initialize the database
   ```bash
   python seed.py
   ```

## Run the app
```bash
export FLASK_APP=app
export FLASK_ENV=development
flask run
```

## API Endpoints
- `POST /signup` — create a new account
- `POST /login` — sign in and create a session
- `POST /logout` — end the current session
- `GET /me` — return the authenticated user's profile
- `GET /entries` — list paginated journal entries for the authenticated user
- `POST /entries` — create a new journal entry
- `GET /entries/<id>` — fetch one entry
- `PATCH /entries/<id>` — update one entry
- `DELETE /entries/<id>` — delete one entry

## Testing
```bash
pytest --assert=plain -q
```

## Example requests
```bash
curl -X POST http://127.0.0.1:5000/signup \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"secret123","email":"alice@example.com"}'
```
