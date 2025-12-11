import asyncio
import uuid
from typing import Dict, Any, Callable

from app.models import GraphCreateRequest
import app.workflows as workflows  # node functions


# In-memory storage
GRAPHS: Dict[str, Dict[str, Any]] = {}
RUNS: Dict[str, Dict[str, Any]] = {}


class WorkflowEngine:
    def create_graph(self, payload: GraphCreateRequest) -> str:
        """
        Store graph structure in memory.
        """
        graph_id = str(uuid.uuid4())

        graph = {
            "nodes": {n.name: {} for n in payload.nodes},
            "edges": payload.edges,
            "start_node": payload.start_node,
        }

        GRAPHS[graph_id] = graph
        return graph_id

    async def run_graph(self, graph_id: str, initial_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the graph step-by-step.
        """
        if graph_id not in GRAPHS:
            raise ValueError("Graph not found")

        graph = GRAPHS[graph_id]
        state = initial_state.copy()
        state.setdefault("log", [])

        run_id = str(uuid.uuid4())

        RUNS[run_id] = {
            "graph_id": graph_id,
            "state": state,
            "status": "running"
        }

        node_map: Dict[str, Callable] = {
            "extract_functions": workflows.extract_functions,
            "check_complexity": workflows.check_complexity,
            "detect_issues": workflows.detect_issues,
            "suggest_improvements": workflows.suggest_improvements,
        }

        current_node = graph["start_node"]
        edges = graph["edges"]

        step = 0

        try:
            while current_node:

                step += 1
                state["log"].append(f"Running node → {current_node}")

                node_fn = node_map.get(current_node)
                if not node_fn:
                    state["log"].append(f"Unknown node '{current_node}', stopping.")
                    break

                # Execute the node function
                next_node = await node_fn(state, None)

                state["log"].append(f"Finished {current_node}, next → {next_node}")

                # If the node returns None, check edges
                if next_node is None:
                    current_node = edges.get(current_node)
                    if current_node is None:
                        break
                else:
                    current_node = next_node

                RUNS[run_id]["state"] = state

            RUNS[run_id]["status"] = "finished"
            return {
                "run_id": run_id,
                "final_state": state,
                "log": state["log"]
            }

        except Exception as e:
            RUNS[run_id]["status"] = "failed"
            RUNS[run_id]["state"]["error"] = str(e)
            raise

    def get_run_state(self, run_id: str) -> Dict[str, Any]:
        return RUNS.get(run_id, {"error": "Run ID not found"})
