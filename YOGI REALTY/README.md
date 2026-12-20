# Yogi Realty — Flask Website

A Flask-based real estate consultancy website built from the supplied Yogi Consultancy HTML/CSS assets.

## Features
- Responsive public pages: Home, About, Services, Properties, Contact
- Consultation inquiries saved to the database
- Admin login and dashboard
- Inquiry status management
- Property/project records management (create, edit, delete, search)
- Service management (create, edit, activate/deactivate, safe deletion)
- Site settings management for business name, phone, email and address
- Enquiry search, status updates, deletion and CSV export
- Responsive branded admin workspace with dashboard statistics
- SQLAlchemy models with foreign-key relationship between inquiries and services
- SQLite by default; PostgreSQL through `DATABASE_URL`

## Run locally (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
flask --app manage.py init-site-settings
flask --app manage.py create-admin
python run.py
```

Open http://127.0.0.1:5000

The admin panel is at http://127.0.0.1:5000/admin/login

## Before publishing
1. Set a strong `SECRET_KEY` environment variable.
2. Configure a PostgreSQL `DATABASE_URL` for production.
3. Create your admin user with `flask --app manage.py create-admin`.
4. Sign in at `/admin/login`, then use **Site Settings** to enter the real business contact details.
5. Admin changes and public contact enquiries are stored in the configured SQL database.
6. Replace the sample contact details in the site settings/database with verified business details.
7. Review all service descriptions and any legal/RERA wording before publishing.
8. Do not commit `.env`, database files, or passwords to GitHub.

## Deployment
The app includes a `Procfile` for a compatible Python hosting service. Free hosting availability and limits can change; check the provider's current plan before deploying. Add `SECRET_KEY` and `DATABASE_URL` as environment variables in the host dashboard.
