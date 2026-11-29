
const API = "";

let teams = [];
let players = [];
let competitions = [];

let currentPage = "dashboard";
let editingEntity = null;

const $ = (selector) => document.querySelector(selector);

const escapeHTML = (value) =>
    String(value ?? "").replace(/[&<>"']/g, (character) => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);

// API REQUEST

async function apiRequest(path, options = {}) {
    const response = await fetch(API + path, {
        ...options,
        headers: {
            ...(options.body ? { "Content-Type": "application/json" } : {}),
            ...options.headers
        }
    });

    if (!response.ok) {
        let message = `Eroare HTTP ${response.status}`;

        try {
            const body = await response.json();

            if (typeof body.detail === "string") {
                message = body.detail;
            } else if (Array.isArray(body.detail)) {
                message = body.detail.map(item => item.msg).join(", ");
            }
        } catch {
            // Păstrăm mesajul implicit.
        }

        throw new Error(message);
    }

    if (response.status === 204) return null;

    return response.json();
}

// NOTIFICATIONS

function showNotice(message, type = "success") {
    const notice = $("#notice");

    notice.textContent = message;
    notice.className = `notice ${type}`;
    notice.hidden = false;

    window.clearTimeout(showNotice.timeout);

    showNotice.timeout = window.setTimeout(() => {
        notice.hidden = true;
    }, 4500);
}

// API STATUS

function setApiStatus(online) {
    $("#api-status").textContent = online ? "Conectat" : "Indisponibil";

    $(".status-dot").classList.toggle("online", online);
    $(".status-dot").classList.toggle("offline", !online);
}

// LOAD DATA

async function loadData() {
    try {
        const [teamData, playerData, competitionData] = await Promise.all([
            apiRequest("/teams"),
            apiRequest("/players"),
            apiRequest("/competitions")
        ]);

        teams = teamData;
        players = playerData;
        competitions = competitionData;

        setApiStatus(true);
        renderAll();

    } catch (error) {
        setApiStatus(false);

        showNotice(
            `Nu am putut încărca datele. Verifică API-ul. ${error.message}`,
            "error"
        );

        $("#teams-table").innerHTML =
            `<tr><td colspan="5" class="empty-state">Nu s-au putut încărca echipele.</td></tr>`;

        $("#players-table").innerHTML =
            `<tr><td colspan="7" class="empty-state">Nu s-au putut încărca jucătorii.</td></tr>`;

        $("#competitions-grid").innerHTML =
            `<p class="empty-state">Nu s-au putut încărca competițiile.</p>`;

        $("#recent-teams").innerHTML =
            `<p class="empty-state">API-ul nu este disponibil.</p>`;
    }
}

// RENDER ALL

function renderAll() {
    renderDashboard();
    renderTeams();
    renderPlayers();
    renderCompetitions();
}

// DASHBOARD

function renderDashboard() {
    $("#team-count").textContent = teams.length;
    $("#player-count").textContent = players.length;
    $("#competition-count").textContent = competitions.length;

    $("#country-count").textContent = new Set(
        teams.map(team => String(team.country).trim().toLowerCase())
    ).size;

    const recent = [...teams].slice(-5).reverse();

    if (!recent.length) {
        $("#recent-teams").innerHTML =
            `<p class="empty-state">Nu există echipe încă.</p>`;
        return;
    }

    $("#recent-teams").innerHTML = recent.map(team => `
        <div class="recent-item">
            <div class="entity-icon">⚽</div>
            <div class="entity-name">${escapeHTML(team.name)}</div>
            <small>${escapeHTML(team.country)}</small>
        </div>
    `).join("");
}

// TEAMS

function renderTeams() {
    const country = $("#team-search").value.trim().toLowerCase();

    const filtered = teams.filter(team =>
        String(team.country).toLowerCase().includes(country)
    );

    if (!filtered.length) {
        $("#teams-table").innerHTML =
            `<tr><td colspan="5" class="empty-state">Nu am găsit echipe.</td></tr>`;
        return;
    }

    $("#teams-table").innerHTML = filtered.map(team => `
        <tr>
            <td>#${escapeHTML(team.id)}</td>

            <td>
                <div class="entity-name">
                    <span class="entity-icon">⚽</span>
                    ${escapeHTML(team.name)}
                </div>
            </td>

            <td>
                <span class="country-pill">${escapeHTML(team.country)}</span>
            </td>

            <td>${escapeHTML(team.competition_id)}</td>

            <td>
                <div class="row-actions">
                    <button class="small-button"
                        data-action="edit-team"
                        data-id="${escapeHTML(team.id)}">
                        Editează
                    </button>

                    <button class="small-button delete"
                        data-action="delete-team"
                        data-id="${escapeHTML(team.id)}">
                        Șterge
                    </button>
                </div>
            </td>
        </tr>
    `).join("");
}

// PLAYERS

function renderPlayers() {
    const position = $("#player-search").value;

    const filtered = players.filter(player =>
        !position || player.position === position
    );

    if (!filtered.length) {
        $("#players-table").innerHTML =
            `<tr><td colspan="7" class="empty-state">Nu am găsit jucători.</td></tr>`;
        return;
    }

    $("#players-table").innerHTML = filtered.map(player => {
        const team = teams.find(item => item.id === player.team_id);

        return `
            <tr>
                <td>#${escapeHTML(player.id)}</td>

                <td>
                    <div class="entity-name">
                        <span class="entity-icon">⚽</span>
                        ${escapeHTML(player.name)}
                    </div>
                </td>

                <td>${escapeHTML(player.age)}</td>

                <td>
                    <span class="country-pill">
                        ${escapeHTML(player.position)}
                    </span>
                </td>

                <td>#${escapeHTML(player.shirt_number)}</td>

                <td>${escapeHTML(team ? team.name : `#${player.team_id}`)}</td>

                <td>
                    <div class="row-actions">
                        <button class="small-button"
                            data-action="edit-player"
                            data-id="${escapeHTML(player.id)}">
                            Editează
                        </button>
                    </div>
                </td>
            </tr>
        `;
    }).join("");
}

// COMPETITIONS

function renderCompetitions() {
    const country = $("#competition-search").value.trim().toLowerCase();

    const filtered = competitions.filter(competition =>
        String(competition.country).toLowerCase().includes(country)
    );

    if (!filtered.length) {
        $("#competitions-grid").innerHTML =
            `<p class="empty-state">Nu am găsit competiții.</p>`;
        return;
    }

    $("#competitions-grid").innerHTML = filtered.map(competition => `
        <article class="competition-card">

            <div class="competition-card-top">
                <div class="competition-symbol">🏆</div>

                <span class="country-pill">
                    ${escapeHTML(competition.country)}
                </span>
            </div>

            <h3>${escapeHTML(competition.name)}</h3>

            <p>
                ${escapeHTML(competition.type)}
                · ID #${escapeHTML(competition.id)}
            </p>

            <div class="row-actions">
                <button class="small-button"
                    data-action="edit-competition"
                    data-id="${escapeHTML(competition.id)}">
                    Editează
                </button>

                <button class="small-button delete"
                    data-action="delete-competition"
                    data-id="${escapeHTML(competition.id)}">
                    Șterge
                </button>
            </div>

        </article>
    `).join("");
}

// PAGE NAVIGATION

function showPage(page) {
    currentPage = page;

    document.querySelectorAll(".page").forEach(section => {
        section.hidden = section.id !== `${page}-page`;
    });

    document.querySelectorAll(".nav-link").forEach(button => {
        button.classList.toggle("active", button.dataset.page === page);
    });

    const titles = {
        dashboard: ["Dashboard", "Privire de ansamblu asupra datelor tale."],
        teams: ["Echipe", "Gestionează echipele înregistrate."],
        players: ["Jucători", "Gestionează jucătorii înregistrați."],
        competitions: ["Competiții", "Gestionează ligile și turneele."]
    };

    $("#page-title").textContent = titles[page][0];
    $("#page-heading").textContent = titles[page][0];
    $("#page-subtitle").textContent = titles[page][1];
}

// FORM HELPERS

function field(label, name, value = "", type = "text", required = true, min = null, max = null) {
    return `
        <div class="form-field">
            <label for="field-${name}">${label}</label>

            <input
                id="field-${name}"
                name="${name}"
                type="${type}"
                value="${escapeHTML(value)}"
                ${required ? "required" : ""}
                ${min !== null ? `min="${min}"` : ""}
                ${max !== null ? `max="${max}"` : ""}
            >
        </div>
    `;
}

function selectField(label, name, options, selectedValue = "") {
    return `
        <div class="form-field">
            <label for="field-${name}">${label}</label>

            <select id="field-${name}" name="${name}" required>
                <option value="">Selectează...</option>

                ${options.map(option => `
                    <option
                        value="${escapeHTML(option.value)}"
                        ${String(option.value) === String(selectedValue) ? "selected" : ""}
                    >
                        ${escapeHTML(option.label)}
                    </option>
                `).join("")}
            </select>
        </div>
    `;
}

// OPEN FORM

function openEntityDialog(entityType, entity = null) {
    editingEntity = {
        type: entityType,
        id: entity ? entity.id : null
    };

    $("#form-error").hidden = true;

    const action = entity ? "Editează" : "Adaugă";

    if (entityType === "team") {
        $("#dialog-title").textContent = `${action} echipă`;

        const competitionOptions = competitions.map(competition => ({
            value: competition.id,
            label: competition.name
        }));

        $("#form-fields").innerHTML =
            field("Numele echipei", "name", entity?.name || "") +
            field("Țara", "country", entity?.country || "") +
            selectField(
                "Competiție",
                "competition_id",
                competitionOptions,
                entity?.competition_id ?? ""
            );

    } else if (entityType === "competition") {
        $("#dialog-title").textContent = `${action} competiție`;

        $("#form-fields").innerHTML =
            field("Numele competiției", "name", entity?.name || "") +
            field("Țara", "country", entity?.country || "") +
            selectField(
                "Tipul competiției",
                "type",
                [
                    { value: "national", label: "National" },
                    { value: "international", label: "International" }
                ],
                entity?.type || ""
            );

    } else if (entityType === "player") {
        $("#dialog-title").textContent = `${action} jucător`;

        const teamOptions = teams.map(team => ({
            value: team.id,
            label: `${team.name} (${team.country})`
        }));

        $("#form-fields").innerHTML =
            field("Numele jucătorului", "name", entity?.name || "") +
            field("Vârsta", "age", entity?.age ?? "", "number", true, 15, 45) +
            selectField(
                "Poziția",
                "position",
                [
                    { value: "Goalkeeper", label: "Goalkeeper" },
                    { value: "Defender", label: "Defender" },
                    { value: "Midfielder", label: "Midfielder" },
                    { value: "Forward", label: "Forward" }
                ],
                entity?.position || ""
            ) +
            field("Număr tricou", "shirt_number",
                entity?.shirt_number ?? "", "number", true, 1, 99) +
            selectField(
                "Echipa",
                "team_id",
                teamOptions,
                entity?.team_id ?? ""
            );
    }

    $("#entity-dialog").showModal();
}

// CLOSE FORM

function closeDialog() {
    $("#entity-dialog").close();
    editingEntity = null;
}

// SAVE FORM

async function saveEntity(event) {
    event.preventDefault();

    if (!editingEntity) return;

    const entityType = editingEntity.type;
    const entityId = editingEntity.id;
    const wasEditing = entityId !== null;

    const formData = new FormData($("#entity-form"));
    const data = Object.fromEntries(formData.entries());

    if (entityType === "team") {
        data.competition_id = Number(data.competition_id);

        if (!Number.isInteger(data.competition_id) || data.competition_id < 1) {
            $("#form-error").textContent = "Selectează o competiție validă.";
            $("#form-error").hidden = false;
            return;
        }
    }

    if (entityType === "player") {
        data.age = Number(data.age);
        data.shirt_number = Number(data.shirt_number);
        data.team_id = Number(data.team_id);

        if (
            !Number.isInteger(data.age) ||
            data.age < 15 ||
            data.age > 45
        ) {
            $("#form-error").textContent = "Vârsta trebuie să fie între 15 și 45.";
            $("#form-error").hidden = false;
            return;
        }

        if (
            !Number.isInteger(data.shirt_number) ||
            data.shirt_number < 1 ||
            data.shirt_number > 99
        ) {
            $("#form-error").textContent = "Numărul tricoului trebuie să fie între 1 și 99.";
            $("#form-error").hidden = false;
            return;
        }

        if (!Number.isInteger(data.team_id) || data.team_id < 1) {
            $("#form-error").textContent = "Selectează o echipă validă.";
            $("#form-error").hidden = false;
            return;
        }
    }

    const basePath = `/${entityType === "player" ? "players" : entityType === "team" ? "teams" : "competitions"}`;

    const method = wasEditing ? "PUT" : "POST";

    const path = wasEditing
        ? `${basePath}/${entityId}`
        : basePath;

    $("#save-entity").disabled = true;
    $("#save-entity").textContent = "Se salvează...";

    try {
        await apiRequest(path, {
            method,
            body: JSON.stringify(data)
        });

        closeDialog();
        await loadData();

        showNotice(
            wasEditing
                ? "Datele au fost actualizate cu succes."
                : "Înregistrarea a fost adăugată cu succes."
        );

    } catch (error) {
        $("#form-error").textContent = error.message;
        $("#form-error").hidden = false;

    } finally {
        $("#save-entity").disabled = false;
        $("#save-entity").textContent = "Salvează";
    }
}

// DELETE TEAMS AND COMPETITIONS

async function deleteEntity(type, id) {
    const isTeam = type === "team";

    const collection = isTeam ? teams : competitions;

    const entity = collection.find(item =>
        String(item.id) === String(id)
    );

    if (!entity) return;

    const noun = isTeam ? "echipa" : "competiția";

    if (!window.confirm(`Sigur vrei să ștergi ${noun} „${entity.name}”?`)) {
        return;
    }

    try {
        await apiRequest(`/${isTeam ? "teams" : "competitions"}/${id}`, {
            method: "DELETE"
        });

        await loadData();

        showNotice("Înregistrarea a fost ștearsă.");

    } catch (error) {
        showNotice(
            `Nu am putut șterge înregistrarea: ${error.message}`,
            "error"
        );
    }
}

// CLICK EVENTS

document.addEventListener("click", async (event) => {
    const pageButton = event.target.closest("[data-page]");

    if (pageButton) {
        showPage(pageButton.dataset.page);
        return;
    }

    const actionButton = event.target.closest("[data-action]");

    if (!actionButton) return;

    const id = actionButton.dataset.id;
    const action = actionButton.dataset.action;

    if (action === "edit-team") {
        openEntityDialog(
            "team",
            teams.find(item => String(item.id) === id)
        );
    }

    if (action === "edit-player") {
        openEntityDialog(
            "player",
            players.find(item => String(item.id) === id)
        );
    }

    if (action === "edit-competition") {
        openEntityDialog(
            "competition",
            competitions.find(item => String(item.id) === id)
        );
    }

    if (action === "delete-team") {
        await deleteEntity("team", id);
    }

    if (action === "delete-competition") {
        await deleteEntity("competition", id);
    }
});

// ADD BUTTONS

$("#add-team").addEventListener("click", () => openEntityDialog("team"));
$("#add-team-page").addEventListener("click", () => openEntityDialog("team"));

$("#add-player").addEventListener("click", () => openEntityDialog("player"));
$("#add-player-page").addEventListener("click", () => openEntityDialog("player"));

$("#add-competition").addEventListener("click", () => openEntityDialog("competition"));
$("#add-competition-page").addEventListener("click", () => openEntityDialog("competition"));

// FORM EVENTS

$("#entity-form").addEventListener("submit", saveEntity);
$("#close-dialog").addEventListener("click", closeDialog);
$("#cancel-dialog").addEventListener("click", closeDialog);

// SEARCH EVENTS

$("#team-search").addEventListener("input", renderTeams);
$("#competition-search").addEventListener("input", renderCompetitions);
$("#player-search").addEventListener("change", renderPlayers);

// RESET SEARCH

$("#clear-team-search").addEventListener("click", () => {
    $("#team-search").value = "";
    renderTeams();
});

$("#clear-player-search").addEventListener("click", () => {
    $("#player-search").value = "";
    renderPlayers();
});

$("#clear-competition-search").addEventListener("click", () => {
    $("#competition-search").value = "";
    renderCompetitions();
});

// INITIAL LOAD

loadData();
