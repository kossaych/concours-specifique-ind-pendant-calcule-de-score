"""
scoring.py
----------
Input validation and score-calculation formulas for each engineering
school. Each validate_* function returns (errors, cleaned_data):
  - errors: dict of {field_name: friendly message}, empty if all good
  - cleaned_data: dict of parsed numeric values (only trustworthy when
    errors is empty)
Each calculate_* function assumes cleaned, validated input.
"""

# Configurable competition year used by the INSAT birth-year bonus (B1).
# Update this once per admission cycle.
CURRENT_COMPETITION_YEAR = 2026

CURRENT_YEAR = 2026  # used to sanity-bound birth-year input


def _parse_float(raw, field_label, errors, min_value=0, max_value=20):
    try:
        value = float(raw)
    except (TypeError, ValueError):
        errors[field_label] = f"{field_label} must be a number."
        return None
    if value < min_value or value > max_value:
        errors[field_label] = f"{field_label} must be between {min_value} and {max_value}."
        return None
    return value


def _parse_int(raw, field_label, errors, min_value=1, max_value=None):
    try:
        value = int(raw)
    except (TypeError, ValueError):
        errors[field_label] = f"{field_label} must be a whole number."
        return None
    if value < min_value:
        errors[field_label] = f"{field_label} must be at least {min_value}."
        return None
    if max_value is not None and value > max_value:
        errors[field_label] = f"{field_label} must be at most {max_value}."
        return None
    return value


# ---------------------------------------------------------------- FST ----
def validate_fst(form):
    errors = {}
    data = {}
    data["mb"] = _parse_float(form.get("mb"), "Bac average (MB)", errors)
    data["m1"] = _parse_float(form.get("m1"), "M1", errors)
    data["m2"] = _parse_float(form.get("m2"), "M2", errors)
    data["m3"] = _parse_float(form.get("m3"), "M3", errors)
    data["effectif1"] = _parse_int(form.get("effectif1"), "Effectif 1", errors, min_value=1)
    data["effectif2"] = _parse_int(form.get("effectif2"), "Effectif 2", errors, min_value=1)

    # Ranks depend on effectifs, so only validate range once effectif is known
    if data["effectif1"] is not None:
        data["r1"] = _parse_int(form.get("r1"), "Rank 1", errors, min_value=1, max_value=data["effectif1"])
    else:
        data["r1"] = _parse_int(form.get("r1"), "Rank 1", errors, min_value=1)

    if data["effectif2"] is not None:
        data["r2"] = _parse_int(form.get("r2"), "Rank 2", errors, min_value=1, max_value=data["effectif2"])
    else:
        data["r2"] = _parse_int(form.get("r2"), "Rank 2", errors, min_value=1)

    return errors, data


def calculate_fst(d):
    score = (
        (2 * d["m1"] + 2 * d["m2"] + d["m3"])
        + 50 * (1 - d["r1"] / d["effectif1"])
        + 50 * (1 - d["r2"] / d["effectif2"])
        + 10 * (d["mb"] - 13)
    )
    return round(score, 2)


# ------------------------------------------------------------- ISSAT -----
def validate_issat(form):
    errors = {}
    data = {}
    data["mb"] = _parse_float(form.get("mb"), "Bac average (MB)", errors)
    data["m1"] = _parse_float(form.get("m1"), "M1", errors)
    data["m2"] = _parse_float(form.get("m2"), "M2", errors)
    data["m3"] = _parse_float(form.get("m3"), "M3", errors)
    return errors, data


def calculate_issat(d):
    score = ((2 * d["m1"] + 2 * d["m2"] + d["m3"]) / 5) + 2 * (d["mb"] - 12)
    return round(score, 2)


# -------------------------------------------------------------- INSAT ----
def validate_insat(form):
    errors = {}
    data = {}
    data["mb"] = _parse_float(form.get("mb"), "Bac average (MB)", errors)
    data["birth_year"] = _parse_int(
        form.get("birth_year"), "Birth year", errors,
        min_value=CURRENT_YEAR - 60, max_value=CURRENT_YEAR - 14,
    )
    data["m1"] = _parse_float(form.get("m1"), "M1", errors)
    data["m2"] = _parse_float(form.get("m2"), "M2", errors)
    data["m3"] = _parse_float(form.get("m3"), "M3", errors)

    data["effectif1"] = _parse_int(form.get("effectif1"), "Effectif 1", errors, min_value=1)
    data["effectif2"] = _parse_int(form.get("effectif2"), "Effectif 2", errors, min_value=1)
    data["effectif3"] = _parse_int(form.get("effectif3"), "Effectif 3", errors, min_value=1)

    data["rank1"] = _parse_int(
        form.get("rank1"), "Rank 1", errors, min_value=1,
        max_value=data["effectif1"] if data["effectif1"] is not None else None,
    )
    data["rank2"] = _parse_int(
        form.get("rank2"), "Rank 2", errors, min_value=1,
        max_value=data["effectif2"] if data["effectif2"] is not None else None,
    )
    data["rank3"] = _parse_int(
        form.get("rank3"), "Rank 3", errors, min_value=1,
        max_value=data["effectif3"] if data["effectif3"] is not None else None,
    )

    return errors, data


def calculate_insat(d):
    """
    Returns a dict with every intermediate value plus the final score, so
    the result page can show the full breakdown.
    """
    mb = d["mb"]
    birth_year = d["birth_year"]
    m1, m2, m3 = d["m1"], d["m2"], d["m3"]

    # Step 1: weighted year average
    mg = (m1 + 2 * m2 + m3) / 4

    # Step 2: M
    if mg >= 15:
        m_value = 100.0
    else:
        m_value = 20 * (mg - 10)

    # Step 3: per-year rank scores
    def rank_score(rank, effectif):
        ri = (rank - 1) / effectif
        if ri < 0.3:
            return 100 - (700 * ri / 3)
        return 0.0

    r1 = rank_score(d["rank1"], d["effectif1"])
    r2 = rank_score(d["rank2"], d["effectif2"])
    r3 = rank_score(d["rank3"], d["effectif3"])

    # Step 4: average rank score
    r_average = (r1 + r2 + r3) / 3

    # Step 5: birth-year bonus
    b1 = 5 if birth_year >= (CURRENT_COMPETITION_YEAR - 22) else 0

    # Step 6: bac-average bonus
    if mb >= 15:
        b2 = 10
    elif mb >= 14:
        b2 = 7
    elif mb >= 13:
        b2 = 5
    else:
        b2 = 0

    # Step 7: final score
    total = 0.5 * m_value + 0.5 * r_average + b1 + b2

    return {
        "mg": round(mg, 3),
        "m_value": round(m_value, 3),
        "r1": round(r1, 3),
        "r2": round(r2, 3),
        "r3": round(r3, 3),
        "r_average": round(r_average, 3),
        "b1": b1,
        "b2": b2,
        "calculated_score": round(total, 2),
    }
