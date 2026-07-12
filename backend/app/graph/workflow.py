from typing import Annotated, Any, TypedDict

import operator
from langgraph.graph import END, StateGraph

from app.agents.crew import (
    run_planning_crew,
    run_research_phase,
    run_synthesis_and_report,
    run_verification_phase,
)


class GraphState(TypedDict, total=False):
    topic: str
    depth: str
    session_id: int
    sub_questions: list[dict]
    raw_sources: list[dict]
    verified_sources: list[dict]
    research_summary: str
    verification_summary: str
    analysis: str
    report: str
    agent_steps: Annotated[list[dict], operator.add]
    status: str
    error: str | None


def _add_step(state: GraphState, agent: str, action: str, output: str) -> list[dict]:
    return [{"agent_name": agent, "action": action, "output": output[:2000]}]


def plan_node(state: GraphState) -> dict[str, Any]:
    sub_questions, output = run_planning_crew(state["topic"], state["depth"])
    return {
        "sub_questions": sub_questions,
        "status": "researching",
        "agent_steps": _add_step(state, "Planner", "Decomposed topic into sub-questions", output),
    }


def research_node(state: GraphState) -> dict[str, Any]:
    sources, summary = run_research_phase(state["sub_questions"])
    return {
        "raw_sources": sources,
        "research_summary": summary,
        "status": "verifying",
        "agent_steps": _add_step(state, "Web Researcher", "Gathered web sources", summary),
    }


def verify_node(state: GraphState) -> dict[str, Any]:
    verified, verification = run_verification_phase(state["raw_sources"], state["research_summary"])
    return {
        "verified_sources": verified,
        "verification_summary": verification,
        "status": "synthesizing",
        "agent_steps": _add_step(state, "Fact Checker", "Verified findings", verification),
    }


def synthesize_node(state: GraphState) -> dict[str, Any]:
    report, output = run_synthesis_and_report(
        state["topic"], state["verification_summary"], state["verified_sources"]
    )
    return {
        "report": report,
        "analysis": output,
        "status": "completed",
        "agent_steps": _add_step(state, "Report Writer", "Generated final report", output),
    }


def build_research_graph():
    graph = StateGraph(GraphState)

    graph.add_node("plan", plan_node)
    graph.add_node("research", research_node)
    graph.add_node("verify", verify_node)
    graph.add_node("synthesize", synthesize_node)

    graph.set_entry_point("plan")
    graph.add_edge("plan", "research")
    graph.add_edge("research", "verify")
    graph.add_edge("verify", "synthesize")
    graph.add_edge("synthesize", END)

    return graph.compile()


research_graph = build_research_graph()
