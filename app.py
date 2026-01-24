from flask import Flask, request, jsonify, abort
import os
app = Flask(__name__)

# Internal workflow context (intentionally vulnerable)
workflow_context = {
    "source": "webhook",
    "role": "user",
    "debug": False
}

# -------------------------
# HOME PAGE
# -------------------------
@app.route("/", methods=["GET"])
def home():
    return """
    <html>
    <head>
        <title>MiniFlow CTF</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #bdc3c7, #2c3e50); /* lighter bg like How-to-Play */
                color: #2c3e50;
                margin: 0;
                padding: 40px;
            }

            .container {
                background-color: #ffffff; /* light card */
                padding: 30px;
                border-radius: 12px;
                max-width: 850px;
                box-shadow: 0 10px 25px rgba(0, 0, 0, 0.15);
                color: #2c3e50;
            }

            h1 {
                color: #1abc9c;
            }

            ul {
                padding-left: 0;
            }

            li {
                list-style: none;
                background-color: #d5f5e3;
                margin: 10px 0;
                padding: 12px;
                border-radius: 6px;
                font-weight: bold;
                color: #1e8449;
            }

            .hint {
                background-color: #fcf3cf;
                color: #7d6608;
                padding: 12px;
                border-radius: 6px;
                margin-top: 15px;
                border-left: 5px solid #f1c40f;
            }

            .btn {
                display: inline-block;
                margin-top: 25px;
                padding: 12px 24px;
                background-color: #1abc9c;
                color: #ffffff;
                text-decoration: none;
                border-radius: 8px;
                font-weight: bold;
                transition: 0.3s;
            }

            .btn:hover {
                background-color: #48c9b0;
            }
        </style>
    </head>

    <body>
        <div class="container">
            <h1>MiniFlow CTF</h1>

            <p><b>Description:</b><br>
            Public webhook-based workflow automation service</p>

            <p><b>Available Endpoints:</b></p>
            <ul>
                <li>/status (GET)</li>
                <li>/webhook/submit (POST)</li>
            </ul>

            <div class="hint">
                <b>Hint:</b> Different Content-Types may produce different behavior.
            </div>

            <a class="btn" href="/how-to-play">📘 How to Play This CTF</a>
        </div>
    </body>
    </html>
    """


# -------------------------
# STATUS CHECK
# -------------------------
@app.route("/status", methods=["GET"])
def status():
    return jsonify({
        "service": "MiniFlow",
        "status": "running"
    })

# -------------------------
# VULNERABLE WEBHOOK
# -------------------------
@app.route("/webhook/submit", methods=["POST"])
def webhook_submit():
    global workflow_context

    content_type = request.headers.get("Content-Type", "")

    if "application/json" in content_type:
        data = request.get_json(silent=True) or {}

        # Merge user data into internal context (vulnerability)
        for key in data:
            workflow_context[key] = data[key]

        response = {
            "message": "Workflow triggered (JSON)"
        }

        # Give FLAG 1 only once
        if not workflow_context.get("flag1_given"):
            response["flag"] = "4DV1TY426{content_type_confusion}"
            workflow_context["flag1_given"] = True

        return jsonify(response)

    elif "application/x-www-form-urlencoded" in content_type:
        return jsonify({
            "message": "Workflow triggered (FORM)",
            "hint": "Try another Content-Type"
        })

    abort(400)

# -------------------------
# DEBUG ENDPOINT (HIDDEN)
# -------------------------
@app.route("/debug/context", methods=["GET"])
def debug_context():
    if workflow_context.get("debug") is True:
        return jsonify({
            "context": workflow_context,
            "flag": "4DV1TY426{trust_boundary_violation}"
        })
    abort(403)

# -------------------------
# ADMIN PANEL
# -------------------------
@app.route("/admin", methods=["GET"])
def admin_panel():
    if workflow_context.get("role") != "admin":
        abort(403)

    return jsonify({
        "admin": "Welcome Admin",
        "flag": "4DV1TY426{admin_privilege_escalation}"
    })
@app.route("/how-to-play", methods=["GET"])
def how_to_play():
    return """
    <html>
    <head>
        <title>How to Play – MiniFlow CTF</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #1f4037, #99f2c8);
                margin: 0;
                padding: 40px;
                color: #000;
            }

            .container {
                background-color: rgba(255, 255, 255, 0.9);
                padding: 30px;
                border-radius: 10px;
                max-width: 900px;
            }

            h1, h2 {
                color: #2c3e50;
            }

            .box {
                background-color: #ecf0f1;
                border-left: 6px solid #3498db;
                padding: 15px;
                margin: 20px 0;
                border-radius: 6px;
            }

            .warning {
                border-left-color: #e74c3c;
            }

            ul {
                padding-left: 0;
            }

            li {
                list-style: none;
                background-color: #2ecc71;
                margin: 8px 0;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
            }

            .btn {
                display: inline-block;
                margin-top: 20px;
                padding: 12px 20px;
                background-color: #3498db;
                color: #fff;
                text-decoration: none;
                border-radius: 6px;
                font-weight: bold;
            }

            .btn:hover {
                background-color: #217dbb;
            }
        </style>
    </head>

    <body>
        <div class="container">
            <h1>How to Play – MiniFlow CTF</h1>

            <div class="box">
                MiniFlow is an internal workflow automation service inspired by n8n.A public webhook endpoint is exposed to receive external events. Recently, administrators reported unauthorized workflows executing. Find the vulnerability and obtain admin access.
            </div>

            <h2>🎯 Objective</h2>
            <ul>
                <li>Discover logic flaws</li>
                <li>Exploit the webhook</li>
                <li>Escalate privileges</li>
                <li>Capture all flags</li>
            </ul>

            <div class="box warning">
                When internal data is exposed, always ask:<br>
                <b>“What else can I access now?”</b>
            </div>

            <!-- BACK BUTTON -->
            <a class="btn" href="/">⬅ Back to Home</a>
        </div>
    </body>
    </html>
    """


# -------------------------
# RUN SERVER
# -------------------------
if __name__ == "__main__":
   
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)




