
function el(id) {
    return document.getElementById(id);
}

function number(value, decimals = 2) {
    return Number(value || 0).toFixed(decimals);
}

function formatMode(mode) {
    const names = {
        MUTEX: "Mutex",
        SEMAPHORE: "Semaphore",
        CONDITION: "Condition Variable",
        UNSAFE: "Unsafe"
    };
    return names[String(mode || "").toUpperCase()] || mode || "—";
}

function showMessage(id, message, error = false) {
    const target = el(id);
    if (!target) return;
    target.textContent = message;
    target.classList.toggle("error", error);
}

function readConfig() {
    const fields = {
        producers: [1, 10, "producerCount"],
        consumers: [1, 10, "consumerCount"],
        buffer_size: [1, 20, "bufferInput"],
        orders: [1, 100, "ordersInput"]
    };

    const config = {};

    for (const [name, [min, max, id]] of Object.entries(fields)) {
        const value = Number(el(id).value);
        if (!Number.isInteger(value) || value < min || value > max) {
            throw new Error(`${name} must be a whole number between ${min} and ${max}.`);
        }
        config[name] = value;
    }

    return config;
}

async function getJSON(url, options) {
    const response = await fetch(url, options);
    const data = await response.json();
    if (!response.ok) throw new Error(data.message || "Request failed.");
    return data;
}

function postJSON(url, payload) {
    return getJSON(url, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(payload)
    });
}
