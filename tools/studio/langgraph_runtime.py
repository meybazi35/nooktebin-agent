"""Optional LangGraph execution adapter; native engine remains the offline fallback."""
from typing import TypedDict, Any


class StudioGraphState(TypedDict, total=False):
    project_id: str
    topic: str
    duration_seconds: int
    mode: str
    rounds: int
    result: dict[str, Any]


def run_with_langgraph(engine, topic, duration_seconds=15, mode="full", project_id=None, rounds=None):
    try:
        from langgraph.graph import StateGraph, START, END
    except ImportError as exc:
        raise RuntimeError(
            "LangGraph is optional. Install requirements-agent-runtime.txt to enable it."
        ) from exc

    def create(state):
        pid = engine.create_project(state["topic"], state.get("duration_seconds", 15),
                                    state.get("mode", "full"), state.get("project_id"))
        return {"project_id": pid}

    def deliberate(state):
        return {"result": engine.deliberate(state["project_id"], state.get("rounds"))}

    def finalize(state):
        result = engine.result(state["project_id"])
        return {"result": result}

    graph = StateGraph(StudioGraphState)
    graph.add_node("create_project", create)
    graph.add_node("multi_agent_deliberation", deliberate)
    graph.add_node("finalize", finalize)
    graph.add_edge(START, "create_project")
    graph.add_edge("create_project", "multi_agent_deliberation")
    graph.add_edge("multi_agent_deliberation", "finalize")
    graph.add_edge("finalize", END)
    app = graph.compile()
    return app.invoke({"topic":topic, "duration_seconds":duration_seconds,
                       "mode":mode, "project_id":project_id, "rounds":rounds})
