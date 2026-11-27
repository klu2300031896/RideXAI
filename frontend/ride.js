const welcomeUser = document.getElementById("welcomeUser");
const logoutButton = document.getElementById("logoutButton");

async function checkLogin() {
    try {
        const response = await fetch("/api/me");
        if (!response.ok) {
            window.location.href = "index.html";
            return false;
        }
        const data = await response.json();
        welcomeUser.textContent = `Welcome, ${data.user.name}`;
        return true;
    } catch (error) {
        window.location.href = "index.html";
        return false;
    }
}

logoutButton.addEventListener("click", async () => {
    await fetch("/api/logout", { method: "POST" });
    sessionStorage.removeItem("rideXAIUserName");
    window.location.href = "index.html";
});

const requestsContainer =
    document.getElementById("requestsContainer");


// =========================================
// LOAD RIDE REQUESTS FROM FLASK
// =========================================

async function loadRequests() {

    try {

        const response = await fetch(
            "/api/requests"
        );

        const requests = await response.json();

        requestsContainer.innerHTML = "";


        // Create a card for every request
        requests.forEach(function (rideRequest) {

            const card =
                document.createElement("div");

            card.className =
                "request-card";


            card.innerHTML = `

                <div class="request-header">

                    <h2>
                        ${rideRequest.request_id}
                    </h2>

                    <span>
                        ${rideRequest.request_time}
                    </span>

                </div>


                <p>
                    📍 Pickup:
                    (${rideRequest.pickup_x},
                    ${rideRequest.pickup_y})
                </p>


                <p>
                    🏁 Drop:
                    (${rideRequest.dropoff_x},
                    ${rideRequest.dropoff_y})
                </p>


                <p>
                    👥 Passengers:
                    ${rideRequest.passengers}
                </p>


                <p>
                    ⏱ Maximum Wait:
                    ${rideRequest.max_wait_min} min
                </p>


                <button
                    class="select-ride-button"
                >

                    Select ${rideRequest.request_id}

                </button>

            `;


            // Find the button
            const button =
                card.querySelector(
                    ".select-ride-button"
                );


            // When user selects request
            button.addEventListener(
                "click",
                function () {

                    findVehicle(rideRequest);

                }
            );


            requestsContainer.appendChild(card);

        });


    } catch (error) {

        console.error(
            "Error loading requests:",
            error
        );


        requestsContainer.innerHTML = `

            <p>

                ❌ Could not load ride requests.

                <br>

                Make sure Flask is running.

            </p>

        `;

    }

}



// =========================================
// SEND SELECTED REQUEST TO BACKEND
// =========================================

async function findVehicle(rideRequest) {

    console.log(
        "Selected request:",
        rideRequest
    );


    try {

        const response = await fetch(

            "/api/ride",

            {

                method: "POST",

                headers: {

                    "Content-Type":
                        "application/json"

                },

                body:
                    JSON.stringify(rideRequest)

            }

        );


        // Convert response to JSON
        const result =
            await response.json();


        console.log(
            "Backend result:",
            result
        );


        // =====================================
        // SAVE RESULT
        // =====================================

        // Add request ID to result
        // Add request ID to result
result.request_id = rideRequest.request_id;

// Save matching result
localStorage.setItem(
    "rideResult",
    JSON.stringify(result)
);

// Save original passenger request
localStorage.setItem(
    "rideRequest",
    JSON.stringify(rideRequest)
);


        // =====================================
        // OPEN RESULT PAGE
        // =====================================

        window.location.href =
            "result.html";


    } catch (error) {

        console.error(
            "Matching error:",
            error
        );


        alert(

            "Could not connect to RideXAI backend.\n\n" +

            "Please make sure Flask is running."

        );

    }

}



// =========================================
// START
// =========================================

checkLogin().then((loggedIn) => {
    if (loggedIn) loadRequests();
});