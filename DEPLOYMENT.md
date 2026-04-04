# Public Deployment Guide (Stable Link for Students)

This app is now deployment-ready and supports:

- **PostgreSQL via `DATABASE_URL`** (recommended for production/public use)
- **SQLite fallback** (good for local development/demo)

## 1) Deploy on Streamlit Community Cloud

1. Push this repository to GitHub (already done).
2. Open Streamlit Community Cloud and create a new app from this repo.
3. App file path: `app.py`
4. Add secrets in Streamlit Cloud:

   ```toml
   DATABASE_URL="postgresql://USER:PASSWORD@HOST:5432/DBNAME"
   ```

   The app automatically converts `postgresql://` to the SQLAlchemy psycopg driver format.

5. Deploy.

You will get a stable URL like:
`https://<your-app-name>.streamlit.app`

---

## 2) PostgreSQL database options

Use any managed PostgreSQL provider:

- Neon
- Supabase
- Render PostgreSQL
- Railway PostgreSQL

Create one database and copy its connection URL into `DATABASE_URL`.

---

## 3) Local run (optional)

If `DATABASE_URL` is not set, the app uses local SQLite file:

```bash
python3 -m pip install -r requirements.txt
python3 -m streamlit run app.py --server.headless true --server.port 8502
```

---

## 4) Production notes

- Student data and rankings persist in PostgreSQL.
- Question bank + answer keys are seeded into DB on startup (idempotent).
- Ranking and analytics work the same on both SQLite and PostgreSQL.
- For real production, move from plaintext passcodes to hashed passwords (`bcrypt`/`argon2`).
