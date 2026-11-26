

// ===============================
// SIGNUP - CREATE ACCOUNT
// ===============================

const signupForm = document.getElementById("signupForm");

if (signupForm) {
    signupForm.addEventListener("submit", async function(event) {
        event.preventDefault();

        const message = document.getElementById("message");

        try {
            const response = await fetch("/register", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    full_name: document.getElementById("name").value,
                    email: document.getElementById("email").value,
                    password: document.getElementById("password").value
                })
            });

            const result = await response.json();
            message.textContent = result.message;

            if (response.ok) {
                setTimeout(function() {
                    window.location.href = "/login";
                }, 1000);
            }

        } catch (error) {
            message.textContent = "Connection error. Please try again.";
            console.error(error);
        }
    });
}


// ===============================
// LOGIN - USER LOGIN
// ===============================

const loginForm = document.getElementById("loginForm");

if (loginForm) {
    loginForm.addEventListener("submit", async function(event) {
        event.preventDefault();

        const message = document.getElementById("loginMessage");

        try {
            const response = await fetch("/login", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    email: document.getElementById("loginEmail").value,
                    password: document.getElementById("loginPassword").value
                })
            });

            const result = await response.json();

            message.textContent = result.message;

            if (response.ok) {
                window.location.href = "/dashboard";
            }

        } catch (error) {
            message.textContent = "Connection error. Please try again.";
            console.error(error);
        }
    });
}


// ===============================
// SKILL ASSESSMENT - SELF ASSESSMENT
// ===============================

const assessmentForm = document.getElementById("assessmentForm");

if (assessmentForm) {
    assessmentForm.addEventListener("submit", async function(event) {
        event.preventDefault();

        const message = document.getElementById("assessmentMessage");

        const assessmentData = {
            python: document.getElementById("python").value,
            computer: document.getElementById("computer").value,
            english: document.getElementById("english").value,
            problem_solving: document.getElementById("problem_solving").value,
            career: document.getElementById("career").value
        };

        try {
            const response = await fetch("/save_assessment", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(assessmentData)
            });

            const result = await response.json();

            if (response.ok) {
                message.innerHTML = `
                    <h2>Assessment Saved Successfully!</h2>
                    <p>Your average skill level: ${result.average} / 5</p>
                    <p>${result.message}</p>
                `;
            } else {
                message.textContent = result.message;
            }

        } catch (error) {
            message.textContent = "Connection error. Please try again.";
            console.error(error);
        }
    });
}


// ===============================
// CV BUILDER
// ===============================

const cvForm = document.getElementById("cvForm");

if (cvForm) {
    cvForm.addEventListener("submit", async function(event) {
        event.preventDefault();

        const cvData = {
            full_name: document.getElementById("full_name").value,
            email: document.getElementById("email").value,
            phone: document.getElementById("phone").value,
            address: document.getElementById("address").value,
            university: document.getElementById("university").value,
            faculty: document.getElementById("faculty").value,
            department: document.getElementById("department").value,
            graduation_year: document.getElementById("graduation_year").value,
            technical_skills: document.getElementById("technical_skills").value,
            soft_skills: document.getElementById("soft_skills").value,
            languages: document.getElementById("languages").value,
            projects: document.getElementById("projects").value,
            experience: document.getElementById("experience").value
        };

        const message = document.getElementById("cvMessage");

        try {
            const response = await fetch("/save_cv", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(cvData)
            });

            const result = await response.json();

            message.textContent = result.message;

            if (response.ok) {
                message.style.color = "green";
            } else {
                message.style.color = "red";
            }

        } catch (error) {
            message.textContent = "An error occurred while saving your CV.";
            message.style.color = "red";
            console.error(error);
        }
    });
}
