from typing import List, Dict, Optional
from app.models.story import Question, Answer, QuestionStatus, SourceOfTruth
from app.services.gemini_service import GeminiService
from app.services.vector_db_service import VectorDBService
import uuid


class WorldBuildingService:
    def __init__(self):
        self.gemini = GeminiService()
        self.vector_db = VectorDBService()
    
    async def generate_initial_questions(self, concept: str, count: int = 50) -> List[Question]:
        """Generate initial worldbuilding questions."""
        question_texts = await self.gemini.generate_initial_questions(concept, count)
        
        questions = []
        for i, text in enumerate(question_texts):
            # Remove numbering if present
            clean_text = text.lstrip('0123456789.').strip()
            questions.append(Question(
                id=str(uuid.uuid4()),
                text=clean_text,
                order=i,
                status=QuestionStatus.PENDING
            ))
        
        return questions
    
    async def process_answer(
        self, 
        answer: Answer, 
        question: Question,
        existing_questions: List[Question]
    ) -> List[Question]:
        """Process an answer and generate follow-up questions for new entities."""
        entities = await self.gemini.extract_entities(answer.text)
        
        new_questions = []
        current_max_order = max([q.order for q in existing_questions], default=0)
        
        for entity in entities:
            entity_name = entity.get('name')
            entity_type = entity.get('type')
            
            if not entity_name or not entity_type:
                continue
            
            # Check if we already have questions for this entity
            existing_entity_questions = [
                q for q in existing_questions 
                if q.entity_name == entity_name
            ]
            
            if existing_entity_questions:
                continue
            
            # Generate questions for this entity
            entity_questions = await self.gemini.generate_entity_questions(
                entity_name=entity_name,
                entity_type=entity_type,
                context=answer.text
            )
            
            for i, text in enumerate(entity_questions):
                clean_text = text.lstrip('0123456789.').strip()
                current_max_order += 1
                new_questions.append(Question(
                    id=str(uuid.uuid4()),
                    text=clean_text,
                    parent_id=question.id,
                    entity_type=entity_type,
                    entity_name=entity_name,
                    order=current_max_order,
                    status=QuestionStatus.PENDING
                ))
        
        return new_questions
    
    async def prune_entity_questions(
        self,
        entity_name: str,
        questions: List[Question]
    ) -> List[Question]:
        """Mark all questions related to an entity as pruned."""
        pruned_questions = []
        
        for question in questions:
            if question.entity_name == entity_name and question.status == QuestionStatus.PENDING:
                question.status = QuestionStatus.PRUNED
                pruned_questions.append(question)
        
        return pruned_questions
    
    async def generate_source_of_truth(
        self,
        project_id: str,
        concept: str,
        questions: List[Question],
        answers: List[Answer]
    ) -> SourceOfTruth:
        """Generate the Source of Truth document from Q&A session."""
        # Filter to only answered questions
        answered_question_ids = {a.question_id for a in answers}
        answered_questions = [q for q in questions if q.id in answered_question_ids]
        
        # Create Q&A pairs
        qa_pairs = []
        for question in answered_questions:
            answer = next((a for a in answers if a.question_id == question.id), None)
            if answer:
                qa_pairs.append({
                    "question": question.text,
                    "answer": answer.text
                })
        
        # Generate structured document
        sot_data = await self.gemini.generate_source_of_truth(concept, qa_pairs)
        
        # Parse into SourceOfTruth model
        from app.models.story import PlotOutline, Character, Setting
        
        source_of_truth = SourceOfTruth(
            plot_outline=PlotOutline(**sot_data.get('plot_outline', {})),
            characters={
                name: Character(name=name, **data) 
                for name, data in sot_data.get('characters', {}).items()
            },
            settings={
                name: Setting(name=name, **data)
                for name, data in sot_data.get('settings', {}).items()
            },
            world_rules=sot_data.get('world_rules'),
            themes=sot_data.get('themes', [])
        )
        
        # Store in vector database
        await self.vector_db.store_source_of_truth(project_id, sot_data)
        
        return source_of_truth
