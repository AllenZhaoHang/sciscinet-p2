"""
Orchestrator - Coordinates multiple agents using LangGraph
"""
from typing import TypedDict, Dict, Any
import json
import pandas as pd
import re

from langgraph.graph import StateGraph, END

# 本地导入
from .data_filter_agent import DataFilterAgent
from .data_analysis_agent import DataAnalysisAgent
from .visualization_agent import VisualizationAgent


class AgentState(TypedDict):
    query: str
    filtered_data: pd.DataFrame | None
    analysis_type: str
    analysis_results: Dict[str, Any]
    visualization_spec: Dict[str, Any]
    response: Any


class MultiAgentOrchestrator:
    def __init__(self, llm):
        """
        现在传入 llm 实例（不要传 api_key；不要在这里硬编码模型名）
        """
        self.llm = llm
        self.filter_agent = DataFilterAgent(self.llm)
        self.analysis_agent = DataAnalysisAgent(self.llm)
        self.viz_agent = VisualizationAgent(self.llm)
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(AgentState)
        workflow.add_node("filter", self._filter_node)
        workflow.add_node("analyze", self._analyze_node)
        workflow.add_node("visualize", self._visualize_node)
        workflow.add_node("format_response", self._format_response_node)
        workflow.set_entry_point("filter")
        workflow.add_edge("filter", "analyze")
        workflow.add_edge("analyze", "visualize")
        workflow.add_edge("visualize", "format_response")
        workflow.add_edge("format_response", END)
        return workflow.compile()

    def _filter_node(self, state: AgentState) -> AgentState:
        """
        Filter data based on query — 使用确定性解析（不依赖 LLM 抽取），
        避免把数据全部筛空。
        支持解析：
          - 年份：所有 4 位年，或 by/in/after/since + 年
          - 最小引用：'>= 10 citations'/'10+ citations'/'at least 10 citations'
          - 简单学科关键词：computer science / ai
        """
        query = state["query"] or ""
        q = query.lower()

        # 1) 解析年份（所有 4 位年）
        years = [int(y) for y in re.findall(r"\b(?:19|20)\d{2}\b", query)]
        if not years:
            m = re.search(r"(?:by|in|after|since)\s+(20\d{2}|19\d{2})", q)
            if m:
                years = [int(m.group(1))]

        # 2) 解析最小引用数
        min_citations = None
        m = re.search(r"(?:at\s+least|>=|>\s*)(\d+)\s+citations?", q)
        if m:
            min_citations = int(m.group(1))
        else:
            m = re.search(r"(\d+)\s*\+\s*citations?", q)  # e.g. "10+ citations"
            if m:
                min_citations = int(m.group(1))

        # 3) 解析学科关键词（可按需扩展）
        field = None
        if "computer science" in q or " cs " in f" {q} ":
            field = "computer science"
        elif "artificial intelligence" in q or " ai " in f" {q} ":
            field = "artificial intelligence"

        # 4) 组装 filters（空值不放）
        filters: Dict[str, Any] = {}
        if years:
            filters["year"] = years if len(years) > 1 else years[0]
        if field:
            filters["field"] = field
        if min_citations is not None:
            filters["min_citations"] = max(0, min(min_citations, 10_000))

        # 5) 真正过滤
        df = self.filter_agent.filter_data(query, filters)

        return {**state, "filtered_data": df}

    def _analyze_node(self, state: AgentState) -> AgentState:
        df = state["filtered_data"]
        if df is None or df.empty:
            # 空结果，直接返回空分析，避免 groupby 报错
            return {**state, "analysis_type": "none", "analysis_results": {}}

        analysis_type = self.analysis_agent.get_analysis_suggestions(state["query"])
        try:
            results = self.analysis_agent.analyze(df, analysis_type)
        except Exception:
            results = {}

        return {**state, "analysis_type": analysis_type, "analysis_results": results}

    def _visualize_node(self, state: AgentState) -> AgentState:
        viz_spec = self.viz_agent.generate_from_analysis(
            state.get("analysis_type", "none"),
            state.get("analysis_results", {}),
            state.get("query", "")
        )
        return {**state, "visualization_spec": viz_spec}

    def _format_response_node(self, state: AgentState) -> AgentState:
        df = state["filtered_data"]
        count = 0 if df is None else len(df)
        summary = (
            f"Analysis complete for query: '{state.get('query','')}'\n\n"
            f"Found {count} papers matching your criteria.\n"
            f"Analysis type: {state.get('analysis_type','none')}\n"
        )
        response = {
            "summary": summary,
            "data": state.get("analysis_results", {}),
            "visualization": state.get("visualization_spec", {}),
        }
        return {**state, "response": response}

    def process_query(self, query: str) -> Dict[str, Any]:
        """Run the pipeline end-to-end for a user query."""
        initial_state: AgentState = {
            "query": query,
            "filtered_data": None,
            "analysis_type": "",
            "analysis_results": {},
            "visualization_spec": {},
            "response": {},
        }
        final_state = self.graph.invoke(initial_state)
        return final_state["response"]
