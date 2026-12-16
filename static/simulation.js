
let statusInterval = null;

function updateBuffer(current, size) {
    const box = el("bufferBox");
    box.replaceChildren();

    for (let i = 0; i < size; i++) {
        const slot = document.createElement("div");
        slot.className = "buffer-slot" + (i < current ? " filled" : "");
        slot.textContent = i < current ? "Order" : "Empty";
        box.appendChild(slot);
    }
}

function displayThreads(states) {
    const producers = el("producerThreads");
    const consumers = el("consumerThreads");

    producers.replaceChildren();
    consumers.replaceChildren();

    for (const [name, state] of Object.entries(states || {}).sort()) {
        const row = document.createElement("div");
        row.className = "thread";

        const title = document.createElement("span");
        title.textContent = name;

        const status = document.createElement("span");
        status.className = "thread-state";
        status.textContent = state;

        row.append(title, status);

        if (name.toUpperCase().startsWith("P")) {
            producers.appendChild(row);
        } else {
            consumers.appendChild(row);
        }
    }
}

async function updateDashboard() {
    try {
        const data = await getJSON("/api/status");

        if (data.status === "idle") {
            showMessage("message", "Ready to start simulation.");
            return;
        }

        el("modeDisplay").textContent = "Mode: " + formatMode(data.mode);
        el("currentBuffer").textContent = data.buffer_current;
        el("bufferSize").textContent = data.buffer_size;
        el("bufferSize2").textContent = data.buffer_size;
        el("maxBuffer").textContent = data.maximum_buffer_usage;
        el("utilization").textContent = number(data.average_buffer_utilization, 1);

        el("progressBar").style.width =
            Math.max(0, Math.min(100, Number(data.average_buffer_utilization || 0))) + "%";

        updateBuffer(data.buffer_current, data.buffer_size);
        displayThreads(data.thread_states);

        const running = data.status === "running";
        el("startButton").disabled = running;
        el("startButton").textContent = running ? "⏳ Running..." : "▶ Start Simulation";

        if (running) {
            showMessage("message", "Simulation is running...");
        } else if (data.status === "completed") {
            showMessage("message", "✅ Simulation completed. Open Performance to view detailed results.");
        } else {
            showMessage("message", data.message || "Simulation error.", true);
        }

    } catch (error) {
        showMessage("message", error.message, true);
    }
}

async function runSimulation() {
    try {
        const config = readConfig();
        config.method = Number(el("method").value);

        el("startButton").disabled = true;
        showMessage("message", "Starting simulation...");

        const data = await postJSON("/api/start", config);

        el("modeDisplay").textContent = "Mode: " + formatMode(data.mode);
        updateBuffer(0, config.buffer_size);

        await updateDashboard();
    } catch (error) {
        showMessage("message", error.message, true);
        el("startButton").disabled = false;
    }
}

updateBuffer(0, 5);
updateDashboard();
statusInterval = setInterval(updateDashboard, 500);
