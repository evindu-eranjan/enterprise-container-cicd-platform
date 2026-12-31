const API = "/tickets";
const form = document.getElementById("ticket-form");
const message = document.getElementById("message");

const fields = [
    "title",
    "description",
    "department",
    "priority",
    "status",
    "assigned_to"
];

let editingId = null;

async function request(url, options = {}) {
    const response = await fetch(url, options);

    if (!response.ok) {
        throw new Error(`Request failed: ${response.status}`);
    }

    if (response.status === 204) {
        return null;
    }

    return response.json();
}

async function loadTickets() {
    try {
        const tickets = await request(API);
        const tbody = document.getElementById("ticket-list");

        tbody.replaceChildren();

        document.getElementById("total").textContent = tickets.length;

        document.getElementById("open").textContent =
            tickets.filter(t => t.status === "Open").length;

        document.getElementById("progress").textContent =
            tickets.filter(t => t.status === "In Progress").length;

        document.getElementById("resolved").textContent =
            tickets.filter(t => t.status === "Resolved").length;

        for (const ticket of tickets) {
            const row = document.createElement("tr");

            for (const field of [
                "title", "department", "priority",
                "status", "assigned_to"
            ]) {
                const cell = document.createElement("td");
                cell.textContent = ticket[field];
                row.appendChild(cell);
            }

            const actions = document.createElement("td");

            const edit = document.createElement("button");
            edit.textContent = "Edit";
            edit.onclick = () => editTicket(ticket);

            const remove = document.createElement("button");
            remove.textContent = "Delete";
            remove.className = "delete";
            remove.onclick = () => deleteTicket(ticket.ticket_id);

            actions.append(edit, remove);
            row.appendChild(actions);
            tbody.appendChild(row);
        }

    } catch (error) {
        message.textContent = error.message;
    }
}

function editTicket(ticket) {
    editingId = ticket.ticket_id;

    for (const field of fields) {
        document.getElementById(field).value = ticket[field];
    }

    document.getElementById("form-heading").textContent =
        "Update Support Ticket";

    document.getElementById("submit-btn").textContent =
        "Update Ticket";

    document.getElementById("cancel-btn").hidden = false;

    form.scrollIntoView({ behavior: "smooth" });
}

function resetForm() {
    editingId = null;
    form.reset();

    document.getElementById("form-heading").textContent =
        "Create Support Ticket";

    document.getElementById("submit-btn").textContent =
        "Create Ticket";

    document.getElementById("cancel-btn").hidden = true;
}

form.addEventListener("submit", async event => {
    event.preventDefault();

    const ticket = {};

    for (const field of fields) {
        ticket[field] = document.getElementById(field).value;
    }

    try {
        const method = editingId ? "PUT" : "POST";
        const url = editingId
            ? `${API}/${encodeURIComponent(editingId)}`
            : API;

        await request(url, {
            method,
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(ticket)
        });

        message.textContent = "Ticket saved successfully.";

        resetForm();
        await loadTickets();

    } catch (error) {
        message.textContent = error.message;
    }
});

async function deleteTicket(id) {
    if (!confirm("Delete this ticket?")) return;

    try {
        await request(`${API}/${encodeURIComponent(id)}`, {
            method: "DELETE"
        });

        if (editingId === id) resetForm();

        message.textContent = "Ticket deleted successfully.";
        await loadTickets();

    } catch (error) {
        message.textContent = error.message;
    }
}

document.getElementById("cancel-btn")
    .addEventListener("click", resetForm);

loadTickets();
