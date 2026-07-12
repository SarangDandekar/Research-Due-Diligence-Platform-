import json
from typing import TypedDict

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.core.config import settings
from app.services.tavily_service import tavily_service


class ResearchState(TypedDict):
    topic: str
    depth: str
    sub_questions: list[dict]
    raw_sources: list[dict]
    verified_sources: list[dict]
    analysis: str
    report: str
    agent_steps: list[dict]


AGENT_PROFILES = {
    "planner": {
        "role": "Research Planner",
        "system": (
            "You are a senior research strategist who excels at decomposing "
            "broad topics into precise investigative questions."
        ),
    },
    "researcher": {
        "role": "Web Researcher",
        "system": (
            "You are an expert investigative researcher skilled at finding "
            "authoritative sources and extracting key facts."
        ),
    },
    "fact_checker": {
        "role": "Fact Checker",
        "system": (
            "You are a meticulous fact-checker who verifies information "
            "by comparing multiple independent sources."
        ),
    },
    "analyst": {
        "role": "Research Analyst",
        "system": (
            "You are a strategic analyst who transforms raw research data "
            "into clear, structured insights."
        ),
    },
    "report_writer": {
        "role": "Report Writer",
        "system": (
            "You are a professional report writer who creates clear, "
            "executive-ready documents with proper citations."
        ),
    },
}


def _get_llm() -> ChatOpenAI:
    return ChatOpenAI(
        model=settings.llm_model,
        temperature=settings.llm_temperature,
        api_key=settings.openai_api_key or None,
    )


def _run_agent(agent_key: str, task: str) -> str:
    profile = AGENT_PROFILES[agent_key]
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", f"You are the {profile['role']}. {profile['system']}"),
            ("human", "{task}"),
        ]
    )
    chain = prompt | _get_llm() | StrOutputParser()
    return chain.invoke({"task": task})


def _parse_json_array(text: str, fallback: list[dict]) -> list[dict]:
    try:
        start = text.find("[")
        end = text.rfind("]") + 1
        if start >= 0 and end > start:
            return json.loads(text[start:end])
    except (json.JSONDecodeError, ValueError):
        pass
    return fallback


def run_planning_crew(topic: str, depth: str) -> tuple[list[dict], str]:
    question_count = {"quick": 3, "standard": 5, "deep": 8}.get(depth, 5)
    result = _run_agent(
        "planner",
        (
            f"Break down this research topic into exactly {question_count} "
            f"focused sub-questions:\n\nTopic: {topic}\n\n"
            "Return ONLY a JSON array of objects with keys: question (string), priority (1-3)."
        ),
    )
    sub_questions = _parse_json_array(result, [{"question": topic, "priority": 1}])
    return sub_questions, result


def run_research_phase(sub_questions: list[dict]) -> tuple[list[dict], str]:
    queries = [sq["question"] if isinstance(sq, dict) else str(sq) for sq in sub_questions]
    sources = tavily_service.search_multiple(queries, max_results=3)
    sources_text = json.dumps(sources, indent=2)
    result = _run_agent(
        "researcher",
        (
            f"Analyze these web search results and extract key facts:\n\n{sources_text}\n\n"
            "Summarize the most important findings with source references."
        ),
    )
    return sources, result


def run_verification_phase(sources: list[dict], research_summary: str) -> tuple[list[dict], str]:
    sources_text = json.dumps(sources, indent=2)
    result = _run_agent(
        "fact_checker",
        (
            f"Cross-validate these research findings:\n\n"
            f"Sources:\n{sources_text}\n\n"
            f"Summary:\n{research_summary}\n\n"
            "Identify verified facts, flag contradictions, and rate source reliability."
        ),
    )
    return sources, result


def run_synthesis_and_report(
    topic: str, verification: str, sources: list[dict]
) -> tuple[str, str]:
    analysis = _run_agent(
        "analyst",
        (
            f"Synthesize research on '{topic}' into strategic insights:\n\n"
            f"Verified findings:\n{verification}"
        ),
    )

    sources_text = "\n".join(
        f"- [{s.get('title', 'Source')}]({s.get('url', '')})" for s in sources[:10]
    )
    report = _run_agent(
        "report_writer",
        (
            f"Write a professional due diligence report on '{topic}'.\n\n"
            "Include: Executive Summary, Key Findings, Risk Assessment, "
            "Opportunities, and Sources.\n\n"
            f"Strategic analysis:\n{analysis}\n\n"
            f"Available sources:\n{sources_text}"
        ),
    )
    return report, report
