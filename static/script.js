
document.addEventListener("DOMContentLoaded", function () {

    const searchForm = document.querySelector(".search-box");

    if (searchForm) {

        searchForm.addEventListener("submit", function (event) {

            const cityInput = searchForm.querySelector(
                'input[name="city"]'
            );

            const searchButton = searchForm.querySelector(
                'button[type="submit"]'
            );

            if (!cityInput.value.trim()) {
                event.preventDefault();
                alert("Please enter a city name.");
                return;
            }

            // Show loading only after form submission
            searchButton.textContent = "Searching...";
            searchButton.disabled = true;

        });

    }

});
