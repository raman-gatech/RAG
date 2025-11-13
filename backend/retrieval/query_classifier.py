from typing import Literal
import re


QueryType = Literal[
    "informational",
    "compliance_check",
    "update_check",
    "contradiction_check",
    "timeline_specific",
    "comparative"
]


class QueryClassifier:
    """Classify user queries into different types for specialized handling"""
    
    def __init__(self):
        self.patterns = {
            "timeline_specific": [
                r"(on|in|during|before|after)\s+\d{4}",
                r"(on|in)\s+(january|february|march|april|may|june|july|august|september|october|november|december)",
                r"as of",
                r"back then",
                r"at that time",
            ],
            "comparative": [
                r"(how|what).*(changed|different|compare)",
                r"(between|vs|versus)",
                r"(before and after|then and now)",
                r"evolution",
                r"how did.*change",
            ],
            "update_check": [
                r"(latest|current|recent|new|updated)",
                r"what'?s new",
                r"any changes",
                r"has.*changed",
            ],
            "contradiction_check": [
                r"(contradict|conflict|inconsisten)",
                r"which.*correct",
                r"different.*say",
            ],
            "compliance_check": [
                r"(allowed|permitted|compliant|violation|must|required|mandatory)",
                r"can i|may i|am i allowed",
                r"is it okay to",
                r"do i need to",
            ],
        }
    
    def classify(self, query: str) -> QueryType:
        """
        Classify query into one of the predefined types
        Uses simple pattern matching
        """
        query_lower = query.lower()
        
        for query_type, patterns in self.patterns.items():
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    return query_type
        
        return "informational"
    
    def get_search_strategy(self, query_type: QueryType) -> dict:
        """Return search parameters based on query type"""
        strategies = {
            "informational": {
                "top_k": 10,
                "rerank": True,
                "temporal_filter": "latest"
            },
            "compliance_check": {
                "top_k": 15,
                "rerank": True,
                "temporal_filter": "latest",
                "strict_citation": True
            },
            "update_check": {
                "top_k": 20,
                "rerank": True,
                "temporal_filter": "all_versions",
                "compare_versions": True
            },
            "contradiction_check": {
                "top_k": 20,
                "rerank": True,
                "temporal_filter": "all_versions",
                "detect_conflicts": True
            },
            "timeline_specific": {
                "top_k": 10,
                "rerank": True,
                "temporal_filter": "date_specific",
                "require_date": True
            },
            "comparative": {
                "top_k": 20,
                "rerank": True,
                "temporal_filter": "all_versions",
                "compare_versions": True
            },
        }
        
        return strategies.get(query_type, strategies["informational"])
