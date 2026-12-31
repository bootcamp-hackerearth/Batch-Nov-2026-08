
(function () {
    function initializeDashboard() {
        console.log("Dashboard loaded successfully.");

        // Check backend connection
        fetch(`${window.API_BASE_URL}/health`)
            .then(response => {
                if (!response.ok) {
                    throw new Error("Backend connection failed");
                }
                return response.json();
            })
            .then(data => {
                console.log("Backend status:", data.message);
            })
            .catch(error => {
                console.error("Dashboard connection error:", error);
            });
    }

    initializeDashboard();
})();
