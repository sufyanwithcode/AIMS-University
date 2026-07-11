"""
AIMS University Portal — Flask application.

A UK-headquartered university with a global campus network.
Serves the public site plus a student portal, and exposes
/health (for K8s + load-balancer checks) and /metrics (Prometheus).
"""
import os
import time
import random
import platform

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, Response, jsonify,
)
from prometheus_client import (
    Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-me-in-production")

# ---------------------------------------------------------------------------
# University configuration (edit these — no code changes needed elsewhere)
# ---------------------------------------------------------------------------
UNIVERSITY = {
    "name": "AIMS University",
    "tagline": "United Kingdom · Advancing Innovation, Minds & Science",
    "hq": "Canary Wharf, London, United Kingdom",
    "phone": "0317-8939754",
    "email": "admissions@aims.ac.uk",
}

# 22 campuses across 18 countries; Global HQ is London.
CAMPUSES = [
    {"city": "London",       "country": "United Kingdom",       "region": "United Kingdom & Europe", "hq": True, "phone": "0317-8939754"},
    {"city": "Manchester",   "country": "United Kingdom",       "region": "United Kingdom & Europe"},
    {"city": "Birmingham",   "country": "United Kingdom",       "region": "United Kingdom & Europe"},
    {"city": "Edinburgh",    "country": "United Kingdom",       "region": "United Kingdom & Europe"},
    {"city": "Leeds",        "country": "United Kingdom",       "region": "United Kingdom & Europe"},
    {"city": "Berlin",       "country": "Germany",              "region": "United Kingdom & Europe"},
    {"city": "Paris",        "country": "France",               "region": "United Kingdom & Europe"},
    {"city": "Istanbul",     "country": "Turkey",               "region": "Middle East & Africa"},
    {"city": "Dubai",        "country": "United Arab Emirates", "region": "Middle East & Africa"},
    {"city": "Doha",         "country": "Qatar",                "region": "Middle East & Africa"},
    {"city": "Riyadh",       "country": "Saudi Arabia",         "region": "Middle East & Africa"},
    {"city": "Cairo",        "country": "Egypt",                "region": "Middle East & Africa"},
    {"city": "Lagos",        "country": "Nigeria",              "region": "Middle East & Africa"},
    {"city": "Nairobi",      "country": "Kenya",                "region": "Middle East & Africa"},
    {"city": "Karachi",      "country": "Pakistan",             "region": "Asia-Pacific", "phone": "0317-8939754"},
    {"city": "Delhi",        "country": "India",                "region": "Asia-Pacific"},
    {"city": "Kuala Lumpur", "country": "Malaysia",             "region": "Asia-Pacific"},
    {"city": "Singapore",    "country": "Singapore",            "region": "Asia-Pacific"},
    {"city": "Beijing",      "country": "China",                "region": "Asia-Pacific"},
    {"city": "Sydney",       "country": "Australia",            "region": "Asia-Pacific"},
    {"city": "Toronto",      "country": "Canada",               "region": "North America"},
    {"city": "New York",     "country": "United States",        "region": "North America"},
]

# 40 programs across seven schools.
SCHOOLS = [
    {"school": "School of Computing & Digital Technologies", "programs": [
        ("BSc Computer Science", "Algorithms, systems, and the theory behind modern computing."),
        ("BSc Software Engineering", "Designing, building, and shipping reliable software at scale."),
        ("BSc Data Science", "Turning data into decisions with statistics and machine learning."),
        ("BSc Artificial Intelligence", "Building systems that learn, reason, and adapt."),
        ("BSc Cyber Security", "Defending systems, networks, and people from real threats."),
        ("BSc Information Technology", "Networks, infrastructure, and enterprise systems."),
        ("BSc Games Development", "Engines, graphics, and interactive design."),
        ("MSc Data Science & AI", "Advanced machine learning and large-scale data engineering."),
    ]},
    {"school": "School of Engineering", "programs": [
        ("BEng Electrical & Electronic Engineering", "Circuits, power, control, and embedded systems."),
        ("BEng Mechanical Engineering", "Mechanics, thermodynamics, and design."),
        ("BEng Civil Engineering", "Structures, transport, and the built environment."),
        ("BEng Aerospace Engineering", "Aerodynamics, propulsion, and flight systems."),
        ("BEng Chemical Engineering", "Process design and sustainable manufacturing."),
        ("MEng Robotics & Automation", "Autonomous systems and intelligent machines."),
    ]},
    {"school": "AIMS Business School", "programs": [
        ("BSc Business Administration", "Leadership, strategy, and operations for a connected world."),
        ("BSc Accounting & Finance", "Financial reporting, analysis, and markets."),
        ("BSc Economics", "Micro, macro, and the data behind policy."),
        ("BSc Marketing", "Brand, digital, and consumer behaviour."),
        ("BSc International Business", "Global trade, culture, and management."),
        ("Master of Business Administration (MBA)", "An accelerated path to senior leadership."),
    ]},
    {"school": "School of Health & Medicine", "programs": [
        ("MBBS Medicine", "A five-year path to becoming a physician."),
        ("BSc Nursing", "Evidence-based, compassionate clinical care."),
        ("BSc Pharmacy", "Pharmacology, formulation, and patient safety."),
        ("BSc Biomedical Science", "The science underpinning modern medicine."),
        ("BSc Public Health", "Population health, epidemiology, and policy."),
    ]},
    {"school": "School of Law", "programs": [
        ("LLB Law", "The foundations of legal practice and reasoning."),
        ("LLM International Law", "Cross-border law, human rights, and trade."),
    ]},
    {"school": "School of Sciences", "programs": [
        ("BSc Mathematics", "Pure and applied mathematics for a data-driven world."),
        ("BSc Physics", "From quantum mechanics to astrophysics."),
        ("BSc Chemistry", "Molecules, materials, and reactions."),
        ("BSc Biology", "Life at every scale, from cells to ecosystems."),
        ("BSc Environmental Science", "Climate, sustainability, and the planet."),
    ]},
    {"school": "School of Arts, Humanities & Social Sciences", "programs": [
        ("BA English & Literature", "Language, texts, and critical thinking."),
        ("BA Psychology", "The science of mind and behaviour."),
        ("BA Sociology", "Society, culture, and social change."),
        ("BA Media & Communications", "Journalism, film, and digital media."),
        ("BA Graphic Design", "Visual communication and creative craft."),
        ("BArch Architecture", "Design, space, and the built environment."),
        ("BA International Relations", "Diplomacy, politics, and global affairs."),
        ("BA Education", "Teaching, learning, and educational leadership."),
    ]},
]

# ---------------------------------------------------------------------------
# Sample student directory (1,000 records). Generated deterministically so the
# roster is stable across requests. Replace with your real data source.
# NOTE: real student/passport data must never be committed to a repository.
# ---------------------------------------------------------------------------
_FIRST = ["Sufyan", "Ayesha", "Bilal", "Fatima", "Hamza", "Sara", "Omar", "Zara", "Ali",
          "Mariam", "Yusuf", "Aisha", "Ibrahim", "Noor", "Hassan", "Layla", "Daniel", "Emma",
          "James", "Olivia", "Liam", "Sophia", "Noah", "Chloe", "Ethan", "Mia", "Lucas", "Ava",
          "Arjun", "Priya", "Rohan", "Ananya", "Wei", "Mei", "Chen", "Ling", "Kwame", "Amara",
          "Chidi", "Zainab", "David", "Grace", "Michael", "Hannah", "Adam", "Leila", "Karim",
          "Yara", "Sofia", "Mateo"]
_LAST = ["Ahmed", "Khan", "Hussain", "Noor", "Sheikh", "Malik", "Raza", "Iqbal", "Butt",
         "Chaudhry", "Smith", "Jones", "Williams", "Brown", "Taylor", "Wilson", "Patel",
         "Sharma", "Singh", "Gupta", "Wang", "Li", "Zhang", "Chen", "Okafor", "Adeyemi",
         "Mensah", "Nakamura", "Garcia", "Rossi", "Muller", "Dubois", "Al-Farsi", "Hassan",
         "Ibrahim", "Abdullah", "Osei", "Kimani", "Yilmaz", "Ali"]


def _build_students(n):
    named = [
        {"id": "AIMS-2025-001", "name": "Sufyan Ahmed",  "program": "BSc Computer Science",        "campus": "London",     "year": 3},
        {"id": "AIMS-2025-002", "name": "Ayesha Khan",   "program": "BSc Software Engineering",    "campus": "Karachi",    "year": 2},
        {"id": "AIMS-2025-003", "name": "Bilal Hussain", "program": "BSc Data Science",            "campus": "Dubai",      "year": 1},
        {"id": "AIMS-2025-004", "name": "Fatima Noor",   "program": "BSc Cyber Security",          "campus": "London",     "year": 4},
        {"id": "AIMS-2025-005", "name": "Hamza Sheikh",  "program": "BSc Artificial Intelligence", "campus": "Manchester", "year": 2},
    ]
    all_programs = [p[0] for s in SCHOOLS for p in s["programs"]]
    cities = [c["city"] for c in CAMPUSES]
    rng = random.Random(42)  # fixed seed -> stable roster
    out = list(named)
    for i in range(len(named) + 1, n + 1):
        out.append({
            "id": f"AIMS-2025-{i:03d}",
            "name": f"{rng.choice(_FIRST)} {rng.choice(_LAST)}",
            "program": rng.choice(all_programs),
            "campus": rng.choice(cities),
            "year": rng.randint(1, 4),
        })
    return out


STUDENTS = _build_students(1000)

STATS = {
    "programs": sum(len(s["programs"]) for s in SCHOOLS),
    "campuses": len(CAMPUSES),
    "countries": len({c["country"] for c in CAMPUSES}),
    "students": len(STUDENTS),
}

# ---------------------------------------------------------------------------
# Prometheus metrics
# ---------------------------------------------------------------------------
REQUEST_COUNT = Counter(
    "aims_http_requests_total", "Total HTTP requests",
    ["method", "endpoint", "http_status"],
)
REQUEST_LATENCY = Histogram(
    "aims_http_request_duration_seconds", "HTTP request latency", ["endpoint"],
)


@app.before_request
def _start_timer():
    request._start_time = time.time()


@app.after_request
def _record_metrics(response):
    if hasattr(request, "_start_time"):
        REQUEST_LATENCY.labels(request.endpoint or "unknown").observe(time.time() - request._start_time)
    REQUEST_COUNT.labels(request.method, request.endpoint or "unknown", response.status_code).inc()
    return response


def ctx():
    """Common template context available to every page."""
    return {"u": UNIVERSITY, "year": time.strftime("%Y"), "stats": STATS, "campuses": CAMPUSES}


# ---------------------------------------------------------------------------
# Public pages
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html", schools=SCHOOLS, **ctx())


@app.route("/programs")
def programs():
    return render_template("programs.html", schools=SCHOOLS, **ctx())


@app.route("/campuses")
def campuses():
    regions = []
    for c in CAMPUSES:
        if c["region"] not in regions:
            regions.append(c["region"])
    grouped = [(r, [c for c in CAMPUSES if c["region"] == r]) for r in regions]
    return render_template("campuses.html", grouped=grouped, **ctx())


@app.route("/about")
def about():
    return render_template("about.html", **ctx())


@app.route("/admissions")
def admissions():
    return render_template("admissions.html", **ctx())


@app.route("/contact")
def contact():
    return render_template("contact.html", **ctx())


# ---------------------------------------------------------------------------
# Student portal (demo auth — replace with a real identity provider)
# ---------------------------------------------------------------------------
@app.route("/portal", methods=["GET", "POST"])
def portal():
    if request.method == "POST":
        student_id = request.form.get("student_id", "").strip()
        password = request.form.get("password", "").strip()
        match = next((s for s in STUDENTS if s["id"] == student_id), None)
        if match and password == "demo":
            session["student"] = match
            return redirect(url_for("dashboard"))
        flash("Invalid student ID or password. Try ID 'AIMS-2025-001' / password 'demo'.")
    return render_template("portal.html", **ctx())


def _to_int(value, default):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


@app.route("/portal/dashboard")
def dashboard():
    student = session.get("student")
    if not student:
        return redirect(url_for("portal"))

    q = request.args.get("q", "").strip()
    page = max(1, _to_int(request.args.get("page", 1), 1))
    per_page = 20

    if q:
        needle = q.lower()
        filtered = [s for s in STUDENTS
                    if needle in f"{s['id']} {s['name']} {s['program']} {s['campus']}".lower()]
    else:
        filtered = STUDENTS

    total = len(filtered)
    pages = max(1, (total + per_page - 1) // per_page)
    page = min(page, pages)
    start = (page - 1) * per_page
    rows = filtered[start:start + per_page]

    return render_template("dashboard.html", student=student, rows=rows,
                           total=total, page=page, pages=pages, q=q, **ctx())


@app.route("/portal/logout")
def logout():
    session.pop("student", None)
    return redirect(url_for("portal"))


# ---------------------------------------------------------------------------
# Operational endpoints
# ---------------------------------------------------------------------------
@app.route("/health")
def health():
    return jsonify(
        status="healthy",
        service="aims-university-portal",
        host=platform.node(),
        version=os.environ.get("APP_VERSION", "1.0.0"),
    )


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)), debug=False)
