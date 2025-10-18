# Gemini-Powered Collaborative Novelist's Assistant

A web application that functions as an intelligent novel-writing editor, powered by Google's Gemini AI. The application helps writers move from a basic story idea to a fully fleshed-out novel through two main phases: World-Building & Plot Scaffolding and Collaborative Chapter Drafting.

## Features

### Phase 1: World-Building & Plot Scaffolding
- **Multi-modal Input**: Accept story concepts via text, audio, or image
- **Generative Questionnaire**: AI generates 50+ comprehensive questions about your story
- **Dynamic Branching**: Automatically generates follow-up questions for new entities (characters, places, objects)
- **User Control**: Skip questions or prune entire branches deemed unimportant
- **Source of Truth**: Generates a structured knowledge base including:
  - Detailed plot outline
  - Character sheets with backgrounds, motivations, and relationships
  - Setting descriptions and world rules
  - Themes and tone

### Phase 2: Collaborative Chapter Drafting
- **Event-Based Drafting**: Provide a high-level list of events for each chapter
- **Iterative Refinement**: AI asks clarifying questions to add detail and emotion
- **Command-Based Control**:
  - `...exact.` - Use text verbatim without changes
  - `...improve.` - AI enhances prose using story context
- **Constrained Generation**: AI never advances plot beyond specified events
- **Context-Aware**: Uses vector database to maintain consistency with Source of Truth

### UI/UX
- **Three-Panel Layout**:
  - Left: Source of Truth navigator (plot, characters, settings)
  - Center: Novel text editor
  - Right: AI chat interface
- **Voice Input**: Real-time transcription using Web Speech API
- **Voice Output (TTS)**: AI responses spoken aloud using Google Cloud TTS
- **Visual Question Management**: See and manage branching questions
- **Phase Indicators**: Clear mode switching between worldbuilding and drafting

## Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **AI**: Google Gemini API (gemini-1.5-pro)
- **Vector Database**: ChromaDB (embedded mode)
- **Storage**: File-based JSON (easily upgradeable to PostgreSQL/MongoDB)

### Frontend
- **Framework**: React 18 with Vite
- **Styling**: TailwindCSS
- **State Management**: React Context + Zustand
- **Icons**: Lucide React
- **Voice Input**: Web Speech API

## Project Structure

```
novelist-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration
│   │   ├── models/              # Pydantic models
│   │   │   └── story.py
│   │   ├── services/            # Business logic
│   │   │   ├── gemini_service.py
│   │   │   ├── vector_db_service.py
│   │   │   ├── worldbuilding_service.py
│   │   │   └── drafting_service.py
│   │   ├── routers/             # API endpoints
│   │   │   ├── projects.py
│   │   │   ├── worldbuilding.py
│   │   │   └── drafting.py
│   │   └── database/            # Data persistence
│   │       └── projects.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── LeftPanel/
│   │   │   ├── CenterPanel/
│   │   │   └── RightPanel/
│   │   ├── contexts/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.11+
- Node.js 20+
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))
- (Optional) Google Cloud TTS API for voice responses ([Setup guide](TTS_SETUP.md))

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file:
```bash
cp .env.example .env
```

5. Edit `.env` and add your Gemini API key:
```
GEMINI_API_KEY=your_actual_api_key_here
GOOGLE_APPLICATION_CREDENTIALS=path/to/service-account-key.json  # Optional, for TTS
CHROMA_PERSIST_DIRECTORY=./chroma_db
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

**Note**: TTS is optional. See [TTS_SETUP.md](TTS_SETUP.md) for voice output configuration.

6. Run the backend:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at [http://localhost:8000](http://localhost:8000)
API documentation at [http://localhost:8000/docs](http://localhost:8000/docs)

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create `.env` file:
```bash
cp .env.example .env
```

4. Edit `.env` if needed (default should work):
```
VITE_API_URL=http://localhost:8000
```

5. Run the development server:
```bash
npm run dev
```

The application will be available at [http://localhost:5173](http://localhost:5173)

## Usage Guide

### Starting a New Novel

1. **Create a Project**: Click "New Project" in the header
2. **Enter Your Concept**: In the right panel, provide your initial story idea
   - Type it in text
   - Use voice input (click microphone icon)
   - Upload an image (AI will describe it)

### Phase 1: World-Building

1. **Answer Questions**: The AI will generate ~50 questions about your story
2. **Manage Branches**: When you mention new entities (characters, places), the AI creates follow-up questions
3. **Control the Process**:
   - Skip questions you don't want to answer
   - Prune entire branches for unimportant entities
4. **Generate Source of Truth**: Once satisfied, click "Generate Source of Truth"
5. **Review**: Check the left panel to see your structured story bible

### Phase 2: Chapter Drafting

1. **Create Chapter**: Provide a numbered list of events for the chapter
2. **Review Draft**: AI generates initial prose based on your events
3. **Refine Iteratively**:
   - Answer AI's clarifying questions
   - Use `...exact.` for verbatim text
   - Use `...improve.` to enhance your ideas
4. **Edit Freely**: Use the center panel editor to make manual changes
5. **Save**: Click "Save" to persist your work

## API Endpoints

### Projects
- `POST /api/projects/` - Create new project
- `GET /api/projects/` - List all projects
- `GET /api/projects/{id}` - Get project details
- `PUT /api/projects/{id}` - Update project
- `DELETE /api/projects/{id}` - Delete project

### World-Building
- `POST /api/worldbuilding/{id}/questions` - Generate questions
- `POST /api/worldbuilding/{id}/answer` - Submit answer
- `POST /api/worldbuilding/{id}/skip/{question_id}` - Skip question
- `POST /api/worldbuilding/{id}/prune` - Prune entity questions
- `POST /api/worldbuilding/{id}/generate-source-of-truth` - Generate story bible

### Drafting
- `POST /api/drafting/{id}/chapter` - Create chapter
- `POST /api/drafting/{id}/refine` - Refine chapter section
- `GET /api/drafting/{id}/chapter/{number}` - Get chapter
- `GET /api/drafting/{id}/chapters` - List all chapters

## Development

### Running Tests
```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

### Building for Production
```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Frontend
cd frontend
npm run build
npm run preview
```

## Configuration

### Backend Environment Variables
- `GEMINI_API_KEY` - Your Google Gemini API key (required)
- `GOOGLE_APPLICATION_CREDENTIALS` - Path to Google Cloud service account key for TTS (optional)
- `CHROMA_PERSIST_DIRECTORY` - Path for ChromaDB storage (default: ./chroma_db)
- `CORS_ORIGINS` - Allowed CORS origins (default: localhost:5173,localhost:3000)

### Frontend Environment Variables
- `VITE_API_URL` - Backend API URL (default: http://localhost:8000)

## Troubleshooting

### Backend Issues
- **Import errors**: Ensure virtual environment is activated
- **Gemini API errors**: Verify API key is correct and has quota
- **ChromaDB errors**: Check write permissions for persist directory

### Frontend Issues
- **API connection errors**: Verify backend is running and VITE_API_URL is correct
- **Voice input not working**: Ensure HTTPS or localhost (required for Web Speech API)
- **Build errors**: Clear node_modules and reinstall: `rm -rf node_modules && npm install`

## Future Enhancements

- [ ] PostgreSQL/MongoDB integration for production
- [ ] User authentication and multi-user support
- [ ] Export to various formats (PDF, EPUB, DOCX)
- [ ] Collaborative editing with real-time sync
- [ ] Advanced AI features (style analysis, consistency checking)
- [ ] Mobile app support
- [ ] Integration with writing tools (Scrivener, Google Docs)

## License

MIT License - See LICENSE file for details

## Contributing

Contributions are welcome! Please read CONTRIBUTING.md for guidelines.

## Support

For issues and questions:
- GitHub Issues: [Create an issue](https://github.com/yourusername/novelist-assistant/issues)
- Documentation: See `/docs` folder
- API Docs: [http://localhost:8000/docs](http://localhost:8000/docs) when running

## Acknowledgments

- Google Gemini AI for powering the intelligent features
- ChromaDB for vector storage
- FastAPI and React communities for excellent frameworks
# story
# story
