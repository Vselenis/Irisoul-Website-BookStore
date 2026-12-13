# Irisoul - Online Bookstore and Board Game Shop

Irisoul is a Django web application for selling books, board games and bundles. Visitors can browse and search the catalogue, read the blog and download free PDFs. Registered users can write reviews, comment on blog posts, and keep a wishlist and a shopping cart.

**Live site:** https://irisoul.azurewebsites.net

The site runs on the Azure free plan: after a period without visitors, the first page can take up to a minute to load. After that it responds normally.

## Features

- Product catalogue: books, board games, bundles and free PDFs, with categories, authors, publishers, sale prices and ratings
- Search with live suggestions while typing
- User accounts: registration, login by email, profile with avatar
- Reviews on products, comments and replies on blog posts
- Wishlist and shopping cart
- Blog with categories and tags
- Contact form and newsletter subscription
- Transactional emails sent in the background (see below)
- Read-only REST API at `/api/`
- Staff groups with separate permissions: Store Managers and Blog Editors
- Automated tests (27)

## Technology

| Part | Used |
|---|---|
| Language | Python 3.11 |
| Framework | Django 5.2 (LTS), class-based views |
| Database | PostgreSQL (psycopg 3) |
| API | Django REST Framework |
| Static files in production | WhiteNoise |
| Web server in production | gunicorn |
| Hosting | Azure App Service (Linux) and Azure Database for PostgreSQL |
| Email | SMTP (SiteGround mail server, port 465 SSL) |

All dependencies and their versions are listed in `requirements.txt`.

## Asynchronous processing: background emails

The application sends plain-text emails for three user actions:

| Action | Recipient | Sender |
|---|---|---|
| Registration | the new user | `info@` |
| Newsletter subscription (new or re-activated only, never twice) | the subscriber | `info@` |
| Contact form | the visitor, plus an internal copy to `support@` with Reply-To set to the visitor | `support@` |

Code: `core/emails.py`.

- An email is prepared only after the database save has succeeded (`transaction.on_commit`).
- Each email is sent in a **background thread**, so the user gets the response at once and does not wait for the mail server.
- If sending fails, the error is written to the log and the user action still succeeds.
- Locally, the default email backend is the console, so emails are printed in the terminal instead of being sent.

## Run the project locally

Requirements: Python 3.11 and PostgreSQL.

1. Clone the repository and open the project folder:

   ```bash
   git clone https://github.com/Vselenis/Irisoul-Website-BookStore.git
   cd Irisoul-Website-BookStore
   ```

2. Create and activate a virtual environment, then install the dependencies:

   ```bash
   python -m venv venv
   venv\Scripts\activate          # Windows
   source venv/bin/activate       # macOS / Linux
   pip install -r requirements.txt
   ```

3. Create an empty PostgreSQL database, for example `db_bookland`.

4. Copy `.env.example` to `.env` and fill in your own values (see the table below). For local work keep `DEBUG=True` and the console email backend.

5. Create the tables and an admin account:

   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. Start the server and open http://127.0.0.1:8000:

   ```bash
   python manage.py runserver
   ```

**Credentials for local testing:** log in to http://127.0.0.1:8000/admin/ with the superuser you created in step 5. Normal user accounts can be created on the Register page. No other credentials are needed: emails are printed in the terminal, so no mailbox passwords are required.

Product and blog images are included in the `media/` folder; products and posts can be added in the admin.

## Environment variables

All secrets and settings come from environment variables. Locally they are read from the `.env` file, which is never committed. `.env.example` shows every variable with dummy values.

| Variable | Required | Example / default | Meaning |
|---|---|---|---|
| `SECRET_KEY` | yes | long random string | Django secret key |
| `DEBUG` | no | `True` locally, `False` in production | Debug mode |
| `ALLOWED_HOSTS` | yes in production | `127.0.0.1,localhost` | Comma-separated host names |
| `CSRF_TRUSTED_ORIGINS` | in production | `https://your-app.azurewebsites.net` | Comma-separated origins allowed to send forms |
| `DB_NAME` | yes | `db_bookland` | PostgreSQL database name |
| `DB_USER` | yes | `postgres` | Database user |
| `DB_PASSWORD` | yes | | Database password |
| `DB_HOST` | yes | `127.0.0.1` | Database server |
| `DB_PORT` | yes | `5432` | Database port |
| `EMAIL_BACKEND` | no | console backend | `django.core.mail.backends.smtp.EmailBackend` in production |
| `EMAIL_HOST` | no | `mail.irisoul.com` | SMTP server |
| `EMAIL_PORT` | no | `465` | SMTP port |
| `EMAIL_USE_SSL` | no | `True` | SSL connection (port 465) |
| `EMAIL_USE_TLS` | no | `False` | STARTTLS connection (port 587) |
| `EMAIL_TIMEOUT` | no | `10` | Seconds to wait for the mail server |
| `EMAIL_INFO_ADDRESS` | no | `info@irisoul.com` | Sender for registration and newsletter emails |
| `EMAIL_INFO_PASSWORD` | in production | | Password of the info mailbox |
| `EMAIL_SUPPORT_ADDRESS` | no | `support@irisoul.com` | Sender for contact form emails |
| `EMAIL_SUPPORT_PASSWORD` | in production | | Password of the support mailbox |

## Tests

```bash
python manage.py test
```

Django creates a temporary test database and deletes it afterwards.

## Deployment (Azure)

The live site runs on Azure:

- **Azure App Service** (Linux, Python 3.11): the code is deployed from this GitHub repository through the App Service Deployment Center (GitHub Actions). Azure installs `requirements.txt`, runs `collectstatic` and starts the app with gunicorn.
- **Azure Database for PostgreSQL – Flexible Server**: the production database.
- **App settings** in the Azure portal hold all environment variables from the table above, with `DEBUG=False`, the SMTP email backend and the real mailbox passwords.
- **Static files** (CSS, JavaScript) are served by WhiteNoise. **Media files** (product and blog images) are served by Django from the `media/` folder.
- HTTPS is provided by Azure on the `azurewebsites.net` address.

Database tables are created with `python manage.py migrate` against the Azure database, and the existing data is copied with `dumpdata` / `loaddata`.

## Project structure

| App | Purpose |
|---|---|
| `core` | Home, about, contact, terms pages, newsletter, emails, template tags |
| `accounts` | Custom user model (login by email), registration, profile, staff groups |
| `products` | Books, board games, bundles, free PDFs, categories, authors, publishers, reviews |
| `blog` | Posts, categories, tags, comments |
| `wishlist` | User wishlist |
| `cart` | Shopping cart |
| `api` | Read-only REST API |

## Site Template used
Bookland - https://themeforest.net/item/bookland-bookstore-ecommerce-bootstrap-5-html-template/39124785 
