
import os

from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()

app = Flask(__name__)

# Session security
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "temporary-local-key"
)

# Database configuration
os.makedirs(app.instance_path, exist_ok=True)

database_url = os.environ.get("DATABASE_URL")

if database_url:
    database_url = database_url.replace(
        "postgres://", "postgresql://", 1
    )

    database_url = database_url.replace(
        "postgresql://", "postgresql+psycopg2://", 1
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = database_url

else:
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        "sqlite:///" + os.path.join(
            app.instance_path,
            "abilitypath.db"
        )
    )

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# User Model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)


class CV(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(50))
    address = db.Column(db.String(200))

    university = db.Column(db.String(150))
    faculty = db.Column(db.String(150))
    department = db.Column(db.String(150))
    graduation_year = db.Column(db.String(20))

    technical_skills = db.Column(db.Text)
    soft_skills = db.Column(db.Text)
    languages = db.Column(db.Text)
    projects = db.Column(db.Text)
    experience = db.Column(db.Text)
class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(150), nullable=False)
    company = db.Column(db.String(150), nullable=False)
    field = db.Column(db.String(100), nullable=False)

    description = db.Column(db.Text)
    required_skills = db.Column(db.Text)

    work_type = db.Column(db.String(50))
    location = db.Column(db.String(150))
    level = db.Column(db.String(50))

    application_link = db.Column(db.String(300))


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    job_id = db.Column(
        db.Integer,
        db.ForeignKey("job.id"),
        nullable=False
    )

    status = db.Column(
        db.String(50),
        default="Pending"
    )

    applied_at = db.Column(
        db.DateTime,
        default=db.func.current_timestamp()
        
    )
    
    
class AccessibilitySettings(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        unique=True,
        nullable=False
    )

    simple_interface = db.Column(
        db.Boolean,
        default=True
    )

    sensory_friendly_mode = db.Column(
        db.Boolean,
        default=True
    )

    visual_guidance = db.Column(
        db.Boolean,
        default=True
    )

    routine_support = db.Column(
        db.Boolean,
        default=False
    )

    communication_style = db.Column(
        db.String(50),
        default="Clear and Simple"
    )


class RoutineTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    title = db.Column(db.String(150), nullable=False)

    description = db.Column(db.Text)

    is_completed = db.Column(
        db.Boolean,
        default=False
    )

    created_at = db.Column(
        db.DateTime,
        default=db.func.current_timestamp()
    )

# Assessment Model
class Assessment(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    python_score = db.Column(db.Integer, nullable=False)
    computer_score = db.Column(db.Integer, nullable=False)
    english_score = db.Column(db.Integer, nullable=False)
    problem_solving_score = db.Column(db.Integer, nullable=False)

    career_interest = db.Column(db.String(100), nullable=False)

    average_score = db.Column(db.Float, nullable=False)
    created_at = db.Column(
        db.DateTime,
        default=db.func.current_timestamp()
    )

    # Practical Assessment Scores
    practical_python_score = db.Column(db.Integer, nullable=True)
    practical_computer_score = db.Column(db.Integer, nullable=True)
    practical_english_score = db.Column(db.Integer, nullable=True)
    practical_problem_solving_score = db.Column(db.Integer, nullable=True)
    practical_average_score = db.Column(db.Float, nullable=True)

# Home Page

@app.route("/")
def home():
    return render_template("index.html")


# Signup Page
@app.route("/signup")
def signup_page():
    return render_template("signup.html")


# Register

@app.route("/register", methods=["POST"])
def register():
    try:
        data = request.get_json()

        if not data:
            return jsonify({"message": "Invalid data"}), 400

        full_name = data.get("full_name", "").strip()
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")

        if not full_name or not email or not password:
            return jsonify({"message": "All fields are required"}), 400

        if len(password) < 8:
            return jsonify({
                "message": "Password must be at least 8 characters"
            }), 400

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            return jsonify({"message": "Email already registered"}), 409

        new_user = User(
            full_name=full_name,
            email=email,
            password_hash=generate_password_hash(password)
        )

        db.session.add(new_user)
        db.session.commit()

        return jsonify({
            "message": "Account created successfully!"
        }), 201

    except Exception:
        db.session.rollback()
        app.logger.exception("Registration failed")

        return jsonify({
            "message": "Registration failed. Check server error."
        }), 500

# Login Page
@app.route("/login", methods=["GET"])
def login_page():
    return render_template("login.html")


# Login
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    if not data:
        return jsonify({"message": "Invalid data"}), 400

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    user = User.query.filter_by(email=email).first()

    if user and check_password_hash(user.password_hash, password):
        session["user_id"] = user.id
        session["user_name"] = user.full_name

        return jsonify({
            "message": "Login successful!",
            "user": user.full_name
        }), 200

    return jsonify({
        "message": "Invalid email or password"
    }), 401


# Dashboard

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    settings = AccessibilitySettings.query.filter_by(
        user_id=session["user_id"]
    ).first()

    sensory_mode = True
    simple_mode = True

    if settings:
        sensory_mode = settings.sensory_friendly_mode
        simple_mode = settings.simple_interface

    return render_template(
        "dashboard.html",
        user_name=session["user_name"],
        sensory_mode=sensory_mode,
        simple_mode=simple_mode
    )



# Skill Assessment Page

@app.route("/assessment")
def assessment():
    if "user_id" not in session:
        return redirect("/login")

    settings = AccessibilitySettings.query.filter_by(
        user_id=session["user_id"]
    ).first()

    visual_guidance = False

    if settings:
        visual_guidance = settings.visual_guidance

    return render_template(
        "assessment.html",
        user_name=session["user_name"],
        visual_guidance=visual_guidance
    )
@app.route("/build-cv")
def build_cv():
    if "user_id" not in session:
        return redirect("/login")

    return render_template("build_cv.html")
# Save Skill Assessment

@app.route("/save_practical_assessment", methods=["POST"])
def save_practical_assessment():

    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    data = request.get_json()

    if not data:
        return jsonify({"message": "Invalid data"}), 400

    answers = {
        "python": "8",
        "computer": "AVERAGE",
        "english": "Monday",
        "problem_solving": "A"
    }

    try:
        scores = {}

        for skill, correct_answer in answers.items():
            selected_answer = str(data.get(skill, ""))

            if not selected_answer:
                return jsonify({
                    "message": "Please answer all questions"
                }), 400

            scores[skill] = int(selected_answer == correct_answer)

        assessment = Assessment.query.filter_by(
            user_id=session["user_id"]
        ).order_by(
            Assessment.created_at.desc()
        ).first()

        if not assessment:
            return jsonify({
                "message": "Please complete Self-Assessment first"
            }), 400

        assessment.practical_python_score = scores["python"]
        assessment.practical_computer_score = scores["computer"]
        assessment.practical_english_score = scores["english"]
        assessment.practical_problem_solving_score = scores["problem_solving"]

        assessment.practical_average_score = (
            sum(scores.values()) / len(scores) * 100
        )

        db.session.commit()

        return jsonify({
            "message": "Practical assessment saved successfully!",
            "score": assessment.practical_average_score
        }), 200

    except Exception:
        db.session.rollback()
        app.logger.exception("Practical assessment save failed")
        return jsonify({
            "message": "Could not save practical assessment"
        }), 500

# Assessment History Page
@app.route("/assessment-history")
def assessment_history():

    if "user_id" not in session:
        return redirect("/login")

    assessments = Assessment.query.filter_by(
        user_id=session["user_id"]
    ).order_by(
        Assessment.created_at.desc()
    ).all()

    return render_template(
        "assessment_history.html",
        user_name=session["user_name"],
        assessments=assessments
    )

@app.route("/courses")
def courses():
    if "user_id" not in session:
        return redirect("/login")

    assessment = Assessment.query.filter_by(
        user_id=session["user_id"]
    ).order_by(
        Assessment.created_at.desc()
    ).first()

    recommendations = []

    if assessment:

        if assessment.python_score <= 3:
            recommendations.append({
                "title": "Python Programming for Beginners",
                "description": "Learn Python basics, variables, loops and functions.",
                "url": "https://learn.microsoft.com/en-us/training/paths/get-started-with-python-fundamentals/"
            })

        if assessment.computer_score <= 3:
            recommendations.append({
                "title": "Digital Skills",
                "description": "Improve your digital and computer skills.",
                "url": "https://www.open.edu/openlearn/digital-computing"
            })

        if assessment.english_score <= 3:
            recommendations.append({
                "title": "English Language Skills",
                "description": "Practice English grammar, vocabulary and communication.",
                "url": "https://learnenglish.britishcouncil.org/free-resources"
            })

        if assessment.problem_solving_score <= 3:
            recommendations.append({
                "title": "Problem Solving Practice",
                "description": "Develop logical thinking and analytical skills.",
                "url": "https://www.open.edu/openlearn/"
            })
        # Career Interest Recommendations

        if assessment.career_interest == "Technology":
            recommendations.append({
                "title": "IBM SkillsBuild - Technology Skills",
                "description": "Explore technology, AI, cybersecurity and data skills.",
                "url": "https://skillsbuild.org/"
            })

        elif assessment.career_interest == "Engineering":
            recommendations.append({
                "title": "MIT OpenCourseWare - Engineering",
                "description": "Explore engineering and scientific courses.",
                "url": "https://ocw.mit.edu/"
            })

        elif assessment.career_interest == "Design":
            recommendations.append({
                "title": "Autodesk Design Learning",
                "description": "Explore design and 3D modeling learning resources.",
                "url": "https://www.autodesk.com/learn"
            })

        elif assessment.career_interest == "Business":
            recommendations.append({
                "title": "edX - Business Courses",
                "description": "Explore business and management courses.",
                "url": "https://www.edx.org/learn/business"
            })

        elif assessment.career_interest == "Science":
            recommendations.append({
                "title": "MIT OpenCourseWare - Science",
                "description": "Explore science and mathematics resources.",
                "url": "https://ocw.mit.edu/"
            })

        elif assessment.career_interest == "Other":
            recommendations.append({
                "title": "edX - Explore Courses",
                "description": "Explore different subjects and career fields.",
                "url": "https://www.edx.org/learn"
            })
    return render_template(
        "courses.html",
        assessment=assessment,
        recommendations=recommendations
    )

# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/save_cv", methods=["POST"])
def save_cv():
    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    data = request.get_json()

    if not data:
        return jsonify({"message": "Invalid data"}), 400

    try:
        new_cv = CV(
            user_id=session["user_id"],
            full_name=data.get("full_name", "").strip(),
            email=data.get("email", "").strip(),
            phone=data.get("phone", "").strip(),
            address=data.get("address", "").strip(),
            university=data.get("university", "").strip(),
            faculty=data.get("faculty", "").strip(),
            department=data.get("department", "").strip(),
            graduation_year=data.get("graduation_year", "").strip(),
            technical_skills=data.get("technical_skills", "").strip(),
            soft_skills=data.get("soft_skills", "").strip(),
            languages=data.get("languages", "").strip(),
            projects=data.get("projects", "").strip(),
            experience=data.get("experience", "").strip()
        )
        db.session.add(new_cv)
        db.session.commit()

        return jsonify({
            "message": "CV saved successfully!"
        }), 201

    except Exception:
        db.session.rollback()
        app.logger.exception("CV saving failed")
        return jsonify({
            "message": "Could not save CV"
        }), 500
        db.session.add(new_cv)
        db.session.commit()

        return jsonify({"message": "CV saved successfully!"}), 201

    except Exception:
        db.session.rollback()
        app.logger.exception("CV saving failed")
        return jsonify({"message": "Could not save CV"}), 500


@app.route("/my-cv")
def my_cv():
    if "user_id" not in session:
        return redirect("/login")

    cv = CV.query.filter_by(
        user_id=session["user_id"]
    ).order_by(CV.id.desc()).first()

    if not cv:
        return "You have not created a CV yet."

    return render_template("my_cv.html", cv=cv)

@app.route("/edit-cv", methods=["GET", "POST"])
def edit_cv():
    if "user_id" not in session:
        return redirect("/login")

    cv = CV.query.filter_by(
        user_id=session["user_id"]
    ).order_by(CV.id.desc()).first()

    if not cv:
        return redirect("/build-cv")

    if request.method == "POST":
        cv.full_name = request.form.get("full_name", "").strip()
        cv.email = request.form.get("email", "").strip()
        cv.phone = request.form.get("phone", "").strip()
        cv.address = request.form.get("address", "").strip()
        cv.university = request.form.get("university", "").strip()
        cv.faculty = request.form.get("faculty", "").strip()
        cv.department = request.form.get("department", "").strip()
        cv.graduation_year = request.form.get("graduation_year", "").strip()
        cv.technical_skills = request.form.get("technical_skills", "").strip()
        cv.soft_skills = request.form.get("soft_skills", "").strip()
        cv.languages = request.form.get("languages", "").strip()
        cv.projects = request.form.get("projects", "").strip()
        cv.experience = request.form.get("experience", "").strip()

        db.session.commit()

        return redirect("/my-cv")

    return render_template("edit_cv.html", cv=cv)


@app.route("/jobs")
def jobs():

    if "user_id" not in session:
        return redirect("/login")

    jobs = Job.query.all()

    assessment = Assessment.query.filter_by(
        user_id=session["user_id"]
    ).order_by(
        Assessment.created_at.desc()
    ).first()

    recommendations = []

    if assessment:
        for job in jobs:

            match_score = 0

            job_field = (job.field or "").lower()
            required_skills = (job.required_skills or "").lower()

            career_interest = assessment.career_interest.lower()

            if career_interest in job_field:
                match_score += 40

            if assessment.python_score >= 3 and "python" in required_skills:
                match_score += 15

            if assessment.computer_score >= 3 and (
                "computer" in required_skills
                or "excel" in required_skills
            ):
                match_score += 15

            if assessment.english_score >= 3 and "english" in required_skills:
                match_score += 15

            if assessment.problem_solving_score >= 3 and (
                "problem solving" in required_skills
                or "analytical" in required_skills
            ):
                match_score += 15

            recommendations.append({
                "job": job,
                "match_score": match_score,
                "recommended": match_score >= 40
            })

        recommendations.sort(
            key=lambda item: item["match_score"],
            reverse=True
        )

    else:
        recommendations = [
            {
                "job": job,
                "match_score": 0,
                "recommended": False
            }
            for job in jobs
        ]

    return render_template(
        "jobs.html",
        jobs=jobs,
        recommendations=recommendations,
        assessment=assessment
    )

@app.route("/job-details/<int:job_id>")
def job_details(job_id):
    if "user_id" not in session:
        return redirect("/login")

    job = Job.query.get_or_404(job_id)

    return render_template(
        "job_details.html",
        job=job
    )


@app.route("/my-applications")
def my_applications():

    if "user_id" not in session:
        return redirect("/login")

    applications = db.session.query(
        Application, Job
    ).join(
        Job, Application.job_id == Job.id
    ).filter(
        Application.user_id == session["user_id"]
    ).all()

    return render_template(
        "my_applications.html",
        applications=applications
    )

@app.route("/profile")
def profile():

    if "user_id" not in session:
        return redirect("/login")

    user = User.query.get_or_404(session["user_id"])

    return render_template(
        "profile.html",
        user=user
    )


@app.route("/update-profile", methods=["POST"])
def update_profile():

    if "user_id" not in session:
        return redirect("/login")

    user = User.query.get_or_404(session["user_id"])

    full_name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip()

    if not full_name or not email:
        return "Name and email are required.", 400

    existing_email = User.query.filter(
        User.email == email,
        User.id != user.id
    ).first()

    if existing_email:
        return "This email is already registered.", 400

    user.full_name = full_name
    user.email = email

    db.session.commit()

    session["user_name"] = user.full_name

    return redirect("/profile")

@app.route("/delete-application/<int:application_id>", methods=["POST"])
def delete_application(application_id):

    if "user_id" not in session:
        return redirect("/login")

    application = Application.query.filter_by(
        id=application_id,
        user_id=session["user_id"]
    ).first_or_404()

    db.session.delete(application)
    db.session.commit()

    return redirect("/my-applications")

@app.route("/update-application-status/<int:application_id>", methods=["POST"])
def update_application_status(application_id):

    if "user_id" not in session:
        return redirect("/login")

    application = Application.query.filter_by(
        id=application_id,
        user_id=session["user_id"]
    ).first_or_404()

    new_status = request.form.get("status")

    allowed_statuses = ["Pending", "Accepted", "Rejected"]

    if new_status in allowed_statuses:
        application.status = new_status
        db.session.commit()

    return redirect("/my-applications")

@app.route("/accessibility-settings", methods=["GET", "POST"])
def accessibility_settings():
    if "user_id" not in session:
        return redirect("/login")

    settings = AccessibilitySettings.query.filter_by(
        user_id=session["user_id"]
    ).first()

    if not settings:
        settings = AccessibilitySettings(
            user_id=session["user_id"]
        )
        db.session.add(settings)
        db.session.commit()

    if request.method == "POST":
        settings.simple_interface = "simple_interface" in request.form
        settings.sensory_friendly_mode = "sensory_friendly_mode" in request.form
        settings.visual_guidance = "visual_guidance" in request.form
        settings.routine_support = "routine_support" in request.form
        settings.communication_style = request.form.get(
            "communication_style", "Clear and Simple"
        )

        db.session.commit()
        return redirect("/accessibility-settings")

    return render_template(
        "accessibility_settings.html",
        settings=settings 
    )
    @app.route("/add-sample-jobs")
    def add_sample_jobs():

      if "user_id" not in session:
        return redirect("/login")

    job_links = {
        "Python Developer Intern":
            "https://jobs.abmegypt.net/job/?id=63",

        "Junior Data Analyst":
            "https://www.drjobpro.com/egypt/jobs/junior-data-analyst-cairo-maxab-MTXLE45J270YZVK",

        "Engineering Trainee":
            "https://www.hitachienergy.com/careers/open-jobs/details/JID3-206669"
    }

    updated_count = 0

    try:
        for title, link in job_links.items():
            job = Job.query.filter_by(title=title).first()

            if job:
                job.application_link = link
                updated_count += 1

        db.session.commit()

        return f"Updated {updated_count} existing jobs successfully!"

    except Exception:
        db.session.rollback()
        app.logger.exception("Updating job links failed")
        return "Could not update job links."

@app.route("/apply/<int:job_id>", methods=["POST"])
def apply_job(job_id):

    if "user_id" not in session:
        return redirect("/login")

    job = Job.query.get_or_404(job_id)

    existing_application = Application.query.filter_by(
        user_id=session["user_id"],
        job_id=job.id
    ).first()

    if existing_application:
        return "You have already applied for this job!"

    new_application = Application(
        user_id=session["user_id"],
        job_id=job.id
    )

    db.session.add(new_application)
    db.session.commit()

    return redirect("/jobs")
@app.route("/save_assessment", methods=["POST"])
def save_assessment():
    if "user_id" not in session:
        return jsonify({"message": "Please login first."}), 401

    try:
        data = request.get_json()

        python_score = int(data.get("python"))
        computer_score = int(data.get("computer"))
        english_score = int(data.get("english"))
        problem_solving_score = int(data.get("problem_solving"))
        career_interest = data.get("career", "").strip()

        scores = [
            python_score,
            computer_score,
            english_score,
            problem_solving_score
        ]

        if any(score < 1 or score > 5 for score in scores):
            return jsonify({"message": "Scores must be between 1 and 5."}), 400

        if not career_interest:
            return jsonify({"message": "Please select a career field."}), 400

        average = sum(scores) / len(scores)

        assessment = Assessment(
            user_id=session["user_id"],
            python_score=python_score,
            computer_score=computer_score,
            english_score=english_score,
            problem_solving_score=problem_solving_score,
            career_interest=career_interest,
            average_score=average
        )

        db.session.add(assessment)
        db.session.commit()

        return jsonify({
            "message": "Assessment saved successfully!",
            "average": round(average, 2)
        }), 200

    except (ValueError, TypeError):
        return jsonify({"message": "Please enter valid scores."}), 400

    except Exception as error:
        db.session.rollback()
        print("Assessment Error:", error)
        return jsonify({"message": "Could not save assessment."}), 500

# Run Application
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        
        print("TOTAL ASSESSMENTS:", Assessment.query.count())

        print(
            "YOUR ASSESSMENTS:",
        )
        
@app.route("/routine-support", methods=["GET", "POST"])
def routine_support():
    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")

        if title:
            new_task = RoutineTask(
                user_id=session["user_id"],
                title=title,
                description=description
            )

            db.session.add(new_task)
            db.session.commit()

        return redirect("/routine-support")

    tasks = RoutineTask.query.filter_by(
        user_id=session["user_id"]
    ).order_by(RoutineTask.created_at.desc()).all()

    return render_template(
        "routine_support.html",
        tasks=tasks
    )

@app.route("/complete-task/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    if "user_id" not in session:
        return redirect("/login")

    task = RoutineTask.query.filter_by(
        id=task_id,
        user_id=session["user_id"]
    ).first_or_404()

    task.is_completed = not task.is_completed

    db.session.commit()

    return redirect("/routine-support")

@app.route("/delete-task/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    if "user_id" not in session:
        return redirect("/login")

    task = RoutineTask.query.filter_by(
        id=task_id,
        user_id=session["user_id"]
    ).first_or_404()

    db.session.delete(task)
    db.session.commit()

    return redirect("/routine-support")


@app.route("/add-more-jobs")
def add_more_jobs():
    if "user_id" not in session:
        return redirect("/login")

    new_jobs = [
        {
            "title": "Junior Python Developer",
            "company": "Technology Company",
            "field": "Technology",
            "description": "Develop and test Python applications with clear assigned tasks.",
            "required_skills": "Python, Problem Solving",
            "work_type": "Remote",
            "location": "Cairo, Egypt",
            "level": "Entry Level",
            "application_link": "https://wuzzuf.net/a/junior-Python-Developer-Jobs-in-Egypt"
        },
        {
            "title": "Software Engineer",
            "company": "Technology Company",
            "field": "Technology",
            "description": "Work on software development projects and maintain applications.",
            "required_skills": "Python, Programming, Git",
            "work_type": "Hybrid",
            "location": "Egypt",
            "level": "Experienced",
            "application_link": "https://wuzzuf.net/a/Software-Engineer-Jobs-in-Egypt"
        },
        {
            "title": "Junior Aerospace Engineer",
            "company": "Engineering Company",
            "field": "Engineering",
            "description": "Support engineering analysis and technical documentation tasks.",
            "required_skills": "Engineering, Mathematics, Problem Solving",
            "work_type": "On-site",
            "location": "Egypt",
            "level": "Entry Level",
            "application_link": "https://www.linkedin.com/jobs/search/?keywords=Junior%20Aerospace%20Engineer&location=Egypt"
        },
        {
            "title": "Satellite Systems Engineer",
            "company": "Space Technology Company",
            "field": "Engineering",
            "description": "Work on satellite systems, technical analysis, and engineering documentation.",
            "required_skills": "Engineering, Electronics, MATLAB",
            "work_type": "On-site",
            "location": "Saudi Arabia",
            "level": "Experienced",
            "application_link": "https://www.linkedin.com/jobs/search/?keywords=Satellite%20Systems%20Engineer&location=Saudi%20Arabia"
        },
        {
            "title": "Junior Data Analyst",
            "company": "Data Company",
            "field": "Technology",
            "description": "Analyze data and prepare reports using spreadsheets.",
            "required_skills": "Excel, Data Analysis",
            "work_type": "Hybrid",
            "location": "United Arab Emirates",
            "level": "Entry Level",
            "application_link": "https://www.linkedin.com/jobs/search/?keywords=Junior%20Data%20Analyst&location=United%20Arab%20Emirates"
        }
    ]

    added_count = 0

    try:
        for item in new_jobs:
            existing_job = Job.query.filter_by(
                title=item["title"],
                company=item["company"]
            ).first()

            if existing_job:
                existing_job.application_link = item["application_link"]
                continue

            job = Job(**item)
            db.session.add(job)
            added_count += 1

        db.session.commit()

        return f"Successfully added {added_count} new jobs!"

    except Exception:
        db.session.rollback()
        app.logger.exception("Adding new jobs failed")
        return "Could not add new jobs. Check the terminal."

# Ensure missing tables are created when Gunicorn starts the app.
with app.app_context():
    db.create_all()

# Run Application
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        print("Database tables are ready.")
        print("TOTAL ASSESSMENTS:", Assessment.query.count())

    app.run(debug=True)
