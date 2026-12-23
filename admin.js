let letters = JSON.parse(
    localStorage.getItem("letters") || "[]"
);

let editingId = null;

const form = document.getElementById("letter-form");
const labelInput = document.getElementById("label");
const messageInput = document.getElementById("message");
const list = document.getElementById("letter-list");

function saveLetters() {
    localStorage.setItem(
        "letters",
        JSON.stringify(letters)
    );

    renderLetters();
}

function renderLetters() {
    list.replaceChildren();

    letters.forEach(letter => {
        const row = document.createElement("div");

        const title = document.createElement("strong");
        title.textContent = letter.label + " ";

        const editButton = document.createElement("button");
        editButton.textContent = "Edit";
        editButton.onclick = () => editLetter(letter.id);

        const deleteButton = document.createElement("button");
        deleteButton.textContent = "Delete";
        deleteButton.onclick = () => deleteLetter(letter.id);

        row.append(title, editButton, deleteButton);
        row.style.marginBottom = "15px";

        list.appendChild(row);
    });
}

form.addEventListener("submit", event => {
    event.preventDefault();

    const label = labelInput.value.trim();
    const message = messageInput.value;

    if (!label) return;

    if (editingId === null) {
        letters.push({
            id: crypto.randomUUID(),
            label: label,
            message: message
        });
    } else {
        const letter = letters.find(
            letter => letter.id === editingId
        );

        letter.label = label;
        letter.message = message;
    }

    saveLetters();

    form.reset();
    editingId = null;
});

function editLetter(id) {
    const letter = letters.find(
        letter => letter.id === id
    );

    editingId = id;

    labelInput.value = letter.label;
    messageInput.value = letter.message;

    labelInput.focus();
}

function deleteLetter(id) {
    if (!confirm("Delete this letter?")) return;

    letters = letters.filter(
        letter => letter.id !== id
    );

    if (editingId === id) {
        form.reset();
        editingId = null;
    }

    saveLetters();
}

document.getElementById("cancel")
    .addEventListener("click", () => {
        editingId = null;
    });

renderLetters();