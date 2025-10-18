# System Diagrams

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                           USER BROWSER                               │
│                                                                       │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │                    React Frontend (Port 5173)                  │  │
│  │                                                                 │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐           │  │
│  │  │ Left Panel  │  │Center Panel │  │Right Panel  │           │  │
│  │  │             │  │             │  │             │           │  │
│  │  │ Source of   │  │   Novel     │  │  AI Chat    │           │  │
│  │  │   Truth     │  │   Editor    │  │ Interface   │           │  │
│  │  │             │  │             │  │             │           │  │
│  │  │ - Plot      │  │ - Chapters  │  │ - Voice In  │           │  │
│  │  │ - Characters│  │ - Text Edit │  │ - Commands  │           │  │
│  │  │ - Settings  │  │ - Word Count│  │ - History   │           │  │
│  │  │ - World     │  │             │  │             │           │  │
│  │  └─────────────┘  └─────────────┘  └─────────────┘           │  │
│  │                                                                 │  │
│  │  ┌─────────────────────────────────────────────────────────┐  │  │
│  │  │              ProjectContext (State)                      │  │  │
│  │  │  - Current Project                                       │  │  │
│  │  │  - Project List                                          │  │  │
│  │  │  - CRUD Operations                                       │  │  │
│  │  └─────────────────────────────────────────────────────────┘  │  │
│  │                                                                 │  │
│  │  ┌─────────────────────────────────────────────────────────┐  │  │
│  │  │              API Client (Axios)                          │  │  │
│  │  │  - projectsApi                                           │  │  │
│  │  │  - worldbuildingApi                                      │  │  │
│  │  │  - draftingApi                                           │  │  │
│  │  └─────────────────────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ HTTP/REST
                                    │ (JSON)
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    FastAPI Backend (Port 8000)                       │
│                                                                       │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │                      API Routers                               │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │  │
│  │  │   Projects   │  │Worldbuilding │  │   Drafting   │        │  │
│  │  │   Router     │  │   Router     │  │   Router     │        │  │
│  │  │              │  │              │  │              │        │  │
│  │  │ - CRUD       │  │ - Questions  │  │ - Chapters   │        │  │
│  │  │ - Concept    │  │ - Answers    │  │ - Refine     │        │  │
│  │  │              │  │ - Prune      │  │ - Complete   │        │  │
│  │  └──────────────┘  └──────────────┘  └──────────────┘        │  │
│  └───────────────────────────────────────────────────────────────┘  │
│                                    │                                 │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │                      Service Layer                             │  │
│  │                                                                 │  │
│  │  ┌──────────────────────────────────────────────────────────┐ │  │
│  │  │              GeminiService                                │ │  │
│  │  │  - generate_initial_questions()                          │ │  │
│  │  │  - generate_entity_questions()                           │ │  │
│  │  │  - extract_entities()                                    │ │  │
│  │  │  - generate_source_of_truth()                            │ │  │
│  │  │  - generate_chapter_draft()                              │ │  │
│  │  │  - refine_text()                                         │ │  │
│  │  │  - generate_clarifying_question()                        │ │  │
│  │  └──────────────────────────────────────────────────────────┘ │  │
│  │                                                                 │  │
│  │  ┌──────────────────────────────────────────────────────────┐ │  │
│  │  │              VectorDBService                              │ │  │
│  │  │  - store_source_of_truth()                               │ │  │
│  │  │  - query_context()                                       │ │  │
│  │  │  - get_all_context()                                     │ │  │
│  │  └──────────────────────────────────────────────────────────┘ │  │
│  │                                                                 │  │
│  │  ┌──────────────────────────────────────────────────────────┐ │  │
│  │  │           WorldBuildingService                            │ │  │
│  │  │  - generate_initial_questions()                          │ │  │
│  │  │  - process_answer()                                      │ │  │
│  │  │  - prune_entity_questions()                              │ │  │
│  │  │  - generate_source_of_truth()                            │ │  │
│  │  └──────────────────────────────────────────────────────────┘ │  │
│  │                                                                 │  │
│  │  ┌──────────────────────────────────────────────────────────┐ │  │
│  │  │              DraftingService                              │ │  │
│  │  │  - generate_initial_draft()                              │ │  │
│  │  │  - refine_draft_section()                                │ │  │
│  │  │  - generate_refinement_questions()                       │ │  │
│  │  └──────────────────────────────────────────────────────────┘ │  │
│  └───────────────────────────────────────────────────────────────┘  │
│                                    │                                 │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │                      Data Layer                                │  │
│  │  ┌──────────────┐              ┌──────────────┐               │  │
│  │  │  File-based  │              │   ChromaDB   │               │  │
│  │  │   Storage    │              │   (Vector)   │               │  │
│  │  │              │              │              │               │  │
│  │  │ - Projects   │              │ - Embeddings │               │  │
│  │  │ - JSON files │              │ - Semantic   │               │  │
│  │  │              │              │   Search     │               │  │
│  │  └──────────────┘              └──────────────┘               │  │
│  └───────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ API Calls
                                    ▼
                          ┌──────────────────┐
                          │   Gemini API     │
                          │  (Google AI)     │
                          │                  │
                          │ - gemini-1.5-pro │
                          └──────────────────┘
```

## Phase 1: World-Building Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    PHASE 1: WORLD-BUILDING                       │
└─────────────────────────────────────────────────────────────────┘

    ┌──────────────────┐
    │ User enters      │
    │ story concept    │
    └────────┬─────────┘
             │
             ▼
    ┌──────────────────┐
    │ Gemini generates │
    │ 50+ questions    │
    └────────┬─────────┘
             │
             ▼
    ┌──────────────────────────────────────────┐
    │         Question Loop                     │
    │                                           │
    │  ┌────────────────────────────────────┐  │
    │  │ 1. Present question to user        │  │
    │  └────────────┬───────────────────────┘  │
    │               │                           │
    │               ▼                           │
    │  ┌────────────────────────────────────┐  │
    │  │ 2. User responds                   │  │
    │  │    - Answer                        │  │
    │  │    - Skip                          │  │
    │  │    - Prune entity                  │  │
    │  └────────────┬───────────────────────┘  │
    │               │                           │
    │               ▼                           │
    │  ┌────────────────────────────────────┐  │
    │  │ 3. Extract entities from answer    │  │
    │  │    - Characters                    │  │
    │  │    - Places                        │  │
    │  │    - Objects                       │  │
    │  └────────────┬───────────────────────┘  │
    │               │                           │
    │               ▼                           │
    │  ┌────────────────────────────────────┐  │
    │  │ 4. Generate entity questions       │  │
    │  │    (if new entities found)         │  │
    │  └────────────┬───────────────────────┘  │
    │               │                           │
    │               ▼                           │
    │  ┌────────────────────────────────────┐  │
    │  │ 5. Add to question queue           │  │
    │  └────────────┬───────────────────────┘  │
    │               │                           │
    │               ▼                           │
    │  ┌────────────────────────────────────┐  │
    │  │ More questions?                    │  │
    │  │  Yes → Loop back to step 1         │  │
    │  │  No  → Continue                    │  │
    │  └────────────┬───────────────────────┘  │
    └───────────────┼───────────────────────────┘
                    │
                    ▼
    ┌──────────────────────────────────────┐
    │ Generate Source of Truth             │
    │                                      │
    │ ┌──────────────────────────────────┐│
    │ │ Plot Outline                     ││
    │ │  - Summary                       ││
    │ │  - Major events                  ││
    │ │  - Story arcs                    ││
    │ └──────────────────────────────────┘│
    │                                      │
    │ ┌──────────────────────────────────┐│
    │ │ Character Sheets                 ││
    │ │  - Background                    ││
    │ │  - Motivations                   ││
    │ │  - Relationships                 ││
    │ │  - Physical description          ││
    │ │  - Personality                   ││
    │ └──────────────────────────────────┘│
    │                                      │
    │ ┌──────────────────────────────────┐│
    │ │ Settings                         ││
    │ │  - Description                   ││
    │ │  - Atmosphere                    ││
    │ │  - Rules                         ││
    │ └──────────────────────────────────┘│
    │                                      │
    │ ┌──────────────────────────────────┐│
    │ │ World Rules & Themes             ││
    │ └──────────────────────────────────┘│
    └────────────┬─────────────────────────┘
                 │
                 ▼
    ┌──────────────────────────────────────┐
    │ Store in Vector Database             │
    │ (for semantic search)                │
    └────────────┬─────────────────────────┘
                 │
                 ▼
    ┌──────────────────────────────────────┐
    │ Switch to Phase 2: Drafting          │
    └──────────────────────────────────────┘
```

## Phase 2: Chapter Drafting Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    PHASE 2: CHAPTER DRAFTING                     │
└─────────────────────────────────────────────────────────────────┘

    ┌──────────────────────────────────────┐
    │ User provides chapter events         │
    │                                      │
    │ Example:                             │
    │ 1. Chris wakes up                    │
    │ 2. Gets dressed                      │
    │ 3. Talks with mom                    │
    │ 4. Leaves for school                 │
    └────────────┬─────────────────────────┘
                 │
                 ▼
    ┌──────────────────────────────────────┐
    │ Query Vector DB for context          │
    │ - Relevant characters                │
    │ - Settings                           │
    │ - Plot points                        │
    └────────────┬─────────────────────────┘
                 │
                 ▼
    ┌──────────────────────────────────────┐
    │ Gemini generates initial draft       │
    │ - Follows event order                │
    │ - Uses story context                 │
    │ - Maintains character voice          │
    └────────────┬─────────────────────────┘
                 │
                 ▼
    ┌──────────────────────────────────────────────────────┐
    │              Refinement Loop                          │
    │                                                       │
    │  ┌────────────────────────────────────────────────┐  │
    │  │ 1. AI asks clarifying questions                │  │
    │  │    - How did Chris feel?                       │  │
    │  │    - What did mom say?                         │  │
    │  │    - What was the weather like?                │  │
    │  └────────────┬───────────────────────────────────┘  │
    │               │                                       │
    │               ▼                                       │
    │  ┌────────────────────────────────────────────────┐  │
    │  │ 2. User responds with command                  │  │
    │  │                                                │  │
    │  │    Option A: "He felt tired. exact."          │  │
    │  │    → Use text verbatim                        │  │
    │  │                                                │  │
    │  │    Option B: "He felt tired. improve."        │  │
    │  │    → AI enhances the text                     │  │
    │  │                                                │  │
    │  │    Option C: "They talked. improve."          │  │
    │  │    → Too vague, ask for clarification         │  │
    │  └────────────┬───────────────────────────────────┘  │
    │               │                                       │
    │               ▼                                       │
    │  ┌────────────────────────────────────────────────┐  │
    │  │ 3. Process command                             │  │
    │  │                                                │  │
    │  │  ┌──────────────────────────────────────────┐ │  │
    │  │  │ If "exact":                              │ │  │
    │  │  │   → Insert text as-is                    │ │  │
    │  │  └──────────────────────────────────────────┘ │  │
    │  │                                                │  │
    │  │  ┌──────────────────────────────────────────┐ │  │
    │  │  │ If "improve" and clear:                  │ │  │
    │  │  │   → Query context                        │ │  │
    │  │  │   → Generate enhanced prose              │ │  │
    │  │  │   → Maintain character voice             │ │  │
    │  │  └──────────────────────────────────────────┘ │  │
    │  │                                                │  │
    │  │  ┌──────────────────────────────────────────┐ │  │
    │  │  │ If "improve" and vague:                  │ │  │
    │  │  │   → Generate clarifying question         │ │  │
    │  │  │   → Wait for user response               │ │  │
    │  │  └──────────────────────────────────────────┘ │  │
    │  └────────────┬───────────────────────────────────┘  │
    │               │                                       │
    │               ▼                                       │
    │  ┌────────────────────────────────────────────────┐  │
    │  │ 4. Update draft in editor                      │  │
    │  └────────────┬───────────────────────────────────┘  │
    │               │                                       │
    │               ▼                                       │
    │  ┌────────────────────────────────────────────────┐  │
    │  │ 5. More refinements needed?                    │  │
    │  │    Yes → Loop back to step 1                   │  │
    │  │    No  → Continue                              │  │
    │  └────────────┬───────────────────────────────────┘  │
    └───────────────┼───────────────────────────────────────┘
                    │
                    ▼
    ┌──────────────────────────────────────┐
    │ User manually edits in center panel  │
    └────────────┬─────────────────────────┘
                 │
                 ▼
    ┌──────────────────────────────────────┐
    │ Save chapter                         │
    └────────────┬─────────────────────────┘
                 │
                 ▼
    ┌──────────────────────────────────────┐
    │ Mark chapter as complete             │
    └────────────┬─────────────────────────┘
                 │
                 ▼
    ┌──────────────────────────────────────┐
    │ Move to next chapter                 │
    └──────────────────────────────────────┘
```

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         DATA FLOW                                │
└─────────────────────────────────────────────────────────────────┘

User Input
    │
    ▼
┌─────────────────┐
│  React UI       │
│  Components     │
└────────┬────────┘
         │
         │ (1) User action
         │
         ▼
┌─────────────────┐
│ ProjectContext  │
│ (State Mgmt)    │
└────────┬────────┘
         │
         │ (2) API call
         │
         ▼
┌─────────────────┐
│  API Client     │
│  (Axios)        │
└────────┬────────┘
         │
         │ (3) HTTP request
         │
         ▼
┌─────────────────┐
│  FastAPI        │
│  Router         │
└────────┬────────┘
         │
         │ (4) Route to service
         │
         ▼
┌─────────────────┐
│  Service Layer  │
│  (Business      │
│   Logic)        │
└────────┬────────┘
         │
         │ (5) Process request
         │
         ├─────────────────┬─────────────────┐
         │                 │                 │
         ▼                 ▼                 ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  Gemini API  │  │  Vector DB   │  │  File Store  │
│              │  │  (ChromaDB)  │  │  (JSON)      │
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                 │                 │
       │ (6) AI response │ (6) Context     │ (6) Data
       │                 │                 │
       └─────────────────┴─────────────────┘
                         │
                         │ (7) Combine results
                         │
                         ▼
                ┌─────────────────┐
                │  Service Layer  │
                │  (Response)     │
                └────────┬────────┘
                         │
                         │ (8) Return data
                         │
                         ▼
                ┌─────────────────┐
                │  FastAPI        │
                │  Router         │
                └────────┬────────┘
                         │
                         │ (9) HTTP response
                         │
                         ▼
                ┌─────────────────┐
                │  API Client     │
                └────────┬────────┘
                         │
                         │ (10) Update state
                         │
                         ▼
                ┌─────────────────┐
                │ ProjectContext  │
                └────────┬────────┘
                         │
                         │ (11) Re-render
                         │
                         ▼
                ┌─────────────────┐
                │  React UI       │
                │  Components     │
                └─────────────────┘
                         │
                         ▼
                    User sees result
```

## Component Interaction Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    COMPONENT INTERACTIONS                        │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                          App.jsx                                 │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                   ProjectProvider                          │  │
│  │  (Wraps entire app with project state)                    │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │              │  │              │  │              │          │
│  │  LeftPanel   │  │ CenterPanel  │  │ RightPanel   │          │
│  │              │  │              │  │              │          │
│  │  ┌────────┐  │  │  ┌────────┐  │  │  ┌────────┐  │          │
│  │  │ Reads  │  │  │  │ Reads  │  │  │  │ Reads  │  │          │
│  │  │ Source │  │  │  │Chapters│  │  │  │Project │  │          │
│  │  │   of   │  │  │  │        │  │  │  │ Phase  │  │          │
│  │  │ Truth  │  │  │  │ Writes │  │  │  │        │  │          │
│  │  └────┬───┘  │  │  │ Draft  │  │  │  │ Sends  │  │          │
│  │       │      │  │  └────┬───┘  │  │  │Messages│  │          │
│  │       │      │  │       │      │  │  └────┬───┘  │          │
│  └───────┼──────┘  └───────┼──────┘  └───────┼──────┘          │
│          │                 │                 │                  │
│          └─────────────────┼─────────────────┘                  │
│                            │                                    │
│                            ▼                                    │
│                   ┌─────────────────┐                           │
│                   │ ProjectContext  │                           │
│                   │                 │                           │
│                   │ - currentProject│                           │
│                   │ - projects[]    │                           │
│                   │ - loading       │                           │
│                   │ - error         │                           │
│                   │                 │                           │
│                   │ Methods:        │                           │
│                   │ - createProject │                           │
│                   │ - loadProject   │                           │
│                   │ - updateProject │                           │
│                   │ - deleteProject │                           │
│                   └────────┬────────┘                           │
│                            │                                    │
└────────────────────────────┼────────────────────────────────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │   API Client    │
                    │                 │
                    │ - projectsApi   │
                    │ - worldbuilding │
                    │ - draftingApi   │
                    └─────────────────┘
```

## State Management Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                      STATE MANAGEMENT                            │
└─────────────────────────────────────────────────────────────────┘

Global State (ProjectContext)
┌─────────────────────────────────────┐
│ currentProject: {                   │
│   id: string                        │
│   title: string                     │
│   phase: "worldbuilding"|"drafting" │
│   concept: {...}                    │
│   questions: [...]                  │
│   answers: [...]                    │
│   source_of_truth: {...}            │
│   chapters: [...]                   │
│ }                                   │
│                                     │
│ projects: [...]                     │
│ loading: boolean                    │
│ error: string | null                │
└─────────────────────────────────────┘
         │
         │ Consumed by
         │
         ├──────────────────┬──────────────────┐
         │                  │                  │
         ▼                  ▼                  ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│  LeftPanel   │   │ CenterPanel  │   │ RightPanel   │
│              │   │              │   │              │
│ Local State: │   │ Local State: │   │ Local State: │
│ - activeTab  │   │ - content    │   │ - message    │
│              │   │ - selected   │   │ - messages[] │
│              │   │   Chapter    │   │ - loading    │
└──────────────┘   └──────────────┘   └──────────────┘
```

## TTS (Text-to-Speech) Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    TTS INTEGRATION FLOW                          │
└─────────────────────────────────────────────────────────────────┘

User sends message
        │
        ▼
┌─────────────────────────────────────┐
│  Frontend (RightPanel)              │
│  - User types or speaks message     │
│  - Clicks send                      │
└────────────┬────────────────────────┘
             │
             │ HTTP POST
             │ {question_id, answer_text}
             ▼
┌─────────────────────────────────────┐
│  Backend API Router                 │
│  - Receives request                 │
│  - Processes answer                 │
└────────────┬────────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│  Service Layer                      │
│  - Generate text response           │
│  - Check if TTS enabled             │
└────────────┬────────────────────────┘
             │
             │ If TTS enabled
             ▼
┌─────────────────────────────────────┐
│  GeminiService.text_to_speech()     │
│  - Prepare text                     │
│  - Call Google Cloud TTS API        │
└────────────┬────────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│  Google Cloud TTS API               │
│  - Synthesize speech                │
│  - Return audio bytes (MP3)         │
└────────────┬────────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│  GeminiService                      │
│  - Encode audio to base64           │
│  - Return encoded string            │
└────────────┬────────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│  API Router                         │
│  - Create AIResponse                │
│  - {text, audio, ...}               │
└────────────┬────────────────────────┘
             │
             │ HTTP Response
             │ JSON with base64 audio
             ▼
┌─────────────────────────────────────┐
│  Frontend API Client                │
│  - Receives response                │
│  - Extracts text and audio          │
└────────────┬────────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│  RightPanel Component               │
│  - addMessage(role, text, audio)    │
│  - Display text in chat             │
└────────────┬────────────────────────┘
             │
             │ If audio present
             ▼
┌─────────────────────────────────────┐
│  useAudioPlayback Hook              │
│  - Convert base64 to Blob           │
│  - Create Audio object              │
│  - Play audio                       │
└────────────┬────────────────────────┘
             │
             ▼
        User hears AI response


TTS Toggle Flow
────────────────

User clicks speaker icon
        │
        ▼
┌─────────────────────────────────────┐
│  RightPanel.handleToggleTTS()       │
└────────────┬────────────────────────┘
             │
             │ POST /api/projects/{id}/tts/toggle
             ▼
┌─────────────────────────────────────┐
│  Backend API                        │
│  - Toggle project.tts_enabled       │
│  - Save project                     │
└────────────┬────────────────────────┘
             │
             │ Return updated project
             ▼
┌─────────────────────────────────────┐
│  Frontend                           │
│  - Update UI (icon color)           │
│  - Future messages respect setting  │
└─────────────────────────────────────┘


Audio Replay Flow
─────────────────

User clicks replay icon on message
        │
        ▼
┌─────────────────────────────────────┐
│  Message Component                  │
│  - onClick={() => playAudio(audio)} │
└────────────┬────────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│  useAudioPlayback.playAudio()       │
│  - Stop current audio (if any)      │
│  - Convert base64 to Blob           │
│  - Create new Audio object          │
│  - Play audio                       │
└─────────────────────────────────────┘
             │
             ▼
        User hears message again
```

## TTS Component Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    TTS COMPONENTS                                │
└─────────────────────────────────────────────────────────────────┘

Backend Components
──────────────────

┌──────────────────────────────────────┐
│  GeminiService                       │
│  ┌────────────────────────────────┐ │
│  │ text_to_speech()               │ │
│  │  - Input: text, language       │ │
│  │  - Output: base64 audio        │ │
│  │  - Uses: Google Cloud TTS      │ │
│  └────────────────────────────────┘ │
│  ┌────────────────────────────────┐ │
│  │ _init_tts()                    │ │
│  │  - Lazy initialization         │ │
│  │  - Error handling              │ │
│  └────────────────────────────────┘ │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│  AIResponse Model                    │
│  ┌────────────────────────────────┐ │
│  │ text: str                      │ │
│  │ audio: Optional[str]           │ │
│  │ needs_clarification: bool      │ │
│  │ question: Optional[str]        │ │
│  └────────────────────────────────┘ │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│  StoryProject Model                  │
│  ┌────────────────────────────────┐ │
│  │ tts_enabled: bool = True       │ │
│  │ (per-project setting)          │ │
│  └────────────────────────────────┘ │
└──────────────────────────────────────┘


Frontend Components
───────────────────

┌──────────────────────────────────────┐
│  useAudioPlayback Hook               │
│  ┌────────────────────────────────┐ │
│  │ State:                         │ │
│  │  - isPlaying                   │ │
│  │  - error                       │ │
│  │  - audioRef                    │ │
│  └────────────────────────────────┘ │
│  ┌────────────────────────────────┐ │
│  │ Methods:                       │ │
│  │  - playAudio(base64)           │ │
│  │  - stopAudio()                 │ │
│  └────────────────────────────────┘ │
│  ┌────────────────────────────────┐ │
│  │ Helpers:                       │ │
│  │  - base64ToBlob()              │ │
│  │  - URL.createObjectURL()       │ │
│  └────────────────────────────────┘ │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│  RightPanel Component                │
│  ┌────────────────────────────────┐ │
│  │ UI Elements:                   │ │
│  │  - TTS toggle button           │ │
│  │  - Speaker icons               │ │
│  │  - Message audio controls      │ │
│  └────────────────────────────────┘ │
│  ┌────────────────────────────────┐ │
│  │ Functions:                     │ │
│  │  - handleToggleTTS()           │ │
│  │  - addMessage(role, text, aud) │ │
│  └────────────────────────────────┘ │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│  Chat Components                     │
│  ┌────────────────────────────────┐ │
│  │ WorldBuildingChat              │ │
│  │  - Handles audio in Q&A        │ │
│  └────────────────────────────────┘ │
│  ┌────────────────────────────────┐ │
│  │ DraftingChat                   │ │
│  │  - Handles audio in refinement │ │
│  └────────────────────────────────┘ │
└──────────────────────────────────────┘
```

This completes the comprehensive diagram documentation for the Novelist's Assistant system, including the new TTS feature!
