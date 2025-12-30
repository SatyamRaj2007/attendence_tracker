// ================= HELP BOARD =================
const helpTips = [
  "Login using your registered email and password.",
  "Students can view attendance, streaks, points, and prediction.",
  "Teachers can mark attendance and monitor chat.",
  "Leaderboard shows top students.",
  "Chat allows student communication within class.",
  "Prediction shows future attendance risk."
];

let helpIndex = 0;

function initHelp() {
  const helpText = document.getElementById("helpText");
  if (!helpText) return;
  helpText.innerText = helpTips[0];
}

function nextHelp() {
  const helpText = document.getElementById("helpText");
  if (!helpText) return;
  helpIndex = (helpIndex + 1) % helpTips.length;
  helpText.innerText = helpTips[helpIndex];
}

// ================= LOGIN =================
function login() {
  fetch("http://127.0.0.1:5000/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      email: document.getElementById("email").value,
      password: document.getElementById("password").value
    })
  })
  .then(res => res.json())
  .then(d => {
    console.log(d);

    if (d.status === "success" && d.role === "student") {
      localStorage.setItem("user_id", d.user_id);
      localStorage.setItem("streak", d.streak);
      localStorage.setItem("points", d.points);
      window.location.href = "student.html";
    }
    else if (d.status === "success" && d.role === "teacher") {
      localStorage.setItem("user_id", d.user_id);
      window.location.href = "teacher.html";
    }
    else {
      alert("Invalid email or password");
    }
  })
  .catch(err => {
    console.error(err);
    alert("Server error");
  });
}

// ================= PAGE PROTECTION =================
function checkLogin() {
  if (!localStorage.getItem("user_id")) {
    window.location.href = "login.html";
  }
}
