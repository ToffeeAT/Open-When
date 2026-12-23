const buttons = document.querySelectorAll(".envelope-button");

const overlay = document.getElementById("letter-overlay");
const content = document.getElementById("letter-content");
const closeButton = document.getElementById("close-letter");

let activeButton = null;

buttons.forEach(button => {
    button.addEventListener("click", async () => {

        if (activeButton !== null) return;

        activeButton = button;

        const letterId = button.dataset.letter;

        button.classList.add("opened");

        try {
            const response = await fetch(
                `/api/letters/${letterId}`
            );

            if (!response.ok) {
                throw new Error("Could not load letter");
            }

            const letter = await response.json();

            setTimeout(() => {
                content.textContent = letter.message;

                overlay.classList.add("visible");

                document.body.style.overflow = "hidden";

                document.querySelector(".letter-page").scrollTop = 0;

            }, 1200);

        } catch (error) {
            console.error(error);

            button.classList.remove("opened");
            activeButton = null;

            alert("Unable to open this letter.");
        }
    });
});

closeButton.addEventListener("click", () => {

    overlay.classList.remove("visible");

    if (activeButton !== null) {
        activeButton.classList.remove("opened");
        activeButton = null;
    }

    document.body.style.overflow = "";
});