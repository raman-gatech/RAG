import re
from typing import Dict, Any, List, Tuple


class DecisionEngine:
    """
    Validate LLM responses against deterministic rules
    Ensures compliance with policy requirements
    """
    
    def __init__(self):
        self.rules = [
            self.check_has_citations,
            self.check_no_hallucination,
            self.check_citation_support,
        ]
    
    def validate(
        self,
        llm_response: str,
        citations: List[Dict[str, Any]],
        query_type: str
    ) -> Tuple[bool, List[str], str]:
        """
        Validate LLM response against all rules
        Returns (is_valid, errors, corrected_response)
        """
        errors = []
        
        for rule in self.rules:
            is_valid, error_msg = rule(llm_response, citations, query_type)
            if not is_valid:
                errors.append(error_msg)
        
        if errors:
            return False, errors, self._generate_fallback(llm_response, errors)
        
        return True, [], llm_response
    
    def check_has_citations(
        self,
        response: str,
        citations: List[Dict[str, Any]],
        query_type: str
    ) -> Tuple[bool, str]:
        """Rule: Response must include at least one citation"""
        citation_pattern = r'\[\d+\]'
        has_citations = bool(re.search(citation_pattern, response))
        
        if not has_citations and citations:
            return False, "Response lacks citations despite available context"
        
        return True, ""
    
    def check_no_hallucination(
        self,
        response: str,
        citations: List[Dict[str, Any]],
        query_type: str
    ) -> Tuple[bool, str]:
        """Rule: Check if response contains unsupported claims"""
        # Simple check: if response is very detailed but has no citations, it's suspicious
        if len(response) > 500 and not re.search(r'\[\d+\]', response):
            return False, "Response appears to contain unsupported claims"
        
        return True, ""
    
    def check_citation_support(
        self,
        response: str,
        citations: List[Dict[str, Any]],
        query_type: str
    ) -> Tuple[bool, str]:
        """Rule: All citation numbers must correspond to actual citations"""
        cited_numbers = set()
        for match in re.finditer(r'\[(\d+)\]', response):
            cited_numbers.add(int(match.group(1)))
        
        available_citations = {c["index"] for c in citations}
        
        invalid_citations = cited_numbers - available_citations
        if invalid_citations:
            return False, f"Invalid citation numbers: {invalid_citations}"
        
        return True, ""
    
    def _generate_fallback(self, original_response: str, errors: List[str]) -> str:
        """Generate a safe fallback response when validation fails"""
        return (
            "I apologize, but I cannot provide a fully verified answer at this time. "
            "The available policy documents do not contain sufficient information to "
            "answer your question with the required level of certainty. Please consult "
            "with your compliance team for guidance on this matter."
        )
    
    def detect_policy_conflicts(self, citations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect potential conflicts between different policy versions
        Returns list of conflict warnings
        """
        conflicts = []
        
        # Group citations by policy name
        policy_groups = {}
        for citation in citations:
            policy_name = citation.get("policy_name")
            if policy_name not in policy_groups:
                policy_groups[policy_name] = []
            policy_groups[policy_name].append(citation)
        
        # Check for multiple versions of same policy
        for policy_name, cites in policy_groups.items():
            versions = {c.get("policy_version") for c in cites}
            if len(versions) > 1:
                conflicts.append({
                    "type": "version_conflict",
                    "policy": policy_name,
                    "versions": list(versions),
                    "warning": f"Multiple versions of '{policy_name}' were referenced"
                })
        
        return conflicts
