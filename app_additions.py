# Add this import at the top of app.py alongside the existing flask imports:
# from flask import Flask, abort, jsonify, redirect, render_template, request, send_from_directory, url_for

# Add these two routes anywhere before `if __name__ == "__main__":`

@app.route("/manifest.json")
def manifest():
    return send_from_directory("static", "manifest.json")


@app.route("/sw.js")
def service_worker():
    # Must be served from the root path (not /static/sw.js) so it can
    # control the whole app, not just requests under /static/.
    response = send_from_directory("static", "sw.js")
    response.headers["Service-Worker-Allowed"] = "/"
    return response
