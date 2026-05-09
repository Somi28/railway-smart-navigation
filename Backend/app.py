from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
import os

# Create Flask app with static and template folders
app = Flask(__name__, 
            static_folder='../Frontend',
            static_url_path='')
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

# API: get graph structure (for drawing edges)
@app.route('/graph', methods=['GET'])
def get_graph():
    # Convert graph to edge list format
    edges = []
    seen = set()
    for node, neighbors in graph.items():
        for neighbor in neighbors:
            edge = tuple(sorted([node, neighbor]))
            if edge not in seen:
                seen.add(edge)
                edges.append(list(edge))
    return jsonify({"graph": graph, "edges": edges})

# Serve frontend
@app.route('/')
def serve_index():
    # Get the HTML filename from Frontend folder
    frontend_dir = '../Frontend'
    html_file = 'indore_station_navigator (5).html'
    return send_from_directory(frontend_dir, html_file)

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('../Frontend', path)

# Run app
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host='0.0.0.0', port=port)