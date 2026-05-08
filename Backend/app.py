from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import os

app = Flask(__name__)
CORS(app)

# Load dataset
df = pd.read_csv("indore_station.csv")

# Clean dataset
df.dropna(inplace=True)
df.drop_duplicates(inplace=True)

# Build graph
graph = {}

for _, row in df.iterrows():
    src = row['source']
    dest = row['destination']

    if src not in graph:
        graph[src] = []
    if dest not in graph:
        graph[dest] = []

    graph[src].append(dest)
    graph[dest].append(src)

# BFS algorithm
def find_path(start, end):
    queue = [[start]]
    visited = set()

    while queue:
        path = queue.pop(0)
        node = path[-1]

        if node == end:
            return path

        if node not in visited:
            visited.add(node)
            for neighbor in graph.get(node, []):
                new_path = list(path)
                new_path.append(neighbor)
                queue.append(new_path)

    return None

# API: get route
@app.route('/route', methods=['GET'])
def route():
    source = request.args.get('source')
    destination = request.args.get('destination')

    if source not in graph or destination not in graph:
        return jsonify({"error": "Invalid location"}), 400

    path = find_path(source, destination)

    if path:
        return jsonify({"path": path})
    else:
        return jsonify({"error": "No route found"}), 404

# API: get all locations
@app.route('/locations', methods=['GET'])
def locations():
    return jsonify(list(graph.keys()))

# Run app
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)