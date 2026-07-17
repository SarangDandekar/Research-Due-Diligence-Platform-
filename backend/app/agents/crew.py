import json
import os

from crewai import Agent, Crew, LLM, Process, Task

from app.core.config import settings
from app.services.tavily_service import tavily_service


def _get_llm() -> LLM:
    if settings.openai_api_key:
        os.environ["OPENAI_API_KEY"] = settings.openai_api_key
    return LLM(
        model=settings.llm_model,
        temperature=settings.llm_temperature,
        api_key=settings.openai_api_key or None,
    )


def create_planner_agent() -> Agent:
    return Agent(
        role="Research Planner",
        goal="Break complex research topics into focused, answerable sub-questions",
        backstory=(
            "You are a senior research strategist who excels at decomposing "
            "broad topics into precise investigative questions."
        ),
        llm=_get_llm(),
        verbose=True,
        allow_delegation=False,
    )


def create_researcher_agent() -> Agent:
    return Agent(
        role="Web Researcher",
        goal="Gather credible, recent information from web sources",
        backstory=(
            "You are an expert investigative researcher skilled at finding "
            "authoritative sources and extracting key facts."
        ),
        llm=_get_llm(),
        verbose=True,
        allow_delegation=False,
    )


def create_fact_checker_agent() -> Agent:
    return Agent(
        role="Fact Checker",
        goal="Cross-validate claims across multiple sources and flag inconsistencies",
        backstory=(
            "You are a meticulous fact-checker who verifies information "
            "by comparing multiple independent sources."
        ),
        llm=_get_llm(),
        verbose=True,
        allow_delegation=False,
    )


def create_analyst_agent() -> Agent:
    return Agent(
        role="Research Analyst",
        goal="Synthesize findings into actionable insights and identify patterns",
        backstory=(
            "You are a strategic analyst who transforms raw research data "
            "into clear, structured insights."
        ),
        llm=_get_llm(),
        verbose=True,
        allow_delegation=False,
    )


def create_report_writer_agent() -> Agent:
    return Agent(
        role="Report Writer",
        goal="Produce polished, well-cited research reports",
        backstory=(
            "You are a professional report writer who creates clear, "
            "executive-ready documents with proper citations."
        ),
        llm=_get_llm(),
        verbose=True,
        allow_delegation=False,
    )


def _parse_json_array(text: str, fallback: list[dict]) -> list[dict]:
    try:
        start = text.find("[")
        end = text.rfind("]") + 1
        if start >= 0 and end > start:
            return json.loads(text[start:end])
    except (json.JSONDecodeError, ValueError):
        pass
    return fallback


def _run_crew(agents: list[Agent], tasks: list[Task]) -> str:
    crew = Crew(agents=agents, tasks=tasks, process=Process.sequential, verbose=True)
    result = crew.kickoff()
    return str(result)


def run_planning_crew(topic: str, depth: str) -> tuple[list[dict], str]:
    question_count = {"quick": 3, "standard": 5, "deep": 8}.get(depth, 5)
    planner = create_planner_agent()
    task = Task(
        description=(
            f"Break down this research topic into exactly {question_count} "
            f"focused sub-questions:\n\nTopic: {topic}\n\n"
            "Return ONLY a JSON array of objects with keys: question (string), priority (1-3)."
        ),
        expected_output=f"A JSON array of {question_count} sub-questions.",
        agent=planner,
    )
    result = _run_crew([planner], [task])
    sub_questions = _parse_json_array(result, [{"question": topic, "priority": 1}])
    return sub_questions, result


def run_research_phase(sub_questions: list[dict]) -> tuple[list[dict], str]:
    queries = [sq["question"] if isinstance(sq, dict) else str(sq) for sq in sub_questions]
    sources = tavily_service.search_multiple(queries, max_results=3)
    researcher = create_researcher_agent()
    sources_text = json.dumps(sources, indent=2)
    task = Task(
        description=(
            f"Analyze these web search results and extract key facts:\n\n{sources_text}\n\n"
            "Summarize the most important findings with source references."
        ),
        expected_output="A structured summary of research findings with citations.",
        agent=researcher,
    )
    result = _run_crew([researcher], [task])
    return sources, result


def run_verification_phase(sources: list[dict], research_summary: str) -> tuple[list[dict], str]:
    fact_checker = create_fact_checker_agent()
    sources_text = json.dumps(sources, indent=2)
    task = Task(
        description=(
            f"Cross-validate these research findings:\n\n"
            f"Sources:\n{sources_text}\n\n"
            f"Summary:\n{research_summary}\n\n"
            "Identify verified facts, flag contradictions, and rate source reliability."
        ),
        expected_output="A verification report with confirmed facts and flagged issues.",
        agent=fact_checker,
    )
    result = _run_crew([fact_checker], [task])
    return sources, result


def run_synthesis_and_report(
    topic: str, verification: str, sources: list[dict]
) -> tuple[str, str]:
    analyst = create_analyst_agent()
    writer = create_report_writer_agent()

    analysis_task = Task(
        description=(
            f"Synthesize research on '{topic}' into strategic insights:\n\n"
            f"Verified findings:\n{verification}"
        ),
        expected_output="Strategic analysis with key insights, risks, and opportunities.",
        agent=analyst,
    )

    sources_text = "\n".join(
        f"- [{s.get('title', 'Source')}]({s.get('url', '')})" for s in sources[:10]
    )
    report_task = Task(
        description=(
            f"Write a professional due diligence report on '{topic}'.\n\n"
            "Include: Executive Summary, Key Findings, Risk Assessment, "
            "Opportunities, and Sources.\n\n"
            f"Available sources:\n{sources_text}"
        ),
        expected_output="A complete markdown research report with citations.",
        agent=writer,
        context=[analysis_task],
    )

    result = _run_crew([analyst, writer], [analysis_task, report_task])
    return result, result
