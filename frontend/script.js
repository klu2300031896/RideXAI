const loginForm = document.getElementById("loginForm");
const loginMessage = document.getElementById("loginMessage");

loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    loginMessage.textContent = "Signing in...";
    loginMessage.className = "auth-message";

    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    try {
        const response = await fetch("/api/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password })
        });
        const result = await response.json();

        if (!response.ok || !result.success) {
            loginMessage.textContent = result.message || "Login failed.";
            loginMessage.classList.add("error");
            return;
        }

        // Store only the display name; the authenticated session is held by Flask.
        sessionStorage.setItem("rideXAIUserName", result.user.name);
        window.location.href = "ride.html";
    } catch (error) {
        loginMessage.textContent = "Cannot reach the backend. Make sure the Flask server is running.";
        loginMessage.classList.add("error");
    }
});
