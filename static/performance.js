
async function updatePerformance() {
    try {
        const data = await getJSON("/api/status");

        if (data.status === "idle") {
            showMessage("performanceStatus", "No simulation has been started yet. Go to the Simulation page.");
            return;
        }

        el("modeDisplay").textContent = "Mode: " + formatMode(data.mode);

        el("produced").textContent = data.produced;
        el("consumed").textContent = data.consumed;
        el("throughput").textContent = number(data.throughput);
        el("execution").textContent = number(data.execution_time);

        el("currentBuffer").textContent = data.buffer_current;
        el("bufferSize").textContent = data.buffer_size;
        el("maxBuffer").textContent = data.maximum_buffer_usage;
        el("utilization").textContent =
            number(data.average_buffer_utilization, 1) + "%";

        el("progressBar").style.width =
            Math.max(0, Math.min(100, Number(data.average_buffer_utilization || 0))) + "%";

        el("producerWaits").textContent = data.producer_waits;
        el("consumerWaits").textContent = data.consumer_waits;

        if (data.status === "running") {
            showMessage("performanceStatus", "⏳ Simulation running. Performance values are updating live.");
        } else if (data.status === "completed") {
            showMessage("performanceStatus", "✅ Simulation completed. These are the latest recorded results.");
        } else {
            showMessage("performanceStatus", data.message || "Simulation error.", true);
        }
    } catch (error) {
        showMessage("performanceStatus", error.message, true);
    }
}

updatePerformance();
setInterval(updatePerformance, 500);
