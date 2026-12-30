
"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const loginForm = document.getElementById("loginForm");
    const usernameInput = document.getElementById("username");
    const passwordInput = document.getElementById("password");

    const loginButton = document.getElementById("loginButton");
    const loginButtonText = document.getElementById("loginButtonText");

    const loginMessage = document.getElementById("loginMessage");
    const togglePassword = document.getElementById("togglePassword");

    // Temporary demo credentials
    const DEMO_USERNAME = "demo";
    const DEMO_PASSWORD = "demo123";

    // Show or hide password
    if (togglePassword) {

        togglePassword.addEventListener("click", () => {

            const isPassword = passwordInput.type === "password";

            passwordInput.type = isPassword ? "text" : "password";

            togglePassword.textContent = isPassword ? "Hide" : "Show";

            togglePassword.setAttribute(
                "aria-label",
                isPassword ? "Hide password" : "Show password"
            );

        });

    }

    // Display login messages
    function showMessage(message, type) {

        loginMessage.textContent = message;
        loginMessage.className = `login-message ${type}`;

    }

    // Handle login submission
    loginForm.addEventListener("submit", (event) => {

        event.preventDefault();

        const username = usernameInput.value.trim();
        const password = passwordInput.value;

        loginMessage.textContent = "";
        loginMessage.className = "login-message";

        if (!username || !password) {

            showMessage(
                "Please enter your username and password.",
                "error"
            );

            return;
        }

        loginButton.disabled = true;
        loginButtonText.textContent = "Signing in...";

        // Validate temporary demo credentials
        if (
            username === DEMO_USERNAME &&
            password === DEMO_PASSWORD
        ) {

            // Store demo user details
            sessionStorage.setItem(
                "posUser",
                JSON.stringify({
                    name: "Demo Employee",
                    username: "demo",
                    role: "Employee"
                })
            );

            showMessage(
                "Login successful! Redirecting...",
                "success"
            );

            loginButtonText.textContent = "Success!";

            setTimeout(() => {
                window.location.href = "../index.html";
            }, 700);

        } else {

            showMessage(
                "Invalid demo username or password.",
                "error"
            );

            loginButton.disabled = false;
            loginButtonText.textContent = "Sign In";

        }

    });

});
