const signupForm = document.getElementById("signupForm");
const signupMessage = document.getElementById("signupMessage");

signupForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    signupMessage.textContent = "Creating account...";
    signupMessage.className = "auth-message";

    const name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;
    const confirmPassword = document.getElementById("confirmPassword").value;

    if (password !== confirmPassword) {
        signupMessage.textContent = "Passwords do not match.";
        signupMessage.classList.add("error");
        return;
    }

    try {
        const response = await fetch("/api/signup", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ name, email, password })
        });
        const result = await response.json();

        if (!response.ok || !result.success) {
            signupMessage.textContent = result.message || "Could not create account.";
            signupMessage.classList.add("error");
            return;
        }

        signupMessage.textContent = "Account created! Redirecting to sign in...";
        signupMessage.classList.add("success");
        setTimeout(() => window.location.href = "index.html", 1200);
    } catch (error) {
        signupMessage.textContent = "Cannot reach the backend. Make sure Flask is running.";
        signupMessage.classList.add("error");
    }
});
