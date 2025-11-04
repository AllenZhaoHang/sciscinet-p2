"""
Data Analysis Agent - Performs statistical analysis on filtered data
"""
import pandas as pd
from typing import Dict, Any

class DataAnalysisAgent:
    def __init__(self, llm):
        self.llm = llm

    def _has_columns(self, df: pd.DataFrame, cols) -> bool:
        return all(c in df.columns for c in cols)

    def analyze(self, df: pd.DataFrame, analysis_type: str) -> Dict[str, Any]:
        results: Dict[str, Any] = {}
        if df is None or df.empty:
            return results

        try:
            if analysis_type == "count_by_field" and self._has_columns(df, ["field"]):
                results = df.groupby("field").size().to_dict()
                results = {str(k): int(v) for k, v in results.items()}

            elif analysis_type == "count_by_year" and self._has_columns(df, ["year"]):
                results = df.groupby("year").size().to_dict()
                results = {str(k): int(v) for k, v in results.items()}

            elif analysis_type == "citations_by_field" and self._has_columns(df, ["field", "citations"]):
                results = df.groupby("field")["citations"].sum().to_dict()
                results = {str(k): int(v) for k, v in results.items()}

            elif analysis_type == "citations_by_year" and self._has_columns(df, ["year", "citations"]):
                results = df.groupby("year")["citations"].sum().to_dict()
                results = {str(k): int(v) for k, v in results.items()}

            elif analysis_type == "avg_citations_by_field" and self._has_columns(df, ["field", "citations"]):
                results = df.groupby("field")["citations"].mean().to_dict()
                results = {str(k): float(v) for k, v in results.items()}

        except Exception:
            results = {}

        return results

    def get_analysis_suggestions(self, query: str) -> str:
        prompt = f"""
        Based on the user query: "{query}"
        Return exactly one of:
        count_by_field | count_by_year | citations_by_field | citations_by_year | avg_citations_by_field
        """
        try:
            response = self.llm.invoke(prompt)
            return response.content.strip().lower()
        except Exception:
            return "count_by_year"
