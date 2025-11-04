"""
Visualization Agent - Generates Vega-Lite specifications for visualizations
"""
from langchain_openai import ChatOpenAI
from typing import Dict, Any
import json

class VisualizationAgent:
    def __init__(self, llm):
        self.llm = llm
    
    def generate_vega_lite_spec(self, data: Dict[str, Any], chart_type: str = "bar", 
                                title: str = "", x_field: str = "", y_field: str = "") -> Dict[str, Any]:
        """Generate Vega-Lite specification"""
        
        # Handle empty data
        if not data or len(data) == 0:
            return {
                "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
                "description": title or "No data available",
                "data": {"values": []},
                "mark": "text",
                "encoding": {
                    "text": {"value": "No data available for visualization"}
                }
            }
        
        # Convert data dict to array format
        data_array = []
        for key, value in data.items():
            data_array.append({x_field or "category": key, y_field or "value": value})
        
        # Determine chart type
        mark_type = "bar" if chart_type == "bar" else "line"
        
        spec = {
            "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
            "description": title or "Visualization",
            "data": {"values": data_array},
            "mark": {
                "type": mark_type,
                "tooltip": True
            },
            "encoding": {
                "x": {
                    "field": x_field or "category",
                    "type": "ordinal" if chart_type == "bar" else "quantitative",
                    "title": x_field or "Category",
                    "axis": {"labelAngle": -45 if chart_type == "bar" else 0}
                },
                "y": {
                    "field": y_field or "value",
                    "type": "quantitative",
                    "title": y_field or "Value"
                },
                "color": {
                    "value": "#4CAF50"
                }
            },
            "width": 600,
            "height": 400
        }
        
        # Add interactions
        if chart_type == "bar":
            spec["selection"] = {
                "highlight": {
                    "type": "single",
                    "on": "mouseover",
                    "nearest": True,
                    "clear": "mouseout"
                }
            }
            spec["encoding"]["opacity"] = {
                "condition": {"selection": "highlight", "value": 1.0},
                "value": 0.7
            }
        
        return spec
    
    def generate_from_analysis(self, analysis_type: str, data: Dict[str, Any], 
                               query: str = "") -> Dict[str, Any]:
        """Generate visualization based on analysis type"""
        
        if "field" in analysis_type:
            x_field = "field"
            title = "Papers by Field" if "count" in analysis_type else "Citations by Field"
            chart_type = "bar"
        elif "year" in analysis_type:
            x_field = "year"
            title = "Papers by Year" if "count" in analysis_type else "Citations by Year"
            chart_type = "line"
        else:
            x_field = "category"
            title = "Analysis Results"
            chart_type = "bar"
        
        y_field = "count" if "count" in analysis_type else "citations"
        
        return self.generate_vega_lite_spec(
            data=data,
            chart_type=chart_type,
            title=title,
            x_field=x_field,
            y_field=y_field
        )

