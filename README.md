# Job.Nest — Django Job Search Platform

A clean, full-stack job search web application built with **Python**, **Django**, **SQLite**, **HTML5**, **CSS3**, and **JavaScript**.

## Features

- **User Authentication & Roles**: Register and log in as either a **Candidate** or an **Employer**, with role-based access protection.
- **Candidate Tools**: Edit personal profile (bio, skills, education, experience), upload/download CV (PDF/DOC/DOCX), search and filter vacancies, apply with a cover letter, save favorite jobs, and track application statuses (`Pending`, `Accepted`, `Rejected`).
- **Employer Tools**: Manage company profile and logo, publish/edit/delete vacancies, view received applications per job or across all vacancies, inspect candidate profiles, download candidate CVs, and update application statuses.
- **Database-backed Search & Filters**: Search by title, company, or skills, and filter by category, location, employment type, and min/max salary.

## Quick Start

1. **Create and activate a virtual environment**

   macOS / Linux:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

   Windows (PowerShell):

   ```powershell
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Run database migrations**

   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **(Optional) Load sample companies, jobs, and demo accounts**

   ```bash
   python manage.py seed_data
   ```

   Demo credentials created by `seed_data`:
   - **Candidate**: `alex_student` / `demo1234`
   - **Employer**: `northline_hr` / `demo1234`

5. **Start the development server**

   ```bash
   python manage.py runserver
   ```

   Open `http://127.0.0.1:8000/` in your browser.

6. **(Optional) Run tests**
   ```bash
   python manage.py test
   ```
