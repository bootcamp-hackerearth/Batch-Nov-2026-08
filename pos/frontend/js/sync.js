"use strict";

const form = document.getElementById("syncForm");

const transactionJson = document.getElementById("transactionJson");
const syncButton = document.getElementById("syncButton");

const message = document.getElementById("syncMessage");
const syncResult = document.getElementById("syncResult");


form.addEventListener("submit", async function (event) {

    event.preventDefault();

    message.className = "mt-3";
    message.textContent = "";

    syncResult.hidden = true;
    syncResult.textContent = "";

    // Validate JSON data
    let batchData;

    try {

        batchData = JSON.parse(transactionJson.value);

    } catch (error) {

        message.className = "alert alert-danger mt-3";
        message.textContent = "Please enter valid JSON data.";

        return;
    }

    // Validate transactions array
    if (!batchData ||
        typeof batchData !== "object" ||
        !Array.isArray(batchData.transactions)) {

        message.className = "alert alert-danger mt-3";
        message.textContent =
            "JSON data must contain a transactions array.";

        return;
    }

    // Maximum batch size validation
    if (batchData.transactions.length > 500) {

        message.className = "alert alert-danger mt-3";
        message.textContent =
            "Batch cannot contain more than 500 transactions.";

        return;
    }

    message.className = "alert alert-info mt-3";
    message.textContent = "Synchronizing transactions...";

    syncButton.disabled = true;

    try {

        const response = await fetch("/api/v1/sync", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(batchData)

        });

        const result = await response.json();

        if (!response.ok) {

            throw new Error(
                result.error || "Transaction synchronization failed."
            );

        }

        message.className = "alert alert-success mt-3";

        message.textContent =
            result.message || "Sync completed successfully.";

        // Display synchronization report
        syncResult.hidden = false;

        syncResult.textContent = JSON.stringify(result, null, 4);

        form.reset();

    } catch (error) {

        message.className = "alert alert-danger mt-3";

        message.textContent = "Error: " + error.message;

    } finally {

        syncButton.disabled = false;

    }

});