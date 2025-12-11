from typing import Dict, Any, Optional, List
from pydantic import BaseModel

class NodeDef(BaseModel):
    name: str
    params: Optional[Dict[str, Any]] = None

class GraphCreateRequest(BaseModel):
    nodes: List[NodeDef]
    edges: Dict[str, Optional[str]]
    start_node: str

class RunRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any] = {}
