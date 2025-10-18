from typing import List, Dict
from app.models.story import ChapterEvent, ChapterDraft, RefinementCommand, CommandType
from app.services.gemini_service import GeminiService
from app.services.vector_db_service import VectorDBService


class DraftingService:
    def __init__(self):
        self.gemini = GeminiService()
        self.vector_db = VectorDBService()
    
    async def generate_initial_draft(
        self,
        project_id: str,
        chapter_number: int,
        events: List[ChapterEvent]
    ) -> str:
        """Generate initial chapter draft from event list."""
        # Get relevant context from vector database
        events_text = " ".join([e.description for e in events])
        context_items = await self.vector_db.query_context(project_id, events_text, n_results=10)
        
        # Get full source of truth
        full_context = await self.vector_db.get_all_context(project_id)
        
        # Generate draft
        event_descriptions = [e.description for e in sorted(events, key=lambda x: x.order)]
        draft = await self.gemini.generate_chapter_draft(event_descriptions, full_context)
        
        return draft
    
    async def refine_draft_section(
        self,
        project_id: str,
        current_draft: str,
        refinement: RefinementCommand
    ) -> str:
        """Refine a section of the draft based on user command."""
        # Get relevant context
        context = await self.vector_db.get_all_context(project_id)
        
        if refinement.command == CommandType.EXACT:
            # User wants exact text, no modification
            return refinement.content
        
        elif refinement.command == CommandType.IMPROVE:
            # Check if instruction is too vague
            if self._is_vague(refinement.content):
                # Ask clarifying question
                question = await self.gemini.generate_clarifying_question(
                    refinement.content,
                    context
                )
                return f"[CLARIFICATION_NEEDED] {question}"
            
            # Refine the text
            refined = await self.gemini.refine_text(
                refinement.content,
                "improve",
                context
            )
            return refined
        
        elif refinement.command == CommandType.CLARIFY:
            # This is a response to a clarification request
            refined = await self.gemini.refine_text(
                refinement.content,
                "improve",
                context
            )
            return refined
        
        return refinement.content
    
    def _is_vague(self, text: str) -> bool:
        """Determine if user instruction is too vague and needs clarification."""
        vague_indicators = [
            "they talked",
            "they made jokes",
            "they discussed",
            "something happened",
            "they interacted",
            "it was",
            "there was"
        ]
        
        text_lower = text.lower()
        
        # Check for vague indicators
        has_vague_indicator = any(indicator in text_lower for indicator in vague_indicators)
        
        # Check if text is very short (less than 10 words)
        is_short = len(text.split()) < 10
        
        return has_vague_indicator and is_short
    
    async def generate_refinement_questions(
        self,
        project_id: str,
        draft: str,
        events: List[ChapterEvent]
    ) -> List[str]:
        """Generate questions to help refine the chapter draft."""
        context = await self.vector_db.get_all_context(project_id)
        
        prompt = f"""You are helping refine a chapter draft. The author has written a rough draft.

Draft:
{draft}

Story Context:
{context}

Generate 5-8 specific questions to help add detail, emotion, and depth to this draft.
Focus on:
- Character emotions and internal thoughts
- Specific dialogue
- Sensory details
- Pacing and tension
- Character motivations in this scene

Return ONLY a numbered list of questions."""

        response = await self.gemini.model.generate_content_async(prompt)
        questions = [q.strip() for q in response.text.split('\n') if q.strip() and q.strip()[0].isdigit()]
        return questions
