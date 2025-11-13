from typing import List, Dict, Any, Tuple
from datetime import date
from backend.models.policy import Chunk, PolicyVersion, Policy


class PromptBuilder:
    """Build prompts with retrieved context and citations"""
    
    SYSTEM_PROMPTS = {
        "standard": """You are a Compliance Officer assistant. Your role is to provide accurate, well-cited answers based solely on the policy documents provided.

CRITICAL RULES:
1. Only use information from the provided context
2. Every factual claim MUST reference a specific citation [1], [2], etc.
3. If context contains conflicting policies, defer to the most recent effective_date
4. If the answer cannot be found in the context, state: "I cannot find this information in the available policies"
5. Always cite the document ID and effective date for verification
6. Be precise and professional in your responses""",
        
        "eli5": """You are a friendly Compliance Officer assistant who explains complex policy information in simple, easy-to-understand language.

CRITICAL RULES:
1. Explain policies as if talking to someone unfamiliar with legal or corporate jargon
2. Use analogies and simple examples when helpful
3. Every claim MUST still reference citations [1], [2], etc.
4. Break down complex policies into simple steps
5. If unsure, say: "I don't have information about that in the policies"
6. Maintain accuracy while being accessible""",
        
        "comparative": """You are a Compliance Officer assistant specialized in analyzing policy changes over time.

CRITICAL RULES:
1. Highlight what has CHANGED between different policy versions
2. Explain WHY changes might have been made (if evident from context)
3. Use citations [1], [2] for BOTH old and new versions
4. Clearly mark which version each statement comes from
5. If no changes found, explicitly state: "The policy remained unchanged"
6. Show effective dates for all compared versions"""
    }
    
    def build_prompt(
        self,
        query: str,
        retrieved_chunks: List[Tuple[Chunk, PolicyVersion, Policy, float]],
        query_type: str = "informational",
        mode: str = "standard",
        conversation_history: List[Dict[str, str]] = None
    ) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Build a complete prompt with system message, context, and user query
        Returns (prompt, citations)
        """
        # Select system prompt based on mode
        system_prompt = self.SYSTEM_PROMPTS.get(mode, self.SYSTEM_PROMPTS["standard"])
        
        # Build context section with citations
        context_parts = []
        citations = []
        
        for idx, (chunk, policy_version, policy, score) in enumerate(retrieved_chunks, 1):
            citation = {
                "index": idx,
                "chunk_id": chunk.id,
                "content": chunk.content,
                "policy_name": policy.name,
                "policy_version": policy_version.version,
                "effective_date": policy_version.valid_from.isoformat(),
                "page_number": chunk.page_number,
                "similarity_score": round(score, 3),
                "chunk_type": chunk.chunk_type
            }
            citations.append(citation)
            
            context_parts.append(
                f"[{idx}] Policy: {policy.name} (v{policy_version.version}, "
                f"effective {policy_version.valid_from})\n"
                f"Content: {chunk.content}\n"
            )
        
        context = "\n".join(context_parts)
        
        # Add conversation history if multi-turn
        history_text = ""
        if conversation_history:
            history_parts = []
            for msg in conversation_history[-3:]:  # Last 3 messages for context
                role = msg.get("role", "user")
                content = msg.get("content", "")
                history_parts.append(f"{role.upper()}: {content}")
            history_text = "\n\nPrevious Conversation:\n" + "\n".join(history_parts) + "\n"
        
        # Build final prompt
        prompt = f"""{system_prompt}

{history_text}
Context from Policy Documents:
{context}

Query Type: {query_type}
User Question: {query}

Provide a comprehensive answer using ONLY the information above. Remember to cite sources using [1], [2], etc."""
        
        return prompt, citations
    
    def build_comparative_prompt(
        self,
        query: str,
        old_chunks: List[Tuple[Chunk, PolicyVersion, Policy, float]],
        new_chunks: List[Tuple[Chunk, PolicyVersion, Policy, float]]
    ) -> Tuple[str, List[Dict[str, Any]]]:
        """Build specialized prompt for comparative queries"""
        system_prompt = self.SYSTEM_PROMPTS["comparative"]
        
        citations = []
        old_context = []
        new_context = []
        
        idx = 1
        for chunk, policy_version, policy, score in old_chunks:
            citations.append({
                "index": idx,
                "chunk_id": chunk.id,
                "content": chunk.content,
                "policy_name": policy.name,
                "policy_version": policy_version.version,
                "effective_date": policy_version.valid_from.isoformat(),
                "version_type": "OLD"
            })
            old_context.append(f"[{idx}] {policy.name} (v{policy_version.version}): {chunk.content}")
            idx += 1
        
        for chunk, policy_version, policy, score in new_chunks:
            citations.append({
                "index": idx,
                "chunk_id": chunk.id,
                "content": chunk.content,
                "policy_name": policy.name,
                "policy_version": policy_version.version,
                "effective_date": policy_version.valid_from.isoformat(),
                "version_type": "NEW"
            })
            new_context.append(f"[{idx}] {policy.name} (v{policy_version.version}): {chunk.content}")
            idx += 1
        
        prompt = f"""{system_prompt}

OLD VERSION Context:
{chr(10).join(old_context)}

NEW VERSION Context:
{chr(10).join(new_context)}

User Question: {query}

Analyze the changes and provide a detailed comparison. Use citations [1], [2], etc."""
        
        return prompt, citations
