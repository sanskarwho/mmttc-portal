# MMTTC Portal

A Django web portal for the **Malaviya Mission Teacher Training Centre (MMTTC), Banaras Hindu University**. Teachers can browse courses and apply online; the centre's staff verify applications, manage courses and issue certificates that can be checked by anyone through a QR code.

Built during an internship, covering the full cycle from requirements to working software.

## Features

**Public site**
- Home page with the current tentative course schedule
- Information pages: objectives, philosophy, functions, facilities, programme courses, curriculum, staff, activities, terms and conditions, gallery and more
- Course listing and a contact form
- Public certificate verification page (the QR code on each certificate links here)

**Applicants**
- Registration, login and a personal dashboard
- Online application form with photograph upload and earlier-course history
- Application form generated automatically from a Word template and converted to PDF, ready to print and sign
- Upload of the signed, printed form; application status tracking; certificate download

**Staff (admin panel)**
- Create, edit, hide or show courses and mark them full or vacant
- Generate the tentative course schedule as a PDF
- Review and verify applications, then approve or reject them
- Generate certificates from a PowerPoint template, each with a unique ID and QR code
- Reports with filters (institution, state, category, status) and CSV export
- Inbox for messages sent through the contact form

## Tech stack

| Area | Tools |
| --- | --- |
| Backend | Python, Django 6.0 |
| Database | SQLite |
| Frontend | Django templates, HTML, CSS, JavaScript |
| Documents | python-docx and python-pptx (fill templates), ReportLab (schedule PDF), qrcode, LibreOffice headless (DOCX/PPTX to PDF) |

## Getting started

### Prerequisites
- Python 3.12 or newer
- [LibreOffice](https://www.libreoffice.org/download/download/). Submitting an application generates its PDF through LibreOffice, so it must be installed.
- A font that includes Devanagari. The generated forms and certificates contain Hindi text, which shows up as empty boxes if the machine has no such font. On Debian/Ubuntu:

```bash
sudo apt-get install -y libreoffice-writer libreoffice-impress fonts-noto-core fonts-liberation
```

### Setup

```bash
git clone https://github.com/sanskarwho/mmttc-portal.git
cd mmttc-portal

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000. Accounts created with `createsuperuser` are staff and land on the admin panel; accounts created through the registration page are applicants.

### Configuration

The project runs with sensible development defaults. To change them, copy `.env.example` to `.env`:

| Variable | Purpose | Default |
| --- | --- | --- |
| `DJANGO_DEBUG` | Debug mode. Set to `False` in production | `True` |
| `DJANGO_SECRET_KEY` | Secret key. Required when debug is off | development-only key |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hostnames | empty |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Comma-separated origins, needed behind HTTPS | empty |
| `LIBREOFFICE_PATH` | Path to `soffice` if it is not on your `PATH` | auto-detected |
| `DJANGO_SITE_URL` | Public base URL written into certificate QR codes, e.g. `https://mmttc.example.org` | URL of the request |

## Project structure

```
manage.py
mmttc_portal/          project settings and root URLs
core/                  the single app
  models.py
  urls.py
  views/               request handling, split by who uses it
    public.py          home, login, registration, courses, contact, certificate check
    applicant.py       dashboard, application form, status, certificates
    staff.py           courses, verification, certificates, reports
    pages.py           static information pages
  services/            document, certificate and PDF generation (no request handling)
  templates_docs/      Word and PowerPoint templates for forms and certificates
  migrations/
templates/
  public/              pages visible without logging in
  pages/               text of the information pages
  applicant/           applicant dashboard, application form, status
  admin_panel/         staff screens
  includes/            navbar, footer, messages
static/                CSS, JavaScript, images
```

Uploaded and generated files (application forms, signed forms, certificates, QR codes) are written to `media/`, which is not tracked in git.
