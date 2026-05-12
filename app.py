import os
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-change-in-prod")

# ── Change all your links here — one place, applies everywhere ────
SITE = {
    "name":        "Abasiekeme Hanson",
    "title":       "AI Engineer & Automation Developer",
    "email":       "hansonabasiekeme2@gmail.com",
    "location":    "Lagos, Nigeria",
    "github":      "https://github.com/Tblqck",
    "linkedin":    "https://www.linkedin.com/in/abasiekeme-hanson",
    "twitter":     "",          # add your handle URL or leave blank to hide
    "telegram":    "",          # e.g. "https://t.me/yourhandle"
}

@app.context_processor
def inject_site():
    return {"site": SITE}


def load_data(filename):
    path = os.path.join(os.path.dirname(__file__), "data", filename)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


@app.route("/")
def index():
    projects = load_data("projects.json")
    featured = [p for p in projects if p.get("featured")][:3]
    skills = load_data("skills.json")
    return render_template("index.html", featured_projects=featured, skills=skills)


@app.route("/about")
def about():
    skills = load_data("skills.json")
    return render_template("about.html", skills=skills)


@app.route("/projects")
def projects():
    projects = load_data("projects.json")
    return render_template("projects.html", projects=projects)


@app.route("/projects/<slug>")
def project_detail(slug):
    projects = load_data("projects.json")
    project = next((p for p in projects if p["id"] == slug), None)
    if not project:
        return render_template("404.html"), 404
    return render_template("project_detail.html", project=project)


@app.route("/cv/download")
def cv_download():
    from flask import send_file
    cv_path = os.path.join(os.path.dirname(__file__), "static", "docs", "Abasiekeme_Hanson_CV.pdf")
    if os.path.exists(cv_path):
        return send_file(cv_path, as_attachment=True, download_name="Abasiekeme_Hanson_CV.pdf")
    return "CV file not found. Run generate_cv.py first.", 404


def send_contact_email(name: str, email: str, subject: str, message: str) -> None:
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASS")
    to_email  = os.getenv("CONTACT_TO", smtp_user)

    subject_labels = {
        "job": "Job Opportunity",
        "collab": "Collaboration",
        "project": "Project / Contract",
        "general": "General",
    }
    subject_label = subject_labels.get(subject, subject)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"[Portfolio] {subject_label} — {name}"
    msg["From"]    = smtp_user
    msg["To"]      = to_email
    msg["Reply-To"] = email

    body = (
        f"Name:    {name}\n"
        f"Email:   {email}\n"
        f"Subject: {subject_label}\n\n"
        f"{message}"
    )
    msg.attach(MIMEText(body, "plain"))

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.sendmail(smtp_user, to_email, msg.as_string())


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        name    = data.get("name", "").strip()
        email   = data.get("email", "").strip()
        subject = data.get("subject", "general").strip()
        message = data.get("message", "").strip()

        if not name or not email or not message:
            return jsonify({"success": False, "message": "Missing required fields."}), 400

        try:
            send_contact_email(name, email, subject, message)
            return jsonify({"success": True, "message": "Message received."})
        except Exception as e:
            app.logger.error("Contact email failed: %s", e)
            return jsonify({"success": False, "message": "Failed to send."}), 500

    return render_template("contact.html")


@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")
