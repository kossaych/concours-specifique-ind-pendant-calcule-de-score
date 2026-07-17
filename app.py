"""
app.py
------
Engineering Admission Score Calculator.

Flask + SQLite application that lets visitors compute admission scores
for several Tunisian engineering schools, with every calculation logged
alongside anonymous visitor/device metadata.
"""

from flask import Flask, render_template, request, make_response

import scoring
from database import init_db, insert_calculation
from visitor import get_or_create_visitor_id, build_tracking_fields, VISITOR_COOKIE_NAME, VISITOR_COOKIE_MAX_AGE

app = Flask(__name__)

# Registry describing every supported school. Adding a new school means:
#   1. adding an entry here,
#   2. adding its table schema to database.SCHOOL_SCHEMAS,
#   3. adding validate_<slug> / calculate_<slug> to scoring.py,
#   4. adding templates/<slug>.html.
SCHOOLS = {
    "fst": {
        "name": "FST",
        "full_name": "Faculté des Sciences de Tunis",
        "description": "Score based on M1/M2/M3 averages, two-year class ranking bonuses, and the Bac average.",
        "table": "fst_calculations",
    },
    "issat": {
        "name": "ISSAT Sousse",
        "full_name": "Institut Supérieur des Sciences Appliquées et de Technologie de Sousse",
        "description": "A compact formula combining the three yearly averages with the Bac average.",
        "table": "issat_calculations",
    },
    "insat": {
        "name": "INSAT",
        "full_name": "Institut National des Sciences Appliquées et de Technologie",
        "description": "Multi-step formula: weighted academic average, three years of class ranking, plus age and Bac bonuses.",
        "table": "insat_calculations",
    },
}


@app.context_processor
def inject_schools():
    """Make the school registry available to every template (navbar)."""
    return {"schools": SCHOOLS}


@app.before_request
def ensure_visitor_cookie():
    """
    Make sure every request has access to a visitor_id, without requiring
    any account. The cookie itself is (re)issued in after_request below
    if it was just created.
    """
    request.visitor_id, request.visitor_is_new = get_or_create_visitor_id()


@app.after_request
def persist_visitor_cookie(response):
    if getattr(request, "visitor_is_new", False):
        response.set_cookie(
            VISITOR_COOKIE_NAME,
            request.visitor_id,
            max_age=VISITOR_COOKIE_MAX_AGE,
            httponly=True,
            samesite="Lax",
        )
    return response


@app.route("/")
def home():
    return render_template("index.html", schools=SCHOOLS)


@app.route("/fst", methods=["GET", "POST"])
def fst():
    errors, result, submitted = {}, None, {}
    if request.method == "POST":
        submitted = request.form.to_dict()
        errors, data = scoring.validate_fst(request.form)
        if not errors:
            score = scoring.calculate_fst(data)
            row = {**data, "calculated_score": score, **build_tracking_fields(request.visitor_id)}
            insert_calculation(SCHOOLS["fst"]["table"], row)
            result = {"calculated_score": score, "inputs": data, "intermediate": None}

    return render_template("fst.html", school=SCHOOLS["fst"], errors=errors, result=result, submitted=submitted)


@app.route("/issat", methods=["GET", "POST"])
def issat():
    errors, result, submitted = {}, None, {}
    if request.method == "POST":
        submitted = request.form.to_dict()
        errors, data = scoring.validate_issat(request.form)
        if not errors:
            score = scoring.calculate_issat(data)
            row = {**data, "calculated_score": score, **build_tracking_fields(request.visitor_id)}
            insert_calculation(SCHOOLS["issat"]["table"], row)
            result = {"calculated_score": score, "inputs": data, "intermediate": None}

    return render_template("issat.html", school=SCHOOLS["issat"], errors=errors, result=result, submitted=submitted)


@app.route("/insat", methods=["GET", "POST"])
def insat():
    errors, result, submitted = {}, None, {}
    if request.method == "POST":
        submitted = request.form.to_dict()
        errors, data = scoring.validate_insat(request.form)
        if not errors:
            breakdown = scoring.calculate_insat(data)
            row = {**data, **breakdown, **build_tracking_fields(request.visitor_id)}
            insert_calculation(SCHOOLS["insat"]["table"], row)
            result = {
                "calculated_score": breakdown["calculated_score"],
                "inputs": data,
                "intermediate": breakdown,
            }

    return render_template("insat.html", school=SCHOOLS["insat"], errors=errors, result=result, submitted=submitted)


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
