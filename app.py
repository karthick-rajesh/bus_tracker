from flask import Flask, request, jsonify, send_from_directory
import json
import os

app = Flask(__name__, static_folder="frontend")

# --- Load buses and users ---
try:
    with open("buses.json") as f:
        buses = json.load(f)
except:
    buses = {}

try:
    with open("users.json") as f:
        users = json.load(f)
except:
    users = {}

# Predefined routes with stops
busStops = {
    "Campus Loop": ["Main Gate", "Library", "Cafeteria", "Hostel"],
    "City Center": ["Main Gate", "Bus Stand", "Market", "City Mall"]
}

# --- Helper functions ---
def save_buses():
    with open("buses.json", "w") as f:
        json.dump(buses, f, indent=2)

def save_users():
    with open("users.json", "w") as f:
        json.dump(users, f, indent=2)

# --- Serve frontend ---
@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_file(path):
    return send_from_directory(app.static_folder, path)

# --- Signup ---
@app.route("/signup", methods=["POST"])
def signup():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    role = data.get("role", "user")
    if username in users:
        return jsonify({"error": "User exists"}), 400
    users[username] = {"password": password, "role": role}
    save_users()
    return jsonify({"message": "Signup successful", "role": role})

# --- Login ---
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    user = users.get(username)
    if user and user["password"] == password:
        return jsonify({"role": user["role"]})
    return jsonify({"error": "Invalid credentials"}), 400

# --- Add bus ---
@app.route("/add_bus", methods=["POST"])
def add_bus():
    data = request.json
    bus_id = f"bus{len(buses)+1}"
    route = data.get("route")
    lat = data.get("lat")
    lon = data.get("lon")
    stops = busStops.get(route, [])
    buses[bus_id] = {"route": route, "lat": lat, "lon": lon, "stops": stops}
    save_buses()
    return jsonify({"message": f"Bus {bus_id} added"})

# --- Get all buses ---
@app.route("/buses")
def get_buses():
    return jsonify(buses)

# --- Find available buses ---
@app.route("/available_buses")
def available_buses():
    start = request.args.get("start")
    end = request.args.get("end")
    result = []
    for bus_id, info in buses.items():
        stops = info.get("stops", [])
        if start in stops and end in stops and stops.index(start) < stops.index(end):
            result.append({"bus_id": bus_id, "route": info["route"], "eta_minutes": 5})
    return jsonify(result)

# --- Update bus location (admin drag on map) ---
@app.route("/update_bus/<bus_id>", methods=["PUT"])
def update_bus(bus_id):
    data = request.json
    if bus_id in buses:
        buses[bus_id]["lat"] = data.get("lat", buses[bus_id]["lat"])
        buses[bus_id]["lon"] = data.get("lon", buses[bus_id]["lon"])
        save_buses()
        return jsonify({"message": f"{bus_id} updated"})
    return jsonify({"error": "Bus not found"}), 404

# --- Delete bus ---
@app.route("/delete_bus/<bus_id>", methods=["DELETE"])
def delete_bus(bus_id):
    if bus_id in buses:
        del buses[bus_id]
        save_buses()
        return jsonify({"message": f"{bus_id} deleted"})
    return jsonify({"error": "Bus not found"}), 404

# --- Run app ---
if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
