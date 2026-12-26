
/* ==========================================
   POS CENTRAL - COMMON JAVASCRIPT
========================================== */


// Flask backend API URL

const API_BASE_URL = "http://127.0.0.1:5000/api/v1";


// Check backend connection

async function checkBackendConnection() {

    const statusElement = document.getElementById("apiStatus");

    const badgeElement = document.getElementById("connectionBadge");

    try {

        const response = await fetch(`${API_BASE_URL}/health`);

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.message || data.error || "Backend connection failed"
            );

        }

        // Display successful connection

        statusElement.textContent = data.message;

        statusElement.className = "alert alert-success";

        badgeElement.textContent = "Online";

        badgeElement.className =
            "badge rounded-pill ms-lg-3 mt-2 mt-lg-0 bg-success";

    }

    catch (error) {

        // Display connection error

        statusElement.textContent =
            "Backend connection failed: " + error.message;

        statusElement.className = "alert alert-danger";

        badgeElement.textContent = "Offline";

        badgeElement.className =
            "badge rounded-pill ms-lg-3 mt-2 mt-lg-0 bg-danger";

        console.error("API Error:", error);

    }

}


// Start backend connection check

checkBackendConnection();
