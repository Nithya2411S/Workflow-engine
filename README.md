# AI Engineering Workflow Engine

This repo contains a small workflow/graph engine implemented in Python with FastAPI. It is a simplified, code‑first version of tools like LangGraph, focused on clean backend design and stateful agent workflows.

---

## How to run

### 1. Clone and enter the project

git clone https://github.com/Nithya2411S/Workflow-engine.git
cd Workflow-engine

### 2. Create and activate virtual environment (Windows)

python -m venv venv
venv\Scripts\activate

### 3. Install dependencies

pip install -r requirements.txt

### 4. Start the API server

python -m uvicorn app.main:app --reload


Then open:

- Swagger UI: `http://127.0.0.1:8000/docs`

---

## What this workflow engine supports

### Core ideas

- **Nodes**: Each step in the workflow is a Python function that reads and modifies a shared `state` dictionary.
- **State**: A dictionary (with optional Pydantic models) that flows from one node to the next and accumulates results.
- **Edges**: Directed connections defining which node runs after which (e.g. `"extract_functions" -> "analyze_complexity"`).
- **Branching**: Edges can have simple boolean conditions so the next node can depend on values in the state.
- **Execution log**: Each run records step‑by‑step logs including node name, status, state before/after, and errors.

### Tool registry

- **ToolRegistry** keeps a dictionary of reusable tools (plain Python functions) that nodes can call.
- Built‑in tools for the code‑review workflow:
  - `count_functions` – finds functions in Python code.
  - `calculate_complexity` – simple heuristic complexity score.
  - `detect_code_smells` – rule‑based issues (long lines, bad names, missing docs).
  - `generate_suggestions` – suggestions based on quality score.

### FastAPI endpoints

- `GET /workflows/code-review`  
  Returns a JSON definition of the example workflow (nodes + edges + start node).

- `POST /graph/create`  
  Input: `WorkflowGraph` (nodes, edges, start_node, optional loops).  
  Output: `graph_id` that can be reused to run the workflow.

- `POST /graph/run`  
  Input: `graph_id` + `initial_state` (dict).  
  Output: final state plus a detailed execution log.

- `GET /graph/state/{run_id}`  
  Returns the current/final state for a particular run.

Graphs and runs are stored in memory for simplicity.

---

## Example workflow: Code Review Mini‑Agent

Implemented option **A** from the assignment:

1. **extract_functions** – finds all function names in the input Python code.  
2. **analyze_complexity** – computes a simple complexity score (lines, nesting, conditions, loops).  
3. **detect_issues** – detects basic “code smells”.  
4. **generate_suggestions** – assigns a quality score (1–10) and generates suggestions to improve it.  
5. **generate_report** – produces a structured report with metrics, assessment, and recommendations.

To run it from Swagger:

1. Call `POST /graph/create` with the code‑review workflow definition (or use `GET /workflows/code-review` as a template).
2. Take the returned `graph_id`.
3. Call `POST /graph/run` with:

{
"graph_id": "YOUR_GRAPH_ID_HERE",
"initial_state": {
"code": "def hello():\n print('hi')"
}
}

4. Inspect `final_state.report` and `quality_score` in the response, or query `GET /graph/state/{run_id}`.

---

## What I would improve with more time

- **Loops and thresholds**  
Add a concrete example where a node (or group of nodes) is executed repeatedly until a condition such as `quality_score >= threshold` is satisfied, instead of a single pass.

- **Async and long‑running tasks**  
Convert node execution to proper `async` functions and run long‑running operations without blocking the event loop.

- **Persistent storage**  
Replace in‑memory storage of graphs and runs with SQLite/Postgres so histories survive restarts.

- **WebSocket streaming**  
Stream step‑by‑step execution logs over WebSockets so a client UI can display live progress.

- **Additional workflows**  
Implement the other options from the assignment (summarization + refinement, data‑quality pipeline) to show the engine is reusable across problem domains.
