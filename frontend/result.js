
// Check whether the user is logged in
async function checkLogin() {
    try {
        const response = await fetch("/api/me");

        if (!response.ok) {
            window.location.href = "index.html";
            return false;
        }

        return true;

    } catch (error) {
        window.location.href = "index.html";
        return false;
    }
}


// Get saved matching result and passenger request
const resultData = localStorage.getItem("rideResult");
const requestData = localStorage.getItem("rideRequest");

if (!resultData || !requestData) {
    alert("Ride information not found.");
    window.location.href = "ride.html";
    throw new Error("Missing ride information");
}

const result = JSON.parse(resultData);
const rideRequest = JSON.parse(requestData);


// Request information
document.getElementById("requestTitle").textContent =
    "Request " + result.request_id + " matching result";


// Selected vehicle display
const selectedVehicle =
    document.getElementById("selectedVehicle");

const pickupDistance =
    document.getElementById("pickupDistance");

if (result.success) {
    selectedVehicle.textContent =
        result.selected_vehicle;

    pickupDistance.textContent =
        "Recommended pickup distance: " +
        result.pickup_distance + " units";
} else {
    selectedVehicle.textContent =
        "No Vehicle Available";

    pickupDistance.textContent = "";
}


// Create booking message area
const confirmation = document.createElement("div");
confirmation.id = "bookingConfirmation";
confirmation.style.display = "none";
confirmation.style.marginTop = "20px";
confirmation.style.padding = "18px";
confirmation.style.borderRadius = "12px";
confirmation.style.background = "#e8f8ee";
confirmation.style.color = "#166534";

const backButton =
    document.querySelector(".back-button");

backButton.parentNode.insertBefore(
    confirmation,
    backButton
);


// Feasible vehicles
const acceptedContainer =
    document.getElementById("acceptedVehicles");

acceptedContainer.innerHTML = "";

if (
    result.accepted_vehicles &&
    result.accepted_vehicles.length > 0
) {

    result.accepted_vehicles.forEach(vehicle => {

        const item = document.createElement("div");
        item.className = "vehicle-item feasible-item";

        const details = document.createElement("div");

        const vehicleName = document.createElement("strong");
        vehicleName.textContent = vehicle.vehicle_id;

        const distance = document.createElement("p");
        distance.textContent =
            "Pickup Distance: " +
            Number(vehicle.distance).toFixed(2) +
            " units";

        details.appendChild(vehicleName);
        details.appendChild(distance);

        const bookButton = document.createElement("button");
        bookButton.type = "button";
        bookButton.className = "book-button";
        bookButton.textContent = "Book Now";

        bookButton.addEventListener("click", () => {
            bookVehicle(vehicle, bookButton);
        });

        item.appendChild(details);
        item.appendChild(bookButton);

        acceptedContainer.appendChild(item);
    });

} else {

    acceptedContainer.textContent =
        "No feasible vehicles available.";
}


// Booking function
async function bookVehicle(vehicle, button) {

    const confirmed = confirm(
        "Do you want to book vehicle " +
        vehicle.vehicle_id + "?"
    );

    if (!confirmed) return;

    button.disabled = true;
    button.textContent = "Booking...";

    try {

        const response = await fetch("/api/book", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                vehicle_id: vehicle.vehicle_id,
                ...rideRequest
            })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {

            alert(
                data.message ||
                "Booking could not be completed."
            );

            button.disabled = false;
            button.textContent = "Book Now";
            return;
        }

        // Display successful booking
        confirmation.style.display = "block";

        confirmation.innerHTML = "";

        const heading = document.createElement("h2");
        heading.textContent = "✓ Booking Successful!";

        const message = document.createElement("p");
        message.textContent =
            "Your ride has been successfully booked.";

        const bookingId = document.createElement("p");
        bookingId.textContent =
            "Booking ID: " + data.booking_id;

        const bookedVehicle = document.createElement("p");
        bookedVehicle.textContent =
            "Vehicle: " + data.vehicle_id;

        confirmation.append(
            heading,
            message,
            bookingId,
            bookedVehicle
        );

        button.textContent = "Booked ✓";

        // Prevent another booking from this result page
        document.querySelectorAll(".book-button").forEach(btn => {
            btn.disabled = true;
        });

        // Update the recommended vehicle display
        selectedVehicle.textContent = data.vehicle_id;

        localStorage.removeItem("rideResult");
        localStorage.removeItem("rideRequest");

        confirmation.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });

    } catch (error) {

        console.error("Booking error:", error);

        alert(
            "Could not connect to the booking service. " +
            "Please try again."
        );

        button.disabled = false;
        button.textContent = "Book Now";
    }
}


// Rejected vehicles
const rejectedContainer =
    document.getElementById("rejectedVehicles");

rejectedContainer.innerHTML = "";

if (
    result.rejected_vehicles &&
    result.rejected_vehicles.length > 0
) {

    result.rejected_vehicles.forEach(vehicle => {

        const item = document.createElement("div");
        item.className = "vehicle-item rejected-item";

        const name = document.createElement("strong");
        name.textContent = vehicle.vehicle_id;

        const reasons = document.createElement("div");
        reasons.className = "rejection-reasons";

        (vehicle.reasons || []).forEach(reason => {
            const paragraph = document.createElement("p");
            paragraph.textContent = "• " + reason;
            reasons.appendChild(paragraph);
        });

        item.append(name, reasons);
        rejectedContainer.appendChild(item);
    });

} else {

    rejectedContainer.textContent =
        "No rejected vehicles.";
}


// Explainability
const explanationContainer =
    document.getElementById("explanation");

explanationContainer.innerHTML = "";

if (
    result.explanation &&
    Array.isArray(result.explanation.reasons)
) {

    result.explanation.reasons.forEach(reason => {

        const paragraph = document.createElement("p");
        paragraph.textContent = "✓ " + reason;

        explanationContainer.appendChild(paragraph);
    });

} else {

    explanationContainer.textContent =
        "No explanation available.";
}


// Start
checkLogin();
