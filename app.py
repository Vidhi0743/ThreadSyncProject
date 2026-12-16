
from flask import Flask, jsonify, render_template, request
from core import ProducerConsumerSystem

import threading
import time


# =========================================
# FLASK APPLICATION
# =========================================

app = Flask(__name__)


# =========================================
# GLOBAL SIMULATION VARIABLES
# =========================================

simulation = None
simulation_thread = None
simulation_running = False

simulation_finished_at = None
simulation_error = None


# =========================================
# GLOBAL COMPARISON VARIABLES
# =========================================

comparison_results = []
comparison_thread = None
comparison_running = False
comparison_error = None


# Protect simulation/comparison start operations
state_lock = threading.Lock()


# =========================================
# HTML PAGE ROUTES
# =========================================

@app.route("/")
def home():

    return render_template("index.html")


@app.route("/performance")
def performance():

    return render_template("performance.html")


@app.route("/comparison")
def comparison():

    return render_template("comparison.html")


# =========================================
# API TEST
# =========================================

@app.route("/api/test")
def test():

    return jsonify({

        "status": "success",

        "message":
            "Thread Synchronization API is working"

    })


# =========================================
# INPUT VALIDATION
# =========================================

def validate_configuration(data):

    if not isinstance(data, dict):

        raise ValueError(
            "No input data received."
        )

    fields = {

        "producers": (1, 10, 3),

        "consumers": (1, 10, 3),

        "buffer_size": (1, 20, 5),

        "orders": (1, 100, 10)

    }

    configuration = {}

    for field, limits in fields.items():

        minimum, maximum, default = limits

        raw_value = data.get(
            field,
            default
        )

        try:

            if isinstance(raw_value, bool):

                raise ValueError()

            value = int(raw_value)

            # Reject decimal values such as 2.5
            if str(raw_value).strip() != str(value):

                raise ValueError()

        except (ValueError, TypeError):

            raise ValueError(
                field +
                " must be a whole number."
            )

        if value < minimum or value > maximum:

            raise ValueError(

                field +
                " must be between " +
                str(minimum) +
                " and " +
                str(maximum) +
                "."

            )

        configuration[field] = value

    return configuration


# =========================================
# CREATE PRODUCER-CONSUMER SYSTEM
# =========================================

def create_simulation(
    configuration,
    mode
):

    return ProducerConsumerSystem(

        buffer_size=
            configuration["buffer_size"],

        num_producers=
            configuration["producers"],

        num_consumers=
            configuration["consumers"],

        orders_per_producer=
            configuration["orders"],

        mode=mode

    )


# =========================================
# START NORMAL SIMULATION
# =========================================

@app.route("/api/start", methods=["POST"])
def start_simulation():

    global simulation
    global simulation_thread
    global simulation_running
    global simulation_finished_at
    global simulation_error

    try:

        data = request.get_json(
            silent=True
        )

        configuration = validate_configuration(
            data
        )

        # ---------------------------------
        # SELECT SYNCHRONIZATION METHOD
        # ---------------------------------

        modes = {

            1: "mutex",

            2: "semaphore",

            3: "condition",

            4: "unsafe"

        }

        try:

            choice = int(
                data.get("method", 1)
            )

        except (ValueError, TypeError):

            raise ValueError(
                "Invalid synchronization method."
            )

        if choice not in modes:

            raise ValueError(
                "Invalid synchronization method."
            )

        selected_mode = modes[choice]

        # ---------------------------------
        # PREVENT OVERLAPPING EXECUTION
        # ---------------------------------

        with state_lock:

            if simulation_running:

                return jsonify({

                    "status": "error",

                    "message":
                        "Simulation is already running."

                }), 400

            if comparison_running:

                return jsonify({

                    "status": "error",

                    "message":
                        "Comparison is currently running."

                }), 400

            # -----------------------------
            # CREATE NEW SIMULATION
            # -----------------------------

            simulation = create_simulation(

                configuration,

                selected_mode

            )

            simulation_finished_at = None

            simulation_error = None

            simulation_running = True

            # -----------------------------
            # RUN IN BACKGROUND THREAD
            # -----------------------------

            simulation_thread = threading.Thread(

                target=run_simulation,

                daemon=True

            )

            simulation_thread.start()

        return jsonify({

            "status": "started",

            "mode": selected_mode,

            "producers":
                configuration["producers"],

            "consumers":
                configuration["consumers"],

            "buffer_size":
                configuration["buffer_size"],

            "orders":
                configuration["orders"]

        })

    except ValueError as error:

        return jsonify({

            "status": "error",

            "message": str(error)

        }), 400

    except Exception as error:

        print(
            "Start simulation error:",
            error
        )

        return jsonify({

            "status": "error",

            "message": str(error)

        }), 500


# =========================================
# RUN NORMAL SIMULATION
# =========================================

def run_simulation():

    global simulation_running
    global simulation_finished_at
    global simulation_error

    try:

        simulation.start()

    except Exception as error:

        simulation_error = str(error)

        print(
            "Simulation execution error:",
            error
        )

    finally:

        # Record completion time.
        # This prevents execution time from
        # increasing after simulation finishes.

        simulation_finished_at = time.time()

        simulation_running = False


# =========================================
# NORMAL SIMULATION STATUS
# =========================================

@app.route("/api/status")
def get_status():

    current_simulation = simulation

    if current_simulation is None:

        return jsonify({

            "status": "idle",

            "message":
                "No simulation has been started."

        })

    try:

        # ---------------------------------
        # CURRENT BUFFER OCCUPANCY
        # ---------------------------------

        current_buffer = len(
            current_simulation.buffer
        )

        # ---------------------------------
        # AVERAGE BUFFER UTILIZATION
        # ---------------------------------

        if current_simulation.buffer_samples > 0:

            average_buffer_size = (

                current_simulation.buffer_total /

                current_simulation.buffer_samples

            )

            average_utilization = (

                average_buffer_size /

                current_simulation.buffer_size

            ) * 100

        else:

            average_utilization = 0

        # ---------------------------------
        # EXECUTION TIME
        # ---------------------------------

        if current_simulation.start_time:

            # While running, use current time.
            # After completion, use frozen time.

            end_time = (

                simulation_finished_at

                if simulation_finished_at is not None

                else time.time()

            )

            execution_time = max(

                0,

                end_time -
                current_simulation.start_time

            )

        else:

            execution_time = 0

        # ---------------------------------
        # THROUGHPUT
        # ---------------------------------

        if execution_time > 0:

            throughput = (

                current_simulation.consumed_count /

                execution_time

            )

        else:

            throughput = 0

        # ---------------------------------
        # STATUS
        # ---------------------------------

        if simulation_running:

            current_status = "running"

        elif simulation_error is not None:

            current_status = "error"

        else:

            current_status = "completed"

        # ---------------------------------
        # RETURN ALL METRICS
        # ---------------------------------

        return jsonify({

            "status":
                current_status,

            "message":
                simulation_error or "",

            "mode":
                current_simulation.mode,

            "produced":
                current_simulation.produced_count,

            "consumed":
                current_simulation.consumed_count,

            "buffer_current":
                current_buffer,

            "buffer_size":
                current_simulation.buffer_size,

            "maximum_buffer_usage":
                current_simulation.max_buffer_size,

            "average_buffer_utilization":
                round(
                    average_utilization,
                    2
                ),

            "throughput":
                round(
                    throughput,
                    2
                ),

            "execution_time":
                round(
                    execution_time,
                    2
                ),

            "producer_waits":
                current_simulation.producer_waits,

            "consumer_waits":
                current_simulation.consumer_waits,

            "thread_states":
                dict(
                    current_simulation.thread_states
                )

        })

    except Exception as error:

        print(
            "Status API error:",
            error
        )

        return jsonify({

            "status": "error",

            "message": str(error)

        }), 500


# =========================================
# START COMPARISON
# =========================================

@app.route("/api/compare", methods=["POST"])
def start_comparison():

    global comparison_thread
    global comparison_running
    global comparison_results
    global comparison_error

    try:

        data = request.get_json(
            silent=True
        )

        configuration = validate_configuration(
            data
        )

        # ---------------------------------
        # CHECK CURRENT EXECUTION
        # ---------------------------------

        with state_lock:

            if simulation_running:

                return jsonify({

                    "status": "error",

                    "message":
                        "Please wait for the current simulation to finish."

                }), 400

            if comparison_running:

                return jsonify({

                    "status": "error",

                    "message":
                        "Comparison is already running."

                }), 400

            # ---------------------------------
            # RESET PREVIOUS COMPARISON
            # ---------------------------------

            comparison_results = []

            comparison_error = None

            comparison_running = True

            # ---------------------------------
            # START BACKGROUND COMPARISON
            # ---------------------------------

            comparison_thread = threading.Thread(

                target=run_comparison,

                args=(configuration,),

                daemon=True

            )

            comparison_thread.start()

        return jsonify({

            "status": "started",

            "message":
                "Comparison started successfully.",

            "modes": [

                "mutex",

                "semaphore",

                "condition",

                "unsafe"

            ]

        })

    except ValueError as error:

        return jsonify({

            "status": "error",

            "message": str(error)

        }), 400

    except Exception as error:

        print(
            "Comparison start error:",
            error
        )

        return jsonify({

            "status": "error",

            "message": str(error)

        }), 500


# =========================================
# RUN ALL FOUR SYNCHRONIZATION METHODS
# =========================================

def run_comparison(configuration):

    global comparison_running
    global comparison_results
    global comparison_error

    modes = [

        "mutex",

        "semaphore",

        "condition",

        "unsafe"

    ]

    try:

        for mode in modes:

            print()

            print(
                "================================"
            )

            print(
                "COMPARISON MODE:",
                mode.upper()
            )

            print(
                "================================"
            )

            # ---------------------------------
            # CREATE INDEPENDENT SIMULATION
            # ---------------------------------

            test_simulation = create_simulation(

                configuration,

                mode

            )

            # ---------------------------------
            # MEASURE EXECUTION TIME
            # ---------------------------------

            start_time = time.time()

            test_simulation.start()

            execution_time = (

                time.time() -
                start_time

            )

            # ---------------------------------
            # CALCULATE THROUGHPUT
            # ---------------------------------

            if execution_time > 0:

                throughput = (

                    test_simulation.consumed_count /

                    execution_time

                )

            else:

                throughput = 0

            # ---------------------------------
            # AVERAGE BUFFER UTILIZATION
            # ---------------------------------

            if test_simulation.buffer_samples > 0:

                average_buffer_size = (

                    test_simulation.buffer_total /

                    test_simulation.buffer_samples

                )

                average_utilization = (

                    average_buffer_size /

                    test_simulation.buffer_size

                ) * 100

            else:

                average_utilization = 0

            # ---------------------------------
            # STORE RESULT
            # ---------------------------------

            result = {

                "mode":
                    mode.upper(),

                "produced":
                    test_simulation.produced_count,

                "consumed":
                    test_simulation.consumed_count,

                "execution_time":
                    round(
                        execution_time,
                        2
                    ),

                "throughput":
                    round(
                        throughput,
                        2
                    ),

                "maximum_buffer_usage":
                    test_simulation.max_buffer_size,

                "average_buffer_utilization":
                    round(
                        average_utilization,
                        2
                    ),

                "producer_waits":
                    test_simulation.producer_waits,

                "consumer_waits":
                    test_simulation.consumer_waits

            }

            comparison_results.append(
                result
            )

            print(
                "Completed:",
                mode.upper()
            )

            print(
                "Execution Time:",
                result["execution_time"]
            )

            print(
                "Throughput:",
                result["throughput"]
            )

    except Exception as error:

        comparison_error = str(error)

        print(
            "Comparison execution error:",
            error
        )

    finally:

        comparison_running = False


# =========================================
# COMPARISON STATUS API
# =========================================

@app.route("/api/compare/status")
def comparison_status():

    if comparison_running:

        current_status = "running"

    elif comparison_error is not None:

        current_status = "error"

    else:

        current_status = "completed"

    return jsonify({

        "status":
            current_status,

        "message":
            comparison_error or "",

        "results":
            list(comparison_results)

    })


# =========================================
# RUN FLASK SERVER
# =========================================

if __name__ == "__main__":

    print()

    print(
        "================================"
    )

    print(
        " THREAD SYNCHRONIZATION VISUALIZER"
    )

    print(
        " MULTI-PAGE WEB DASHBOARD"
    )

    print(
        "================================"
    )

    print()

    print(
        "Simulation:"
    )

    print(
        "http://127.0.0.1:5000/"
    )

    print()

    print(
        "Performance:"
    )

    print(
        "http://127.0.0.1:5000/performance"
    )

    print()

    print(
        "Comparison & Charts:"
    )

    print(
        "http://127.0.0.1:5000/comparison"
    )

    print()

    app.run(

        debug=True,

        host="127.0.0.1",

        port=5000,

        threaded=True

    )
