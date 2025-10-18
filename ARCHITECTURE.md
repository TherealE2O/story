# Architecture Documentation

## System Overview

The Novelist's Assistant is a full-stack web application that uses AI to help writers develop novels from concept to completion. The system is divided into two main phases: World-Building and Chapter Drafting.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend (React)                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  Left Panel  │  │ Center Panel │  │ Right Panel  │      │
│  │ (Source of   │  │  (Editor)    │  │ (AI Chat)    │      │
│  │   Truth)     │  │              │  │              │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ HTTP/REST API
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      Backend (FastAPI)                       │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                    API Routers                        │   │
│  │  /projects  /worldbuilding  /drafting                │   │
│  └──────────────────────────────────────────────────────┘   │
│                            │                                 │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                  Service Layer                        │   │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐     │   │
│  │  │  Gemini    │  │  Vector DB │  │Worldbuilding│    │   │
│  │  │  Service   │  │  Service   │  │  Service    │     │   │
│  │  └────────────┘  └────────────┘  └────────────┘     │   │
│  │  ┌────────────┐                                      │   │
│  │  │  Drafting  │                                      │   │
│  │  │  Service   │                                      │   │
│  │  └────────────┘                                      │   │
│  └──────────────────────────────────────────────────────┘   │
│                            │                                 │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                  Data Layer                           │   │
│  │  ┌────────────┐  ┌────────────┐                      │   │
│  │  │  File DB   │  │  ChromaDB  │                      │   │
│  │  │ (Projects) │  │  (Vectors) │                      │   │
│  │  └────────────┘  └────────────┘                      │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ API Calls
                            ▼
                  ┌──────────────────┐
                  │   Gemini API     │
                  │  (Google AI)     │
                  └──────────────────┘
```

## Component Details

### Frontend Architecture

#### Technology Stack
- **React 18**: UI framework
- **Vite**: Build tool and dev server
- **TailwindCSS**: Styling
- **Axios**: HTTP client
- **Zustand**: State management (via Context API)
- **Lucide React**: Icons
- **Web Speech API**: Voice input

#### Component Structure

```
src/
├── components/
│   ├── LeftPanel/
│   │   └── LeftPanel.jsx          # Source of Truth navigator
│   ├── CenterPanel/
│   │   └── CenterPanel.jsx        # Novel editor
│   └── RightPanel/
│       ├── RightPanel.jsx         # Main chat interface
│       ├── WorldBuildingChat.jsx  # Phase 1 chat logic
│       └── DraftingChat.jsx       # Phase 2 chat logic
├── contexts/
│   └── ProjectContext.jsx         # Global project state
├── hooks/
│   └── useVoiceInput.js          # Voice input hook
├── services/
│   └── api.js                    # API client
└── App.jsx                       # Main application
```

#### State Management

**ProjectContext** manages:
- Current project
- Project list
- CRUD operations
- Loading states
- Error handling

**Local Component State**:
- UI interactions
- Form inputs
- Temporary data

#### Data Flow

1. User interacts with UI
2. Component calls API service
3. API service makes HTTP request to backend
4. Response updates ProjectContext
5. Components re-render with new data

### Backend Architecture

#### Technology Stack
- **FastAPI**: Web framework
- **Pydantic**: Data validation
- **Google Generative AI**: Gemini API client
- **ChromaDB**: Vector database
- **Python 3.11+**: Runtime

#### Service Layer

##### GeminiService
Handles all AI interactions:
- `generate_initial_questions()`: Creates worldbuilding questions
- `generate_entity_questions()`: Creates follow-up questions
- `extract_entities()`: Identifies new entities in answers
- `generate_source_of_truth()`: Creates structured story bible
- `generate_chapter_draft()`: Creates initial chapter prose
- `refine_text()`: Enhances user-provided text
- `generate_clarifying_question()`: Asks for more details
- `describe_image()`: Converts images to text descriptions

##### VectorDBService
Manages semantic search and context:
- `store_source_of_truth()`: Embeds and stores story data
- `query_context()`: Retrieves relevant context
- `get_all_context()`: Fetches complete story bible
- `delete_project()`: Cleanup

##### WorldBuildingService
Orchestrates Phase 1:
- `generate_initial_questions()`: Starts Q&A session
- `process_answer()`: Analyzes answers for new entities
- `prune_entity_questions()`: Removes unwanted branches
- `generate_source_of_truth()`: Compiles final document

##### DraftingService
Orchestrates Phase 2:
- `generate_initial_draft()`: Creates chapter from events
- `refine_draft_section()`: Improves specific sections
- `generate_refinement_questions()`: Asks for details
- `_is_vague()`: Detects unclear instructions

#### Data Models

##### Core Models (Pydantic)

```python
StoryProject
├── id: str
├── title: Optional[str]
├── concept: ConceptInput
├── phase: ProjectPhase (worldbuilding | drafting)
├── questions: List[Question]
├── answers: List[Answer]
├── source_of_truth: SourceOfTruth
└── chapters: List[ChapterDraft]

SourceOfTruth
├── plot_outline: PlotOutline
├── characters: Dict[str, Character]
├── settings: Dict[str, Setting]
├── world_rules: str
└── themes: List[str]

ChapterDraft
├── chapter_number: int
├── events: List[ChapterEvent]
├── draft_text: str
├── refinements: List[RefinementCommand]
└── is_complete: bool
```

#### API Endpoints

##### Projects
- `POST /api/projects/` - Create project
- `GET /api/projects/` - List projects
- `GET /api/projects/{id}` - Get project
- `PUT /api/projects/{id}` - Update project
- `DELETE /api/projects/{id}` - Delete project
- `POST /api/projects/{id}/concept` - Set concept

##### World-Building
- `POST /api/worldbuilding/{id}/questions` - Generate questions
- `POST /api/worldbuilding/{id}/answer` - Submit answer
- `POST /api/worldbuilding/{id}/skip/{qid}` - Skip question
- `POST /api/worldbuilding/{id}/prune` - Prune entity
- `POST /api/worldbuilding/{id}/generate-source-of-truth` - Generate bible
- `GET /api/worldbuilding/{id}/questions` - Get questions

##### Drafting
- `POST /api/drafting/{id}/chapter` - Create chapter
- `POST /api/drafting/{id}/refine` - Refine section
- `GET /api/drafting/{id}/chapter/{num}` - Get chapter
- `GET /api/drafting/{id}/chapters` - List chapters
- `POST /api/drafting/{id}/chapter/{num}/complete` - Mark complete
- `POST /api/drafting/{id}/chapter/{num}/questions` - Get questions

### Data Storage

#### File-Based Storage (Current)
- **Location**: `./projects/`
- **Format**: JSON files
- **Naming**: `{project_id}.json`
- **Pros**: Simple, no setup required
- **Cons**: Not suitable for production, no concurrent access

#### Vector Database (ChromaDB)
- **Location**: `./chroma_db/`
- **Purpose**: Semantic search of story context
- **Collections**: One per project (`project_{id}`)
- **Documents**: Plot, characters, settings, world rules
- **Metadata**: Type, name for filtering

### AI Integration

#### Gemini API Usage

**Model**: `gemini-1.5-pro`

**Prompt Engineering Patterns**:

1. **Question Generation**:
   - Structured output (numbered lists)
   - Specific count requirements
   - Context-aware follow-ups

2. **Entity Extraction**:
   - JSON output format
   - Structured data (name, type)
   - Error handling for invalid JSON

3. **Source of Truth Generation**:
   - Large context window (Q&A pairs)
   - Structured JSON output
   - Nested data structures

4. **Chapter Drafting**:
   - Event-constrained generation
   - Context injection from vector DB
   - Style consistency

5. **Text Refinement**:
   - Character voice preservation
   - Tone matching
   - Detail enhancement

#### Context Management

**Vector Database Strategy**:
- Store all story elements as separate documents
- Use semantic search to find relevant context
- Inject top-k results into prompts
- Maintain consistency across chapters

**Prompt Context Structure**:
```
System Instructions
↓
Story Context (from vector DB)
↓
Current Task/Question
↓
User Input
↓
Output Format Instructions
```

## Workflow Diagrams

### Phase 1: World-Building Flow

```
User enters concept
        ↓
Generate 50+ questions
        ↓
    ┌───────────────┐
    │ Present Q     │
    └───────────────┘
            ↓
    ┌───────────────┐
    │ User answers  │
    └───────────────┘
            ↓
    Extract entities
            ↓
    New entities? ──Yes──→ Generate entity questions
            │                      ↓
            No                Add to queue
            ↓                      ↓
    More questions? ──Yes──→ Next question
            │
            No
            ↓
    Generate Source of Truth
            ↓
    Store in Vector DB
            ↓
    Switch to Drafting Phase
```

### Phase 2: Chapter Drafting Flow

```
User provides event list
        ↓
Query vector DB for context
        ↓
Generate initial draft
        ↓
    ┌───────────────┐
    │ Present draft │
    └───────────────┘
            ↓
    ┌───────────────┐
    │ Ask questions │
    └───────────────┘
            ↓
    User responds with command
            ↓
    Parse command (exact/improve)
            ↓
    ┌─────────────────────┐
    │ exact? → Use as-is  │
    │ improve? → Check    │
    │   vague? → Clarify  │
    │   clear? → Enhance  │
    └─────────────────────┘
            ↓
    Update draft
            ↓
    More refinements? ──Yes──→ Ask questions
            │
            No
            ↓
    Mark chapter complete
```

## Security Considerations

### Current Implementation
- No authentication (single-user)
- API key stored in environment variables
- CORS configured for localhost only
- No rate limiting

### Production Recommendations
- Add user authentication (JWT)
- Implement API rate limiting
- Use secrets management (AWS Secrets Manager, etc.)
- Add input validation and sanitization
- Implement HTTPS
- Add request logging and monitoring
- Database encryption at rest

## Performance Considerations

### Current Bottlenecks
1. **Gemini API calls**: 2-5 seconds per request
2. **Vector DB queries**: <100ms
3. **File I/O**: <10ms

### Optimization Strategies
1. **Caching**: Cache frequently accessed data
2. **Async operations**: Already using async/await
3. **Batch processing**: Combine multiple API calls
4. **Streaming**: Stream AI responses for better UX
5. **Database**: Migrate to PostgreSQL for production

## Scalability

### Current Limitations
- Single-user file-based storage
- No horizontal scaling
- No load balancing

### Scaling Path
1. **Database**: PostgreSQL with connection pooling
2. **Caching**: Redis for session data
3. **Queue**: Celery for background tasks
4. **Load Balancer**: Nginx for multiple backend instances
5. **CDN**: CloudFront for static assets
6. **Monitoring**: Prometheus + Grafana

## Testing Strategy

### Unit Tests
- Service layer logic
- Data model validation
- Utility functions

### Integration Tests
- API endpoints
- Database operations
- External API calls (mocked)

### E2E Tests
- Complete workflows
- User interactions
- Cross-component communication

## Deployment

### Development
```bash
./start.sh
```

### Docker Compose
```bash
docker-compose up
```

### Production (Example)
- **Frontend**: Vercel/Netlify
- **Backend**: AWS ECS/Fargate
- **Database**: AWS RDS (PostgreSQL)
- **Vector DB**: Pinecone (managed)
- **Secrets**: AWS Secrets Manager

## Monitoring and Logging

### Recommended Tools
- **Application**: Sentry for error tracking
- **Logs**: ELK stack or CloudWatch
- **Metrics**: Prometheus + Grafana
- **Uptime**: UptimeRobot or Pingdom

### Key Metrics
- API response times
- Gemini API usage and costs
- Error rates
- User session duration
- Chapter completion rates

## Future Enhancements

### Short-term
- [ ] Real-time collaboration
- [ ] Export to PDF/EPUB/DOCX
- [ ] Advanced text editor (rich text)
- [ ] Undo/redo functionality
- [ ] Auto-save

### Medium-term
- [ ] Multi-user support
- [ ] Project sharing
- [ ] Version control for chapters
- [ ] Style analysis
- [ ] Consistency checking

### Long-term
- [ ] Mobile apps
- [ ] Offline mode
- [ ] Integration with writing tools
- [ ] Advanced AI features (plot suggestions, character development)
- [ ] Community features (sharing, feedback)
