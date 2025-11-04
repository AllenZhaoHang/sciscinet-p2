"""
Data Filter Agent
- 优先从 backend/data 下的 Parquet 切片载入（papers_5y / citations_5y / authorships_5y）
- 若未找到，回退到 CSV 示例数据 data/sample_papers.csv（不存在则自动生成）
- 提供基础的筛选与汇总能力
"""

from __future__ import annotations

import os
import sys
from typing import Any, Dict, Optional

import pandas as pd


class DataFilterAgent:
    """
    用法：
        agent = DataFilterAgent(llm, data_dir=None, data_path="data/sample_papers.csv")

    参数优先级：
        1) 显式传入 data_dir
        2) 环境变量 SCISCINET_DATA_PATH
        3) 默认：<repo>/backend/data 目录（相对本文件两级向上）

    数据加载优先级：
        A) data_dir 下存在 Parquet 切片：
           - papers_5y.parquet（必选）
           - citations_5y.parquet（可选）
           - authorships_5y.parquet（可选）
        B) 回退到 CSV：data_path（默认 data/sample_papers.csv）
           - 文件不存在会自动生成示例数据
    """

    PAPER_FILE = "papers_5y.parquet"
    CITE_FILE = "citations_5y.parquet"
    AUTH_FILE = "authorships_5y.parquet"

    def __init__(self, llm: Any, data_dir: Optional[str] = None, data_path: str = "data/sample_papers.csv"):
        self.llm = llm

        # 解析数据目录（优先 data_dir，其次 env，最后默认 backend/data）
        if data_dir:
            self.data_dir = data_dir
        else:
            env_dir = os.environ.get("SCISCINET_DATA_PATH")
            if env_dir:
                self.data_dir = env_dir
            else:
                # 默认指向 <repo>/backend/data
                backend_dir = os.path.dirname(os.path.dirname(__file__))  # backend/
                self.data_dir = os.path.join(backend_dir, "data")

        self.data_path = data_path  # CSV 回退路径（相对运行目录或绝对路径均可）

        # DataFrames
        self.papers_df: Optional[pd.DataFrame] = None
        self.citations_df: Optional[pd.DataFrame] = None
        self.authorships_df: Optional[pd.DataFrame] = None

        # 为了兼容你原有的 self.data 用法，保持一个主 DataFrame 指针
        self.data: Optional[pd.DataFrame] = None

        # 可用年份（调试用）
        self._available_years: list[int] = []

        # 载入数据
        self.load_data()

    # -----------------------------
    # 加载数据
    # -----------------------------
    def load_data(self) -> None:
        """
        优先尝试从 data_dir 读取 Parquet 切片；否则回退到 CSV（并在缺失时自动生成示例数据）。
        """
        papers_fp = os.path.join(self.data_dir, self.PAPER_FILE)
        citations_fp = os.path.join(self.data_dir, self.CITE_FILE)
        authorships_fp = os.path.join(self.data_dir, self.AUTH_FILE)

        has_parquet = os.path.exists(papers_fp)

        if has_parquet:
            # 读取 Parquet 切片
            self.papers_df = pd.read_parquet(papers_fp)

            if os.path.exists(citations_fp):
                self.citations_df = pd.read_parquet(citations_fp)

            if os.path.exists(authorships_fp):
                self.authorships_df = pd.read_parquet(authorships_fp)

            # 主 DataFrame 指向论文表
            self.data = self.papers_df

        else:
            # 回退到 CSV（你原本的逻辑，保持兼容）
            if os.path.exists(self.data_path):
                self.data = pd.read_csv(self.data_path)
            else:
                # 自动生成示例数据
                sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                try:
                    from data.sample_data import generate_sample_data, save_sample_data
                except Exception as e:
                    raise RuntimeError(
                        f"无法导入示例数据生成器：{e}\n"
                        "请确保存在 backend/data/sample_data.py 或提前准备 Parquet 切片到 backend/data/"
                    )
                df = generate_sample_data()
                os.makedirs(os.path.dirname(self.data_path), exist_ok=True)
                save_sample_data(df, self.data_path)
                self.data = df

            # 为了接口一致性，补齐 self.papers_df
            self.papers_df = self.data.copy()

        # 记录可用年份（调试）
        base = self.papers_df if self.papers_df is not None else self.data
        if base is not None and "year" in base.columns:
            self._available_years = sorted(pd.Series(base["year"]).dropna().unique().tolist())
        else:
            self._available_years = []

    # -----------------------------
    # 过滤（含逐级放宽）
    # -----------------------------
    def filter_data(self, query: str = "", filters: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
        """
        基于 query 与 filters 过滤论文表（papers_5y 或 CSV 示例）。
        若结果为空，逐级放宽：去掉 min_citations -> 去掉 field -> 只保留 year -> 全放开
        """
        if self.papers_df is not None:
            df0 = self.papers_df.copy()
        elif self.data is not None:
            df0 = self.data.copy()
        else:
            raise RuntimeError("数据尚未载入，请检查初始化或数据文件是否存在。")

        def apply_filters(df: pd.DataFrame, flt: Dict[str, Any]) -> pd.DataFrame:
            out = df
            if "year" in flt and "year" in out.columns:
                yrs = flt["year"]
                if isinstance(yrs, list):
                    out = out[out["year"].isin(yrs)]
                else:
                    out = out[out["year"] == yrs]
            if "field" in flt and "field" in out.columns:
                fld = flt["field"]
                if isinstance(fld, list):
                    out = out[out["field"].isin(fld)]
                else:
                    out = out[out["field"] == fld]
            if "institution" in flt and "institution" in out.columns:
                inst = flt["institution"]
                if isinstance(inst, list):
                    out = out[out["institution"].isin(inst)]
                else:
                    out = out[out["institution"] == inst]
            if "min_citations" in flt and "citations" in out.columns:
                out = out[out["citations"] >= int(flt["min_citations"])]
            if "min_patents" in flt and "patent_count" in out.columns:
                out = out[out["patent_count"] >= int(flt["min_patents"])]
            return out

        filters = (filters or {}).copy()
        df = apply_filters(df0, filters)

        # 空则逐级放宽
        if df.empty and filters:
            # 1) 去掉 min_citations
            f1 = {k: v for k, v in filters.items() if k != "min_citations"}
            df = apply_filters(df0, f1)

        if df.empty and ("field" in (filters or {})):
            # 2) 去掉 field
            f2 = {k: v for k, v in filters.items() if k not in ("min_citations", "field")}
            df = apply_filters(df0, f2)

        if df.empty and ("year" in (filters or {})):
            # 3) 只保留 year
            f3 = {"year": filters["year"]}
            df = apply_filters(df0, f3)

        if df.empty:
            # 4) 全放开
            df = df0

        return df

    # -----------------------------
    # 汇总
    # -----------------------------
    def get_summary(self) -> Dict[str, Any]:
        """
        返回基础汇总信息：
            - total_papers
            - fields（若有）
            - years.min / years.max
            - total_citations（若有列）
            - institutions_top（若有列，前 5）
        """
        base = self.papers_df if self.papers_df is not None else self.data
        if base is None or base.empty:
            return {
                "total_papers": 0,
                "fields": [],
                "years": {"min": None, "max": None},
                "total_citations": 0,
                "institutions_top": [],
            }

        out: Dict[str, Any] = {"total_papers": int(len(base))}

        if "field" in base.columns:
            out["fields"] = sorted(pd.Series(base["field"].dropna().unique()).astype(str).tolist())
        else:
            out["fields"] = []

        if "year" in base.columns:
            out["years"] = {
                "min": int(pd.to_numeric(base["year"], errors="coerce").min()),
                "max": int(pd.to_numeric(base["year"], errors="coerce").max()),
            }
        else:
            out["years"] = {"min": None, "max": None}

        if "citations" in base.columns:
            total_cit = pd.to_numeric(base["citations"], errors="coerce").fillna(0).sum()
            out["total_citations"] = int(total_cit)
        else:
            out["total_citations"] = 0

        if "institution" in base.columns:
            inst_counts = (
                base["institution"].dropna().astype(str).value_counts().head(5).reset_index()
            )
            inst_counts.columns = ["institution", "count"]
            out["institutions_top"] = inst_counts.to_dict(orient="records")
        else:
            out["institutions_top"] = []

        return out
