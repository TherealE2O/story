import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Optional
from app.config import settings
import json


class VectorDBService:
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=settings.chroma_persist_directory,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        
    def get_or_create_collection(self, project_id: str):
        """Get or create a collection for a story project."""
        return self.client.get_or_create_collection(
            name=f"project_{project_id}",
            metadata={"hnsw:space": "cosine"}
        )
    
    async def store_source_of_truth(self, project_id: str, source_of_truth: Dict):
        """Store the Source of Truth in vector database for semantic search."""
        collection = self.get_or_create_collection(project_id)
        
        documents = []
        metadatas = []
        ids = []
        
        # Store plot outline
        if "plot_outline" in source_of_truth:
            plot = source_of_truth["plot_outline"]
            documents.append(json.dumps(plot))
            metadatas.append({"type": "plot", "name": "main_plot"})
            ids.append(f"{project_id}_plot")
        
        # Store characters
        if "characters" in source_of_truth:
            for char_name, char_data in source_of_truth["characters"].items():
                documents.append(json.dumps(char_data))
                metadatas.append({"type": "character", "name": char_name})
                ids.append(f"{project_id}_char_{char_name}")
        
        # Store settings
        if "settings" in source_of_truth:
            for setting_name, setting_data in source_of_truth["settings"].items():
                documents.append(json.dumps(setting_data))
                metadatas.append({"type": "setting", "name": setting_name})
                ids.append(f"{project_id}_setting_{setting_name}")
        
        # Store world rules
        if "world_rules" in source_of_truth and source_of_truth["world_rules"]:
            documents.append(source_of_truth["world_rules"])
            metadatas.append({"type": "world_rules", "name": "rules"})
            ids.append(f"{project_id}_rules")
        
        if documents:
            collection.upsert(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
    
    async def query_context(self, project_id: str, query: str, n_results: int = 5) -> List[Dict]:
        """Query the vector database for relevant context."""
        collection = self.get_or_create_collection(project_id)
        
        results = collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        context_items = []
        if results and results['documents']:
            for i, doc in enumerate(results['documents'][0]):
                context_items.append({
                    "content": doc,
                    "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                    "distance": results['distances'][0][i] if results['distances'] else 0
                })
        
        return context_items
    
    async def get_all_context(self, project_id: str) -> Dict:
        """Retrieve all stored context for a project."""
        collection = self.get_or_create_collection(project_id)
        
        results = collection.get()
        
        context = {
            "plot": None,
            "characters": {},
            "settings": {},
            "world_rules": None
        }
        
        if results and results['documents']:
            for i, doc in enumerate(results['documents']):
                metadata = results['metadatas'][i] if results['metadatas'] else {}
                doc_type = metadata.get('type')
                name = metadata.get('name')
                
                if doc_type == 'plot':
                    context['plot'] = json.loads(doc)
                elif doc_type == 'character':
                    context['characters'][name] = json.loads(doc)
                elif doc_type == 'setting':
                    context['settings'][name] = json.loads(doc)
                elif doc_type == 'world_rules':
                    context['world_rules'] = doc
        
        return context
    
    def delete_project(self, project_id: str):
        """Delete a project's collection."""
        try:
            self.client.delete_collection(name=f"project_{project_id}")
        except:
            pass
