# CodeCampus SL
Native PyQt6 education portal prototype for PROG211. Install Python 3.10+ and PostgreSQL, create a database named codecampus, then run:

```bash
python -m pip install -r requirements.txt
export CODECAMPUS_DSN='dbname=codecampus user=postgres password=YOUR_PASSWORD host=localhost'
python main.py
```

On Windows PowerShell use `$env:CODECAMPUS_DSN = '...'` instead of export. Schema initializes automatically. Register lecturer and student with identical university names; create an assignment, submit Python code, then grade it. The practice editor can save .py files and run trusted local Python with a five-second timeout. This is NOT a sandbox; never run untrusted submissions. Self-registration of lecturers and institution names are demonstration features, not verified identity or production access control.

OOP: User abstract class, Student/Lecturer hierarchical inheritance, Record abstract interface and Assignment/Submission implementations, private email property, class/static/instance methods, Catalog dictionary. PostgreSQL uses parameterized queries. DPG alignment goals: open source licensing, local deployment, privacy, accessible native controls and open database formats; no certification claimed. Before submission, test with PostgreSQL, capture actual screenshots, write the required 10–15 page report and upload to GitHub with lecturer collaborator. Original React UI is a visual reference; native Qt adaptation is not pixel-identical. No live database or GUI tests were performed in the build environment.

## Windows configuration
Double-click START-WINDOWS.bat (requires Python with the Windows py launcher), or run `python -m pip install -r requirements.txt` then `python main.py`. The setup dialog defaults to 127.0.0.1, port 5432, postgres, codecampus. Enter your actual PostgreSQL server password. The database and tables can be created automatically if the account has permission. Non-secret settings are remembered; the password must be entered again on startup. PostgreSQL must be installed and running. An existing CODECAMPUS_DSN environment variable is tried first; if it fails, the dialog opens.

UI update: uses isolated codecampus_app schema; existing public records are not migrated. Register again. Native Qt layout is an approximation of reference.

## Email verification
Registration and login now require an emailed six-digit code. Configure `CODECAMPUS_SMTP_USER` and `CODECAMPUS_SMTP_PASSWORD` in PowerShell, or enter them in the runtime prompts. Gmail requires an app password. Optional `CODECAMPUS_SMTP_HOST` and `CODECAMPUS_SMTP_PORT` default to smtp.gmail.com and 587 (STARTTLS). No credentials are saved. Codes expire after five minutes with five attempts per challenge. Cancel and retry to request another code; this desktop prototype has no persistent resend throttling. SMTP is synchronous and may briefly block the interface. For deployment, move SMTP credentials and OTP enforcement to a trusted server; do not distribute sender credentials to students.

OTP UI update: six digit fields, paste support, countdown, resend cooldown and inline errors. SMTP delivery and rendering require local testing.

Dashboard update: compact panels, vector icons, initials avatar and HTML OTP email with plain-text fallback. Live GUI and SMTP testing required.

## Dashboard refresh
Reference-inspired dark dashboard with live database metrics and charts. Existing authentication and record workflows retained. Runtime GUI and database integration require local verification.

Advanced dashboard: PyQtGraph interactive hover charts, gradient panels, scrollable layout and live database summaries. START-WINDOWS.bat installs the additional dependency. GUI runtime verification is pending.
