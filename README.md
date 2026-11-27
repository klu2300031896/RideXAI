# RideXAI – MySQL Login and Sign-Up Integration

This version adds MySQL-backed account registration and login while retaining the existing ride-matching modules and CSV datasets.

## 1. Create the MySQL database

1. Open MySQL Workbench.
2. Open `backend/database/schema.sql`.
3. Execute the complete script.
4. It creates the `ridexai_db` database and `users` table.

The table stores each user's name, email, a securely hashed password, and account creation time.

To view registered names in MySQL Workbench, run:

```sql
USE ridexai_db;
SELECT id, name, email, created_at FROM users ORDER BY created_at DESC;
```

## 2. Install Python packages

Open a terminal in the project folder and activate your existing virtual environment if you use one.

```bash
pip install -r requirements.txt
```

## 3. Configure MySQL credentials

The default configuration is:
- Host: `localhost`
- Port: `3306`
- User: `root`
- Password: empty
- Database: `ridexai_db`

If your MySQL root account has a password, set it before starting Flask.

PowerShell:

```powershell
$env:DB_HOST="localhost"
$env:DB_USER="root"
$env:DB_PASSWORD="your_mysql_password"
$env:DB_NAME="ridexai_db"
$env:DB_PORT="3306"
$env:RIDEXAI_SECRET_KEY="replace-with-a-long-random-secret"
```

If your MySQL root password is empty, set `DB_PASSWORD` to an empty string or leave it unset.

## 4. Start the backend

In a terminal:

```bash
cd backend/src
python app.py
```

Flask starts at `http://127.0.0.1:5000`.

## 5. Open the application

Open this address in your browser:

`http://127.0.0.1:5000/`

Do not open `index.html` directly from File Explorer. The frontend is now served by Flask so the login session cookie works correctly.

## 6. Test the feature

1. Select **Create Account**.
2. Enter your name, email, password and confirmation.
3. After successful registration, return to Sign In.
4. Log in with the same email and password.
5. The ride request page greets the logged-in user.
6. In MySQL Workbench, run the SELECT query above to see the saved name and email.

## Authentication behaviour

- Duplicate email addresses are rejected.
- Passwords must contain at least 8 characters.
- Passwords are stored as Werkzeug password hashes, not plain text.
- Flask sessions identify logged-in users.
- Ride-request and matching API endpoints require an authenticated session.
- Sign Out clears the session.

## Notes

- The existing matching algorithm, constraints, distance calculation, explanation module and CSV datasets are retained.
- The app uses Flask (as in the supplied source code).
- The default secret key is for local development only. Set `RIDEXAI_SECRET_KEY` before using the app beyond local testing.
