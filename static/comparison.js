
/* =========================================
   GLOBAL VARIABLES
========================================= */

let comparisonInterval = null;

let throughputChart = null;
let executionChart = null;

// Prevent charts from being recreated repeatedly
let chartsRendered = false;

// Prevent overlapping status requests
let comparisonUpdating = false;


/* =========================================
   UPDATE COMPARISON CONFIGURATION
========================================= */

function updateComparisonConfig() {

    el("comparisonConfig").textContent =

        `Configuration: ${el("producerCount").value} Producers | ` +

        `${el("consumerCount").value} Consumers | ` +

        `Buffer ${el("bufferInput").value} | ` +

        `${el("ordersInput").value} Orders/Producer`;

}


/* =========================================
   INPUT EVENT LISTENERS
========================================= */

[
    "producerCount",
    "consumerCount",
    "bufferInput",
    "ordersInput"
].forEach(function(id) {

    el(id).addEventListener(
        "input",
        updateComparisonConfig
    );

});


/* =========================================
   RESET OLD CHARTS
========================================= */

function resetCharts() {

    if (throughputChart) {

        throughputChart.destroy();

        throughputChart = null;

    }

    if (executionChart) {

        executionChart.destroy();

        executionChart = null;

    }

    chartsRendered = false;

}


/* =========================================
   START COMPARISON
========================================= */

async function compareAllMethods() {

    const button = el("compareButton");

    try {

        // Read and validate input configuration

        const config = readConfig();

        // Prevent multiple clicks

        button.disabled = true;

        button.textContent = "⏳ Comparing...";

        showMessage(
            "comparisonStatus",
            "Starting comparison..."
        );

        // Send configuration to Flask first.
        // Only clear previous results after the
        // backend accepts the new comparison.

        await postJSON(
            "/api/compare",
            config
        );

        // Reset old graphs

        resetCharts();

        // Hide old results

        el("resultsSection").hidden = true;

        el("chartsSection").hidden = true;

        el("summarySection").hidden = true;

        // Get latest comparison status

        await updateComparison();

    }

    catch (error) {

        console.error(
            "Comparison start error:",
            error
        );

        showMessage(
            "comparisonStatus",
            error.message,
            true
        );

        button.disabled = false;

        button.textContent =
            "📊 Compare All Methods";

    }

}


/* =========================================
   UPDATE COMPARISON STATUS
========================================= */

async function updateComparison() {

    // Avoid overlapping API requests

    if (comparisonUpdating) {

        return;

    }

    comparisonUpdating = true;

    try {

        const data = await getJSON(
            "/api/compare/status"
        );

        const results = data.results || [];

        const button = el("compareButton");

        // ---------------------------------
        // DISPLAY AVAILABLE TABLE RESULTS
        // ---------------------------------

        if (results.length > 0) {

            renderComparisonTable(
                results
            );

        }

        // ---------------------------------
        // COMPARISON RUNNING
        // ---------------------------------

        if (data.status === "running") {

            button.disabled = true;

            button.textContent =
                "⏳ Comparing...";

            showMessage(

                "comparisonStatus",

                `⏳ Running comparison — ${results.length}/4 methods completed.`

            );

            return;

        }

        // ---------------------------------
        // COMPARISON FINISHED
        // ---------------------------------

        button.disabled = false;

        button.textContent =
            "📊 Compare All Methods";

        // ---------------------------------
        // ERROR HANDLING
        // ---------------------------------

        if (data.status === "error") {

            showMessage(

                "comparisonStatus",

                data.message ||
                "Comparison failed.",

                true

            );

            return;

        }

        // ---------------------------------
        // ALL FOUR METHODS COMPLETED
        // ---------------------------------

        if (

            data.status === "completed" &&

            results.length === 4

        ) {

            showMessage(

                "comparisonStatus",

                "✅ All four synchronization methods completed successfully."

            );

            /*
             * IMPORTANT FIX:
             *
             * Create charts only once.
             *
             * Previously, charts were destroyed
             * and recreated every 700 milliseconds.
             *
             * chartsRendered prevents this.
             */

            if (!chartsRendered) {

                createCharts(
                    results
                );

                createSummary(
                    results
                );

            }

        }

        // ---------------------------------
        // PARTIAL RESULTS
        // ---------------------------------

        else if (results.length > 0) {

            showMessage(

                "comparisonStatus",

                "Comparison ended with partial results.",

                true

            );

        }

        // ---------------------------------
        // NO RESULTS YET
        // ---------------------------------

        else {

            showMessage(

                "comparisonStatus",

                "Ready to compare."

            );

        }

    }

    catch (error) {

        console.error(
            "Comparison update error:",
            error
        );

        showMessage(

            "comparisonStatus",

            error.message,

            true

        );

    }

    finally {

        comparisonUpdating = false;

    }

}


/* =========================================
   RENDER COMPARISON TABLE
========================================= */

function renderComparisonTable(results) {

    const body = el(
        "comparisonBody"
    );

    body.replaceChildren();

    // Find highest throughput

    const bestThroughput = Math.max(

        ...results.map(
            result => Number(
                result.throughput
            )
        )

    );

    // Find fastest execution

    const fastestTime = Math.min(

        ...results.map(
            result => Number(
                result.execution_time
            )
        )

    );

    // Create table rows

    results.forEach(function(result) {

        const row = document.createElement(
            "tr"
        );

        const cells = [

            formatMode(result.mode),

            result.produced,

            result.consumed,

            number(result.execution_time) + " s",

            number(result.throughput),

            result.maximum_buffer_usage,

            number(
                result.average_buffer_utilization
            ) + "%",

            result.producer_waits,

            result.consumer_waits

        ];

        cells.forEach(function(value, index) {

            const td = document.createElement(
                "td"
            );

            td.textContent = value;

            // Highlight fastest execution

            if (

                index === 3 &&

                Number(
                    result.execution_time
                ) === fastestTime

            ) {

                td.className = "fastest";

                td.textContent += " ⚡";

            }

            // Highlight highest throughput

            if (

                index === 4 &&

                Number(
                    result.throughput
                ) === bestThroughput

            ) {

                td.className = "best";

                td.textContent += " ★";

            }

            row.appendChild(
                td
            );

        });

        body.appendChild(
            row
        );

    });

    el("resultsSection").hidden = false;

}


/* =========================================
   CREATE STABLE BAR CHARTS
========================================= */

function createCharts(results) {

    // Do not redraw already rendered charts

    if (chartsRendered) {

        return;

    }

    // Check Chart.js availability

    if (typeof Chart === "undefined") {

        showMessage(

            "comparisonStatus",

            "Chart.js could not load. Please check your internet connection.",

            true

        );

        return;

    }

    // ---------------------------------
    // PREPARE GRAPH DATA
    // ---------------------------------

    const labels = results.map(

        result => formatMode(
            result.mode
        )

    );

    const throughputValues = results.map(

        result => Number(
            result.throughput || 0
        )

    );

    const executionValues = results.map(

        result => Number(
            result.execution_time || 0
        )

    );

    // ---------------------------------
    // SHOW CHART CONTAINER FIRST
    // ---------------------------------

    el("chartsSection").hidden = false;

    // ---------------------------------
    // THROUGHPUT BAR CHART
    // ---------------------------------

    throughputChart = new Chart(

        el("throughputChart"),

        {

            type: "bar",

            data: {

                labels: labels,

                datasets: [

                    {

                        label:
                            "Throughput (orders/sec)",

                        data:
                            throughputValues,

                        backgroundColor:
                            "rgba(40, 100, 232, 0.75)",

                        borderColor:
                            "rgba(40, 100, 232, 1)",

                        borderWidth: 1,

                        borderRadius: 5

                    }

                ]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                // Disable repeated bar animations
                animation: false,

                plugins: {

                    legend: {

                        display: true

                    }

                },

                scales: {

                    y: {

                        beginAtZero: true,

                        title: {

                            display: true,

                            text:
                                "Orders per Second"

                        }

                    }

                }

            }

        }

    );

    // ---------------------------------
    // EXECUTION TIME BAR CHART
    // ---------------------------------

    executionChart = new Chart(

        el("executionChart"),

        {

            type: "bar",

            data: {

                labels: labels,

                datasets: [

                    {

                        label:
                            "Execution Time (seconds)",

                        data:
                            executionValues,

                        backgroundColor:
                            "rgba(24, 43, 101, 0.75)",

                        borderColor:
                            "rgba(24, 43, 101, 1)",

                        borderWidth: 1,

                        borderRadius: 5

                    }

                ]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                // Keep the graph stable
                animation: false,

                plugins: {

                    legend: {

                        display: true

                    }

                },

                scales: {

                    y: {

                        beginAtZero: true,

                        title: {

                            display: true,

                            text:
                                "Seconds"

                        }

                    }

                }

            }

        }

    );

    // ---------------------------------
    // MARK CHARTS AS COMPLETED
    // ---------------------------------

    chartsRendered = true;

}


/* =========================================
   AUTOMATIC PERFORMANCE ANALYSIS
========================================= */

function createSummary(results) {

    // Find result with highest value

    const highest = function(key) {

        return results.reduce(

            function(best, current) {

                return Number(
                    current[key]
                ) > Number(
                    best[key]
                )
                    ? current
                    : best;

            }

        );

    };

    // Find result with lowest value

    const lowest = function(key) {

        return results.reduce(

            function(best, current) {

                return Number(
                    current[key]
                ) < Number(
                    best[key]
                )
                    ? current
                    : best;

            }

        );

    };

    const bestThroughput = highest(
        "throughput"
    );

    const fastest = lowest(
        "execution_time"
    );

    const highestUtilization = highest(
        "average_buffer_utilization"
    );

    const leastProducerWaits = lowest(
        "producer_waits"
    );

    const summary = el(
        "comparisonSummary"
    );

    summary.replaceChildren();

    const lines = [

        `★ Highest Throughput: ${formatMode(bestThroughput.mode)} — ${number(bestThroughput.throughput)} orders/sec`,

        `⚡ Fastest Execution: ${formatMode(fastest.mode)} — ${number(fastest.execution_time)} seconds`,

        `📦 Highest Average Buffer Utilization: ${formatMode(highestUtilization.mode)} — ${number(highestUtilization.average_buffer_utilization)}%`,

        `⏳ Lowest Producer Wait Count: ${formatMode(leastProducerWaits.mode)} — ${leastProducerWaits.producer_waits} waits`,

        "Interpretation: All four synchronization methods were tested using the same workload. Higher throughput indicates more completed orders per second, while lower execution time indicates faster completion.",

        "Note: Unsafe mode should also be evaluated for correctness, not only execution speed."

    ];

    lines.forEach(function(line) {

        const paragraph = document.createElement(
            "p"
        );

        paragraph.textContent = line;

        summary.appendChild(
            paragraph
        );

    });

    el("summarySection").hidden = false;

}


/* =========================================
   INITIALIZATION
========================================= */

// Display current input configuration

updateComparisonConfig();

// Restore previous results when opening page

updateComparison();

// Continue checking backend status.
// Charts will NOT be recreated once rendered.

comparisonInterval = setInterval(

    updateComparison,

    700

);
