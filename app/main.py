from fastapi import FastAPI, HTTPException
from app.models import GraphCreateRequest, RunRequest
from app.engine import WorkflowEngine
import uvicorn

app = FastAPI(title="Mini Workflow Engine")
engine = WorkflowEngine()


@app.post("/graph/create")
async def create_graph(payload: GraphCreateRequest):
    try:
        graph_id = engine.create_graph(payload)
        return {"graph_id": graph_id}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/graph/run")
async def run_graph(payload: RunRequest):
    try:
        result = await engine.run_graph(payload.graph_id, payload.initial_state)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/graph/state/{run_id}")
async def get_state(run_id: str):
    state = engine.get_run_state(run_id)
    if "error" in state:
        raise HTTPException(status_code=404, detail=state["error"])
    return state


# For running locally
if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
