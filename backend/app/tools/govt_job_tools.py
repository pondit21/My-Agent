from datetime import date
from typing import Literal

# Verified official Bangladesh government portals (never invent circular URLs)
OFFICIAL_GOVT_PORTALS: list[dict[str, str]] = [
    {
        "name": "Bangladesh National Portal (বাংলাদেশ জাতীয় তথ্য বাতায়ন)",
        "url": "https://bangladesh.gov.bd",
        "purpose": "Official ministry and department notices & circulars.",
    },
    {
        "name": "Teletalk All Jobs Portal",
        "url": "https://alljobs.teletalk.com.bd",
        "purpose": "Official online application portal for Bangladesh government jobs.",
    },
    {
        "name": "Bangladesh Public Service Commission (BPSC)",
        "url": "https://bpsc.gov.bd",
        "purpose": "Official circulars, exam schedules, and results for BPSC recruitments.",
    },
    {
        "name": "Directorate of Primary Education (DPE)",
        "url": "https://dpe.gov.bd",
        "purpose": "Primary school assistant teacher and related circulars.",
    },
]

EDUCATION_RANK: dict[str, int] = {
    "ssc": 1,
    "hsc": 2,
    "diploma": 2,
    "bachelor": 3,
    "masters": 4,
}


def check_deadline_status(deadline: date) -> dict[str, object]:
    """Calculate whether a circular application deadline is open or expired."""
    today = date.today()
    days_remaining = (deadline - today).days
    return {
        "deadline": deadline.isoformat(),
        "is_expired": days_remaining < 0,
        "days_remaining": max(days_remaining, 0),
        "status": "expired" if days_remaining < 0 else "open",
    }


def check_basic_eligibility(
    user_education: Literal["ssc", "hsc", "diploma", "bachelor", "masters"],
    required_education: Literal["ssc", "hsc", "diploma", "bachelor", "masters"],
    age: int,
    max_age_limit: int = 30,
) -> dict[str, object]:
    """
    Perform a deterministic baseline eligibility check for Bangladesh Govt Jobs.
    Always remind users to verify circular-specific requirements in the official PDF.
    """
    edu_ok = EDUCATION_RANK[user_education] >= EDUCATION_RANK[required_education]
    age_ok = 18 <= age <= max_age_limit

    reasons: list[str] = []
    if not edu_ok:
        reasons.append(
            f"Minimum required education is '{required_education.upper()}', "
            f"but provided '{user_education.upper()}'."
        )
    if not age_ok:
        reasons.append(f"Age must be between 18 and {max_age_limit} (provided {age}).")

    return {
        "is_eligible": edu_ok and age_ok,
        "education_match": edu_ok,
        "age_match": age_ok,
        "reasons": reasons,
        "note": "Always verify exact age cutoff date, quota, and experience in the official circular.",
    }
