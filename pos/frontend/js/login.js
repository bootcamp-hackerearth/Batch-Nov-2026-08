
const API_BASE_URL = "http://127.0.0.1:5000/api/v1";

document.addEventListener("DOMContentLoaded", () => {
    const loginForm = document.getElementById("loginForm");
    const usernameInput = document.getElementById("username");
    const passwordInput = document.getElementById("password");

    const loginButton = document.getElementById("loginButton");
    const loginButtonText = document.getElementById("loginButtonText");

    const loginMessage = document.getElementById("loginMessage");
    const togglePassword = document.getElementById("togglePassword");

    // Show or hide password
    togglePassword.addEventListener("click", () => {
        const isPassword = passwordInput.type === "password";

        passwordInput.type = isPassword ? "text" : "password";
        togglePassword.textContent = isPassword ? "Hide" : "Show";

        togglePassword.setAttribute(
            "aria-label",
            isPassword ? "Hide password" : "Show password"
        );
    });

    // Display login messages
    function showMessage(message, type) {
        loginMessage.textContent = message;
        loginMessage.className = `login-message ${type}`;
    }

    // Reset login button
    function resetLoginButton() {
        loginButton.disabled = false;
        loginButtonText.textContent = "Sign In";
    }

    // Handle login submission
    loginForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const username = usernameInput.value.trim();
        const password = passwordInput.value;

        loginMessage.textContent = "";
        loginMessage.className = "login-message";

        if (!username || !password) {
            showMessage("Please enter your username and password.", "error");
            return;
        }

        loginButton.disabled = true;
        loginButtonText.textContent = "Signing in...";

        try {
            const response = await fetch(
                `${API_BASE_URL}/auth/login`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        username: username,
                        password: password
                    })
                }
            );

            const result = await response.json();

            if (!response.ok || !result.success) {
                showMessage(
                    result.message || "Login failed. Please try again.",
                    "error"
                );

                resetLoginButton();
                return;
            }

            if (!result.access_token || !result.user) {
                showMessage(
                    "Login response is incomplete. Please contact support.",
                    "error"
                );

                resetLoginButton();
                return;
            }

            // Save authentication details for this browser tab
            sessionStorage.setItem(
                "posAccessToken",
                result.access_token
            );

            sessionStorage.setItem(
                "posUser",
                JSON.stringify(result.user)
            );

            showMessage("Login successful! Redirecting...", "success");

            loginButtonText.textContent = "Success!";

            // Open the POS dashboard
            setTimeout(() => {
                window.location.href = "../index.html";
            }, 700);

        } catch (error) {
            console.error("Login request failed:", error);

            showMessage(
                "Unable to connect to the server. Please check whether the backend is running.",
                "error"
            );

            resetLoginButton();
        }
    });
});
