import google.generativeai as genai
from typing import List, Dict, Optional
from app.config import settings
import base64
import io


class GeminiService:
    def __init__(self):
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-1.5-pro')
        self.tts_model = None  # TTS model initialization
        
    def _init_tts(self):
        """Initialize TTS model if not already initialized."""
        if self.tts_model is None:
            try:
                # Note: As of now, Gemini doesn't have native TTS
                # We'll use Google Cloud Text-to-Speech API instead
                # This requires google-cloud-texttospeech package
                from google.cloud import texttospeech
                self.tts_model = texttospeech.TextToSpeechClient()
            except ImportError:
                # Fallback: TTS not available
                self.tts_model = False
    
    async def text_to_speech(self, text: str, language_code: str = "en-US") -> Optional[str]:
        """
        Convert text to speech using Google Cloud TTS.
        Returns base64-encoded audio data.
        """
        self._init_tts()
        
        if self.tts_model is False:
            # TTS not available
            return None
        
        try:
            from google.cloud import texttospeech
            
            # Set the text input to be synthesized
            synthesis_input = texttospeech.SynthesisInput(text=text)
            
            # Build the voice request
            voice = texttospeech.VoiceSelectionParams(
                language_code=language_code,
                name=f"{language_code}-Neural2-C",  # Neural2 voices sound more natural
                ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL
            )
            
            # Select the type of audio file
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=1.0,
                pitch=0.0
            )
            
            # Perform the text-to-speech request
            response = self.tts_model.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config
            )
            
            # Encode audio content to base64
            audio_base64 = base64.b64encode(response.audio_content).decode('utf-8')
            return audio_base64
            
        except Exception as e:
            print(f"TTS Error: {e}")
            return None
        
    async def generate_initial_questions(self, concept: str, count: int = 50) -> List[str]:
        """Generate initial worldbuilding questions based on the story concept."""
        prompt = f"""You are a creative writing assistant helping an author develop their novel.
        
Story Concept: {concept}

Generate exactly {count} thoughtful, specific questions to help flesh out this story. 
Focus on:
- Characters (names, backgrounds, motivations, relationships)
- Setting (location, time period, atmosphere, rules)
- Plot (key events, conflicts, stakes)
- World-building (culture, technology, magic systems if applicable)
- Themes and tone

Return ONLY a numbered list of questions, one per line. No additional commentary."""

        response = await self.model.generate_content_async(prompt)
        questions = [q.strip() for q in response.text.split('\n') if q.strip() and q.strip()[0].isdigit()]
        return questions[:count]
    
    async def generate_entity_questions(self, entity_name: str, entity_type: str, context: str) -> List[str]:
        """Generate follow-up questions about a newly introduced entity."""
        prompt = f"""You are helping develop a novel. The author just mentioned a {entity_type} named "{entity_name}".

Context: {context}

Generate 10-15 specific questions to fully develop this {entity_type}. 
For characters, ask about: background, personality, motivations, relationships, appearance, role in story.
For places, ask about: location, atmosphere, significance, who frequents it, history.
For objects, ask about: appearance, function, origin, significance.

Return ONLY a numbered list of questions, one per line."""

        response = await self.model.generate_content_async(prompt)
        questions = [q.strip() for q in response.text.split('\n') if q.strip() and q.strip()[0].isdigit()]
        return questions
    
    async def extract_entities(self, answer_text: str) -> List[Dict[str, str]]:
        """Extract new entities (characters, places, objects) from an answer."""
        prompt = f"""Analyze this text from a novel development session and identify any NEW entities that should be explored further.

Text: {answer_text}

Identify:
- Characters (people, animals with names)
- Places (specific locations, buildings, cities)
- Important objects (significant items mentioned)

Return a JSON array of objects with "name" and "type" fields. If no new entities, return an empty array.
Example: [{{"name": "Mr. Silas", "type": "character"}}, {{"name": "The Underground Market", "type": "place"}}]

Return ONLY valid JSON, no other text."""

        response = await self.model.generate_content_async(prompt)
        try:
            import json
            entities = json.loads(response.text.strip())
            return entities if isinstance(entities, list) else []
        except:
            return []
    
    async def generate_source_of_truth(self, concept: str, qa_pairs: List[Dict[str, str]]) -> Dict:
        """Generate the structured Source of Truth document from Q&A session."""
        qa_text = "\n\n".join([f"Q: {qa['question']}\nA: {qa['answer']}" for qa in qa_pairs])
        
        prompt = f"""You are creating a comprehensive story bible for a novel.

Original Concept: {concept}

Q&A Session:
{qa_text}

Create a detailed, structured story bible in JSON format with these sections:

1. plot_outline: {{
   "summary": "comprehensive plot summary",
   "major_events": ["event1", "event2", ...],
   "arcs": [{{"arc_name": "description"}}, ...]
}}

2. characters: {{
   "Character Name": {{
     "background": "...",
     "motivations": "...",
     "relationships": {{"other_character": "relationship"}},
     "physical_description": "...",
     "personality": "...",
     "relevance": "role in story"
   }}
}}

3. settings: {{
   "Location Name": {{
     "description": "...",
     "atmosphere": "...",
     "rules": "...",
     "relevance": "..."
   }}
}}

4. world_rules: "any special rules, magic systems, technology, etc."

5. themes: ["theme1", "theme2", ...]

Return ONLY valid JSON, no other text."""

        response = await self.model.generate_content_async(prompt)
        try:
            import json
            return json.loads(response.text.strip())
        except:
            return {}
    
    async def generate_chapter_draft(self, events: List[str], source_of_truth: Dict) -> str:
        """Generate initial chapter draft from event list."""
        events_text = "\n".join([f"{i+1}. {event}" for i, event in enumerate(events)])
        
        prompt = f"""You are a novelist writing a chapter based on these events.

Story Context:
{source_of_truth}

Chapter Events:
{events_text}

Write a rough draft of this chapter. Focus on:
- Following the events in order
- Using details from the story context
- Natural dialogue and pacing
- Showing, not telling

IMPORTANT: Only write what's in the event list. Do NOT add events or advance the plot beyond what's specified.

Write the chapter draft:"""

        response = await self.model.generate_content_async(prompt)
        return response.text.strip()
    
    async def refine_text(self, text: str, command: str, context: Dict) -> str:
        """Refine text based on user command (exact or improve)."""
        if command == "exact":
            return text
        
        prompt = f"""You are refining prose for a novel.

Story Context:
{context}

User's idea: {text}

Rewrite this into evocative, polished prose that:
- Matches the character's personality and voice
- Fits the story's tone
- Uses vivid, specific details
- Shows emotion through action and dialogue

Return ONLY the refined text, no commentary."""

        response = await self.model.generate_content_async(prompt)
        return response.text.strip()
    
    async def generate_clarifying_question(self, vague_instruction: str, context: Dict) -> str:
        """Generate a clarifying question when user input is too vague."""
        prompt = f"""The author gave this vague instruction: "{vague_instruction}"

Story Context:
{context}

Ask ONE specific clarifying question to help you write better prose. Be concise.

Question:"""

        response = await self.model.generate_content_async(prompt)
        return response.text.strip()
    
    async def describe_image(self, image_data: bytes) -> str:
        """Generate detailed text description of an image for story concept."""
        prompt = """Describe this image in detail as a potential story concept. 
        Focus on: characters, setting, mood, potential conflicts, and story possibilities.
        Write 2-3 paragraphs."""
        
        # Note: This requires the image to be passed properly to Gemini
        # Implementation depends on how images are handled in the API
        response = await self.model.generate_content_async([prompt, {"mime_type": "image/jpeg", "data": image_data}])
        return response.text.strip()
