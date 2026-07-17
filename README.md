# Engineering Admission Score Calculator

A lightweight Flask + SQLite web app for estimating admission scores for
several Tunisian engineering schools (FST, ISSAT Sousse, INSAT). No login,
no accounts — visitors are tracked anonymously via a UUID cookie.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

The app starts on http://localhost:5000 and creates `admissions.db`
(SQLite) automatically on first run, with one table per school.

## Project structure

```
admission_calculator/
├── app.py              # Flask routes
├── database.py         # SQLite schema + insert helper
├── scoring.py          # Validation + formulas per school
├── visitor.py           # Anonymous visitor/device tracking
├── requirements.txt
├── templates/
│   ├── base.html        # Shared layout + navbar
│   ├── index.html       # Home page with school cards
│   ├── _form_macros.html
│   ├── fst.html
│   ├── issat.html
│   └── insat.html
└── static/
    ├── css/style.css
    └── js/main.js
```

## Adding a new school

1. Add an entry to `SCHOOLS` in `app.py`.
2. Add its table schema to `SCHOOL_SCHEMAS` in `database.py`.
3. Add `validate_<slug>` and `calculate_<slug>` functions in `scoring.py`.
4. Add a route in `app.py` and a `templates/<slug>.html` page (copy `fst.html`
   as a starting point).

## Configuration

- `scoring.CURRENT_COMPETITION_YEAR` — the admission cycle year used by
  INSAT's age bonus (B1). Update once per year.
- `database.DB_PATH` — path to the SQLite file.

## Notes on visitor tracking

- A `visitor_id` (UUID4) cookie is set for 1 year on first visit.
- Every saved calculation records: datetime, visitor UUID, IP address,
  raw User-Agent, parsed browser/OS, device type (Desktop/Mobile), and
  preferred language (`Accept-Language` header).
- No personal accounts, passwords, or PII are collected.
