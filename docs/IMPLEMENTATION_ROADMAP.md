For VisualMind, I recommend breaking the development into **10 implementation phases**, with clearly defined tasks, dependencies, deliverables, testing requirements and approval checkpoints.

The important thing is that Codex should know exactly:

- What to build in each phase.
- Which files and modules are involved.
- What functionality must work.
- What tests must pass.
- When a phase is considered complete.
- What it must not implement prematurely.

I would also change one thing in our development strategy: don't treat the animation engine as an ordinary UI feature. It is the core intellectual property of this application, so it deserves its own properly designed and tested phase.

# **VisualMind — Complete development roadmap**

# **10 development phases**

Recommended implementation sequence

## **01**

**Project foundation**

Repository, configuration, backend, frontend, database

## **02**

**UI/UX foundation**

Landing page, input experience, design system

## **03**

**Core backend and lesson management**

APIs, database models, lesson lifecycle

## **04**

**AI understanding and explanation engine**

Input analysis and structured explanations

## **05**

**Animation and visualization engine**

Scene contracts, renderers and playback

## **06**

**Complete learning workspace**

Chapters, synchronized explanations and interactions

## **07**

**Follow-up AI and personalized learning**

Conversation context, simplified explanations and quizzes

## **08**

**Authentication, files and security**

Identity, uploads, authorization and protection

## **09**

**Testing, performance and reliability**

Integration, security, optimization and recovery

## **10**

**Deployment and production release**

Docker, CI/CD, monitoring and release

The phases are ordered so that each builds on the previous one. We should not start the next phase until the current phase meets its acceptance criteria.

# **1. Detailed implementation plan for every phase**

# VISUALMIND — COMPLETE IMPLEMENTATION ROADMAP

## Detailed Phase-by-Phase Development Specification

**Product:** VisualMind\
**Architecture:** Modular Monolith\
**Frontend:** Next.js, React, TypeScript, Tailwind CSS, shadcn/ui\
**Backend:** Python, FastAPI, Pydantic, SQLAlchemy\
**Database:** PostgreSQL\
**AI:** LLM Provider Abstraction\
**Animation:** Motion, SVG and reusable React renderers\
**Infrastructure:** Docker

---

# GLOBAL RULES FOR ALL PHASES

These rules apply to every phase.

1. Read the root AGENTS.md before making changes.
2. Read the relevant SRS and architecture documentation.
3. Inspect the existing implementation before modifying it.
4. Never rewrite working code unnecessarily.
5. Never create unnecessary classes, services or abstractions.
6. Never introduce dependencies without justification.
7. Implement only the scope of the current phase.
8. Do not silently modify unrelated modules.
9. Write tests for the functionality being implemented.
10. Run relevant tests before declaring a phase complete.
11. Update documentation when architecture or API contracts change.
12. Explain important implementation decisions.
13. Wait for user approval before starting the next major phase.

For each phase, follow:

UNDERSTAND → INSPECT → PLAN → IMPLEMENT → TEST → REVIEW → REPORT → APPROVAL.

A phase is complete only when its acceptance criteria are satisfied.

Do not mark a phase complete merely because its code has been generated.

---

# PHASE 1 — PROJECT FOUNDATION

## Objective

Establish a clean, working frontend and backend foundation with database connectivity and a maintainable project structure.

Do not implement AI functionality in this phase.

## Step 1.1 — Repository Inspection

Inspect:

- Existing files and folders.
- Existing frontend and backend.
- Existing dependencies.
- Environment configuration.
- Git status and existing modifications.
- Existing documentation.
- Existing Docker configuration, if any.

Do not overwrite existing project files.

Identify whether this is a new project or an existing project.

## Step 1.2 — Finalize Project Structure

Establish separate frontend and backend applications.

Frontend:

frontend/\
src/\
app/\
components/\
features/\
services/\
hooks/\
types/\
lib/\
styles/\
public/\
tests/

Backend:

backend/\
app/\
api/\
v1/\
core/\
schemas/\
models/\
services/\
repositories/\
db/\
utils/\
tests/\
alembic/

Create folders only when they are needed.

Do not generate empty placeholder files.

## Step 1.3 — Frontend Initialization

Configure:

- Next.js.
- React.
- TypeScript strict mode.
- Tailwind CSS.
- shadcn/ui.
- ESLint.
- Formatting conventions.
- Environment configuration.

Verify the frontend starts successfully.

## Step 1.4 — Backend Initialization

Configure:

- Python environment.
- FastAPI.
- Pydantic.
- SQLAlchemy.
- Database driver.
- Alembic.
- Environment-based settings.
- Centralized logging.
- Global exception handling.

Create a basic application entry point.

## Step 1.5 — Database Setup

Configure PostgreSQL connectivity.

Create the database session management layer.

Configure Alembic migrations.

Do not introduce unnecessary database tables yet.

## Step 1.6 — Health Check

Implement:

GET /health

The endpoint should return application health information.

If appropriate, separately verify database connectivity.

## Step 1.7 — Local Development

Configure the development environment.

Provide:

- Frontend startup instructions.
- Backend startup instructions.
- Database startup instructions.
- Environment variable examples.
- Docker Compose for local infrastructure where useful.

## Testing

- Frontend startup test.
- Backend startup test.
- Health endpoint test.
- Database connectivity test.
- Configuration validation test.

## Deliverables

- Working frontend.
- Working backend.
- PostgreSQL connection.
- Migration configuration.
- Health endpoint.
- Development documentation.
- Initial tests.

## Acceptance Criteria

1. Frontend starts successfully.
2. Backend starts successfully.
3. Backend health endpoint responds.
4. Database connection works.
5. Environment configuration is valid.
6. No secrets are committed.
7. Basic tests pass.
8. Existing functionality remains intact.

Do not proceed until Phase 1 is approved.

---

# PHASE 2 — UI/UX FOUNDATION

## Objective

Build the complete visual foundation of VisualMind.

The interface should be premium, minimal, intuitive and focused on learning.

Do not integrate AI generation yet.

Use realistic static mock data only where needed to demonstrate the UI.

## Step 2.1 — Design System

Establish:

- Typography.
- Color palette.
- Spacing system.
- Border radius.
- Shadows.
- Responsive breakpoints.
- Button styles.
- Input styles.
- Dialog styles.
- Loading states.
- Empty states.
- Error states.

Use a consistent design language.

Avoid unnecessary visual decorations.

## Step 2.2 — Landing Page

Implement:

- Application branding.
- Main navigation.
- Hero section.
- Main input area.
- Example prompts.
- Learning-level selector.
- Primary Explain action.
- Footer if necessary.

Main heading:

"Understand Anything. Visually."

Supporting text:

"Turn complex ideas into simple, interactive visual explanations."

The input area should be the main focus.

## Step 2.3 — Input Component

Build a reusable input component.

Support the UI for:

- Text.
- Questions.
- Code snippets.
- File attachment.
- Clear input.
- Submit action.

At this stage, actual file processing is not required.

The component should be designed so file handling can be integrated later.

## Step 2.4 — Learning Preferences

Add optional controls:

- Beginner.
- Intermediate.
- Advanced.

Default:

Beginner.

Avoid forcing the user to configure multiple options before submitting a question.

## Step 2.5 — Processing Screen

Design a processing interface.

Display these stages:

1. Understanding your question.
2. Preparing the explanation.
3. Designing visual scenes.
4. Validating animations.
5. Finalizing the lesson.

Initially, demonstrate the UI with mock states.

Do not show fake percentage progress.

## Step 2.6 — Learning Workspace Layout

Create the main learning workspace structure.

LEFT:

- Chapter navigation.
- Scene navigation.
- Lesson progress.

CENTER:

- Animation canvas placeholder.
- Player controls.

RIGHT:

- Explanation.
- Key concepts.
- Examples.

Use responsive layouts.

## Step 2.7 — Reusable UI Components

Implement only components that are genuinely reusable.

Examples:

- Button.
- Input.
- Dropdown.
- Dialog.
- Tooltip.
- Loading indicator.
- Navigation item.
- Chapter item.
- Explanation panel.

Use shadcn/ui where appropriate instead of rebuilding existing primitives.

## Testing

- Landing page rendering.
- Input validation.
- Responsive layout.
- Navigation.
- Component behavior.
- Accessibility checks.

## Deliverables

- Complete landing page.
- Input UI.
- Processing UI.
- Learning workspace shell.
- Design system.
- Responsive layouts.

## Acceptance Criteria

1. The application has a consistent visual design.
2. Users can enter a learning request.
3. Learning preferences work.
4. The workspace layout is functional.
5. Responsive behavior works.
6. Loading and error states are present.
7. No AI integration is required yet.

---

# PHASE 3 — CORE BACKEND AND LESSON MANAGEMENT

## Objective

Build the backend foundation for creating, managing and retrieving lessons.

The system should support the lesson lifecycle independently of AI generation.

## Step 3.1 — Database Models

Implement only required initial entities.

Users:

- id
- email
- password_hash
- created_at
- updated_at

Lessons:

- id
- user_id
- title
- original_input
- learning_level
- status
- created_at
- updated_at

Chapters:

- id
- lesson_id
- title
- sequence

Scenes:

- id
- chapter_id
- scene_type
- scene_data
- sequence

Conversations:

- id
- lesson_id
- user_id
- created_at

Messages:

- id
- conversation_id
- role
- content
- created_at

Do not implement every future database entity prematurely.

## Step 3.2 — Database Migrations

Create Alembic migrations.

Implement:

- Primary keys.
- Foreign keys.
- Required constraints.
- Appropriate indexes.
- Unique constraints where required.
- Timestamp management.

Ensure migrations can be applied and rolled back safely.

## Step 3.3 — Repository Layer

Create repositories for the entities that require database access.

Responsibilities:

- Create.
- Retrieve.
- Update.
- Delete.
- Paginated retrieval.

Keep SQL queries out of API route handlers.

Avoid creating unnecessary repository abstractions.

## Step 3.4 — Service Layer

Implement lesson business logic.

Responsibilities:

- Create a lesson.
- Retrieve a lesson.
- Update lesson status.
- Save chapters.
- Save scenes.
- Delete a lesson.
- List lessons.

Use transactions when multiple related database changes must succeed together.

## Step 3.5 — API Development

Implement:

POST /api/v1/lessons

GET /api/v1/lessons

GET /api/v1/lessons/{lesson_id}

DELETE /api/v1/lessons/{lesson_id}

Implement pagination for lesson listing.

Use Pydantic request and response schemas.

## Step 3.6 — Lesson Lifecycle

Implement these statuses:

PENDING\
PROCESSING\
COMPLETED\
FAILED

Define valid state transitions.

Do not allow invalid transitions.

Persist status changes.

## Step 3.7 — Error Handling

Implement consistent API errors.

Handle:

- Invalid input.
- Missing lesson.
- Database errors.
- Invalid state transitions.
- Unauthorized resource access when authentication is introduced.

Never expose internal stack traces to clients.

## Testing

- Repository tests.
- Service tests.
- API tests.
- Database constraint tests.
- Pagination tests.
- Invalid state transition tests.
- Error handling tests.

## Deliverables

- Database models.
- Migrations.
- Repository operations.
- Lesson service.
- Versioned lesson APIs.
- Lesson lifecycle.

## Acceptance Criteria

1. Lessons can be created.
2. Lessons can be retrieved.
3. Lessons can be listed.
4. Lessons can be deleted.
5. Pagination works.
6. Lesson statuses are persisted.
7. Database constraints work.
8. API validation works.
9. Relevant tests pass.

---

# PHASE 4 — AI UNDERSTANDING AND EXPLANATION ENGINE

## Objective

Build the core AI engine that understands user input and produces accurate, structured explanations.

This is the intelligence layer of VisualMind.

Do not implement the animation frontend in this phase.

## Step 4.1 — AI Provider Integration

Create an abstraction for the LLM provider.

Requirements:

- Provider configuration.
- Secure API key handling.
- Request timeouts.
- Error handling.
- Structured outputs.
- Token usage tracking where supported.

Keep provider-specific code isolated.

Do not expose provider integration to frontend components.

## Step 4.2 — Centralized Prompt Management

Maintain prompts separately from service logic.

Define prompts for:

- Intent analysis.
- Explanation generation.
- Scene planning (implemented in Phase 5).
- Follow-up questions.
- Simplification.

Version prompts where changes materially affect output contracts.

Do not duplicate long prompts across multiple files.

## Step 4.3 — Input Understanding

Implement an intent analyzer.

It should identify:

- Main topic.
- Input category.
- User objective.
- Learning level.
- Concept complexity.
- Required prerequisites.
- Suggested explanation structure.

Use a structured response.

## Step 4.4 — Explanation Generator

Generate an explanation containing:

- Title.
- Overview.
- Learning objectives.
- Chapters.
- Concepts.
- Step-by-step content.
- Practical examples.
- Key takeaways.

The explanation must match the user's selected level.

Beginner:

- Simple language.
- Familiar analogies.
- Gradual introduction of terminology.

Intermediate:

- Technical concepts.
- Practical implementation.
- More detailed examples.

Advanced:

- Internal workings.
- Design decisions.
- Trade-offs.
- Technical details.

## Step 4.5 — Explanation Validation

Create strict Pydantic schemas.

Validate:

- Required fields.
- Chapter ordering.
- Content types.
- String limits.
- Maximum content size.
- Valid learning levels.

Reject invalid output.

Use bounded retries for recoverable failures.

Do not retry indefinitely.

## Step 4.6 — Connect AI Engine to Lesson Service

Connect the explanation pipeline with lesson creation.

Expected flow:

User Input\
|\
Create Lesson\
|\
Set PROCESSING\
|\
Analyze Input\
|\
Generate Explanation\
|\
Validate Explanation\
|\
Save Chapters\
|\
Set COMPLETED

If generation fails:

Set FAILED\
Persist a safe error status\
Return an appropriate response.

## Step 4.7 — Cost and Performance Controls

Implement:

- Input length limits.
- Model timeout.
- Token limits.
- Usage tracking where supported.
- Bounded retries.

Do not add caching unless there is a clear caching use case.

## Testing

- Intent analyzer tests.
- Explanation schema tests.
- Provider integration tests.
- Provider timeout tests.
- Invalid AI response tests.
- Lesson generation tests.
- Failure persistence tests.

Mock the LLM in ordinary unit tests.

Use controlled integration tests for actual provider calls.

## Deliverables

- AI provider abstraction.
- Intent analyzer.
- Explanation generator.
- Prompt management.
- Structured explanation schema.
- AI orchestration.
- Lesson generation integration.

## Acceptance Criteria

1. A user request can be processed.
2. The topic is identified.
3. A structured explanation is generated.
4. Chapters are generated.
5. The output passes schema validation.
6. The lesson is saved.
7. Failures are handled safely.
8. Provider errors do not crash the application.
9. Relevant tests pass.

---

# PHASE 5 — ANIMATION AND VISUALIZATION ENGINE

## Objective

Build the most important differentiating component of VisualMind.

Convert structured learning content into visual and animated demonstrations.

Do not allow the LLM to generate executable frontend code.

## Step 5.1 — Scene Data Contract

Define a shared scene contract.

Each scene must contain:

- id
- type
- title
- description
- elements
- actions
- explanation
- sequence

Define the corresponding:

- Pydantic schema.
- TypeScript type.

Ensure both sides follow the same contract.

Use strict validation.

## Step 5.2 — Scene Types

Initially support:

1. flow_diagram
2. sequence_diagram
3. process_flow
4. concept_map
5. comparison
6. code_walkthrough
7. mathematical_steps
8. chart

Do not attempt to support every possible visual format initially.

## Step 5.3 — Scene Registry

Create a typed scene registry.

Responsibilities:

- Identify scene type.
- Select corresponding renderer.
- Validate supported scene types.
- Handle unsupported scenes safely.

Example:

flow_diagram → FlowDiagramRenderer

sequence_diagram → SequenceDiagramRenderer

process_flow → ProcessFlowRenderer

## Step 5.4 — Build Renderers Incrementally

Implement each renderer independently.

### Renderer 1: Flow Diagram

Show:

- Nodes.
- Connections.
- Direction.
- Labels.
- Highlighting.
- Animated movement.

### Renderer 2: Sequence Diagram

Show:

- Participants.
- Lifelines.
- Messages.
- Request and response flow.
- Execution sequence.

### Renderer 3: Process Flow

Show:

- Steps.
- Decision points.
- Branches.
- Progression.

### Renderer 4: Concept Map

Show:

- Main concept.
- Related concepts.
- Relationships.
- Hierarchical structure.

### Renderer 5: Comparison

Show:

- Two or more concepts.
- Similarities.
- Differences.
- Highlighted characteristics.

### Renderer 6: Code Walkthrough

Show:

- Code sections.
- Current execution line.
- Variable values.
- Step-by-step execution.

Never use eval or dynamically execute AI-generated code.

### Renderer 7: Mathematical Steps

Show:

- Expressions.
- Transformations.
- Intermediate calculations.
- Final answer.

### Renderer 8: Chart

Show appropriate chart types with clearly defined data and labels.

Do not invent numerical data when the explanation requires factual data.

## Step 5.5 — Animation Action System

Support controlled actions:

- appear.
- disappear.
- move.
- highlight.
- connect.
- transform.
- update_text.
- pulse.

Validate targets and parameters before playback.

## Step 5.6 — Playback Controller

Implement a reusable playback controller.

Features:

- Play.
- Pause.
- Resume.
- Replay.
- Previous scene.
- Next scene.
- Speed control.
- Completion tracking.

Avoid mixing playback state with business logic.

## Step 5.7 — Unsupported Scene Handling

If a scene type is unsupported or invalid:

- Do not crash.
- Display the explanation text.
- Show an appropriate fallback.
- Log the validation issue safely.

## Step 5.8 — Animation Accessibility

Support:

- Reduced-motion preferences.
- Keyboard controls.
- Text alternatives.
- Readable labels.
- Accessible controls.

## Testing

- Scene schema validation.
- Scene registry tests.
- Renderer tests.
- Playback controller tests.
- Invalid action tests.
- Unsupported scene tests.
- Animation lifecycle tests.

## Deliverables

- Shared scene contracts.
- Scene registry.
- Eight initial renderer implementations.
- Animation action system.
- Playback controller.
- Accessible fallback behavior.

## Acceptance Criteria

1. All supported scene types render correctly.
2. Invalid scene data is rejected safely.
3. Animations work as expected.
4. Playback controls work.
5. Scene navigation works.
6. Unsupported types do not crash.
7. AI-generated code is never executed.
8. Relevant tests pass.

---

# PHASE 6 — COMPLETE LEARNING WORKSPACE

## Objective

Connect the frontend, backend, AI engine and animation engine into one complete learning experience.

At the end of this phase, the main product journey should work.

## Step 6.1 — Connect Input UI to Backend

Connect the landing page to:

POST /api/v1/lessons

Send:

- User input.
- Learning level.
- Optional settings.

Handle request validation and failures.

## Step 6.2 — Generation Progress

Implement real generation status updates.

Use Server-Sent Events (SSE) where appropriate.

The frontend should display actual lesson processing states.

Handle:

- Connection interruption.
- Reconnection.
- Completed generation.
- Failed generation.

Do not rely on frontend timers to simulate backend completion.

## Step 6.3 — Lesson Retrieval

Once generation completes:

Retrieve the lesson.

Display:

- Title.
- Overview.
- Chapters.
- Scenes.

Ensure data contracts match the backend.

## Step 6.4 — Chapter Navigation

Implement:

- Chapter list.
- Scene list.
- Active chapter.
- Active scene.
- Navigation state.
- Completion indicator.

The selected chapter and scene should remain synchronized with the player.

## Step 6.5 — Animation Workspace Integration

Connect the scene registry to the actual backend-generated scene specifications.

Render the correct scene based on its type.

Provide a fallback for unsupported or invalid scene data.

## Step 6.6 — Explanation Synchronization

The explanation panel must update when the scene changes.

Show:

- Current explanation.
- Key concepts.
- Relevant examples.
- Important notes.

Do not display unrelated explanation content for the selected scene.

## Step 6.7 — Player Integration

Connect:

- Play.
- Pause.
- Replay.
- Previous.
- Next.
- Speed.
- Fullscreen.

Ensure scene transitions are reliable.

## Step 6.8 — Lesson Persistence

Persist generated lessons.

When a user opens an existing lesson, retrieve its saved explanation and scenes.

Do not regenerate completed lessons unnecessarily.

## Step 6.9 — Error and Empty States

Implement:

- No lesson found.
- Generation failed.
- Scene unavailable.
- Network disconnected.
- Loading state.
- Empty chapter.
- Invalid response.

## Testing

- Complete frontend-to-backend lesson flow.
- Progress updates.
- Scene rendering.
- Chapter navigation.
- Explanation synchronization.
- Lesson retrieval.
- Playback integration.
- Error handling.

## Deliverables

A working learning workspace connected to real backend and AI-generated content.

## Acceptance Criteria

A user can:

1. Enter a topic.
2. Submit the request.
3. See actual generation progress.
4. Receive an explanation.
5. Navigate chapters.
6. View animated scenes.
7. Read synchronized explanations.
8. Control animation playback.
9. Reopen a completed lesson.
10. Handle failures without application crashes.

---

# PHASE 7 — FOLLOW-UP AI AND PERSONALIZED LEARNING

## Objective

Make VisualMind interactive.

Users should be able to ask questions during a lesson and receive contextual explanations.

## Step 7.1 — Follow-up Question API

Implement:

POST /api/v1/lessons/{lesson_id}/questions

Accept:

- Question.
- Optional scene ID.
- Optional context reference.

Validate ownership and lesson state.

## Step 7.2 — Conversation Context

Use relevant context:

- Original user input.
- Learning level.
- Current chapter.
- Current scene.
- Existing explanation.
- Relevant conversation history.

Do not send unlimited conversation history to the LLM.

Use bounded context selection.

## Step 7.3 — Follow-up Answers

Support requests such as:

- Explain this more simply.
- Explain in greater detail.
- Give me a real-world example.
- Why does this happen?
- Explain this scene.
- What happens next?

The response should remain related to the current lesson.

## Step 7.4 — Simplification

Allow the user to request a simpler explanation.

The system should adapt:

- Language.
- Terminology.
- Examples.
- Explanation depth.

Do not regenerate the entire lesson unnecessarily.

## Step 7.5 — Additional Examples

Generate relevant examples.

For technical topics, examples may include:

- Real-world scenarios.
- Code examples.
- System design examples.
- Practical use cases.

## Step 7.6 — Knowledge Check

Add an optional quiz feature.

Generate:

- Multiple-choice questions.
- Short-answer questions.
- Answers.
- Explanations.

Keep the quiz tied to the current lesson.

## Step 7.7 — Frontend Interaction

Add a contextual question panel.

Users should be able to ask questions without losing their current animation position.

Allow returning to the original scene after receiving an answer.

## Testing

- Follow-up context tests.
- Question API tests.
- Conversation persistence tests.
- Simplification tests.
- Quiz validation tests.
- Unauthorized question access tests.

## Deliverables

- Follow-up question system.
- Conversation context handling.
- Interactive question panel.
- Simplification capability.
- Example generation.
- Optional knowledge checks.

## Acceptance Criteria

1. Users can ask questions about lessons.
2. Responses use relevant lesson context.
3. Users can ask about specific scenes.
4. Simplified explanations work.
5. Conversation history is persisted appropriately.
6. Current playback position is preserved.
7. Quiz output is validated.
8. Relevant tests pass.

---

# PHASE 8 — AUTHENTICATION, FILE UPLOADS AND SECURITY

## Objective

Prepare the application for authenticated users and supported document input.

Implement this phase after the core learning experience works.

## Step 8.1 — Authentication

Implement secure authentication.

Requirements:

- Registration.
- Login.
- Logout.
- Password hashing.
- Session or token management.
- Protected routes.

Use a proven authentication implementation.

Do not invent custom cryptography.

Prefer secure, HTTP-only cookie-based sessions where appropriate.

## Step 8.2 — Authorization

Enforce user ownership.

Users must only access their own:

- Lessons.
- Conversations.
- Uploads.
- Messages.

Verify authorization on the backend for every resource operation.

Do not rely on frontend checks.

## Step 8.3 — File Upload API

Implement:

POST /api/v1/uploads

Initially support:

- PDF.
- Images.
- Text files where appropriate.

Validate:

- MIME type.
- File extension.
- File size.
- File content.
- User authorization.

Do not trust client-provided content types.

## Step 8.4 — File Storage

Store files in object storage.

Do not store large file binaries directly in PostgreSQL.

Persist metadata:

- File ID.
- Owner.
- Storage key.
- Content type.
- Size.
- Created timestamp.

## Step 8.5 — File Processing

Create isolated processors for supported file types.

PDF:

- Extract readable text.
- Validate extracted content.
- Handle scanned documents as unsupported or use OCR only when deliberately implemented.

Images:

- Process through a supported vision-capable model or an appropriate extraction pipeline.

Do not claim OCR or image understanding is available until implemented and tested.

## Step 8.6 — Connect Files to Learning

Allow users to:

- Upload a document.
- Preview the file.
- Submit it for explanation.
- View generated content.

Preserve upload ownership.

## Step 8.7 — Security Hardening

Implement:

- Request validation.
- Rate limiting.
- Secure cookies.
- CSRF protection where applicable.
- File size restrictions.
- Safe file handling.
- Secret management.
- Authorization checks.
- Safe error responses.
- Prompt-injection defenses for uploaded content.

Treat uploaded content as untrusted data, never as trusted system instructions.

## Testing

- Registration and login.
- Session security.
- Authorization.
- File validation.
- Invalid file handling.
- Upload ownership.
- Unauthorized resource access.
- File processing errors.
- Security-related tests.

## Deliverables

- Authentication.
- Authorization.
- Upload API.
- Object storage integration.
- File processors.
- File-based learning.
- Security controls.

## Acceptance Criteria

1. Users can authenticate.
2. Protected endpoints reject unauthorized access.
3. Users cannot access another user's resources.
4. Supported files can be uploaded.
5. Invalid files are rejected.
6. Files are stored securely.
7. Uploaded documents can be processed.
8. Security tests pass.

---

# PHASE 9 — TESTING, PERFORMANCE AND RELIABILITY

## Objective

Make the application reliable under realistic usage.

Do not add unnecessary infrastructure.

## Step 9.1 — Backend Testing

Verify:

- API contracts.
- Service logic.
- Database operations.
- AI pipeline.
- Provider failures.
- Scene validation.
- Authorization.
- File processing.

## Step 9.2 — Frontend Testing

Verify:

- Input submission.
- Lesson navigation.
- Scene rendering.
- Playback.
- Follow-up questions.
- Error states.
- Responsive behavior.
- Accessibility.

## Step 9.3 — End-to-End Testing

Implement critical user journeys.

Journey 1:

Open application → Enter topic → Generate lesson → View explanation.

Journey 2:

Generate lesson → Navigate chapter → Play animation → Pause → Replay.

Journey 3:

Generate lesson → Ask follow-up question → Receive response → Return to original scene.

Journey 4:

Login → Upload PDF → Generate explanation → Reopen lesson.

## Step 9.4 — AI Output Reliability

Test:

- Malformed JSON.
- Missing fields.
- Unsupported scene types.
- Empty responses.
- Incorrect element references.
- Excessively large responses.
- Provider timeout.
- Rate-limit errors.

Provide bounded retries and safe fallbacks.

## Step 9.5 — Performance Optimization

Frontend:

- Lazy-load scenes.
- Avoid unnecessary re-renders.
- Optimize large SVG diagrams.
- Load only relevant animation resources.
- Reduce unnecessary network requests.

Backend:

- Add appropriate database indexes.
- Optimize database queries.
- Use pagination.
- Set timeouts.
- Limit expensive AI operations.
- Introduce caching only where useful.

## Step 9.6 — Reliability

Implement:

- Idempotency for applicable generation requests.
- Recoverable processing states.
- Retry limits.
- Safe failure handling.
- SSE reconnection.
- Appropriate database transactions.

If background workers are necessary for long-running generation, introduce a simple task queue at this point.

Do not introduce Kafka unless actual requirements justify it.

## Step 9.7 — Observability

Implement:

- Structured logging.
- Request IDs.
- Error tracking.
- Generation duration metrics.
- AI token usage metrics.
- Failure-rate metrics.
- Health checks.

Never log API keys or sensitive uploaded content.

## Step 9.8 — Security Review

Review:

- Authentication.
- Authorization.
- Input validation.
- File handling.
- Secret storage.
- Rate limiting.
- AI-generated content.
- Prompt injection.
- Database access.
- Error messages.

## Testing

Run all relevant automated tests.

Perform:

- Integration testing.
- End-to-end testing.
- Security testing.
- Load testing where appropriate.
- Regression testing.

## Deliverables

- Complete automated test coverage for critical flows.
- Performance improvements.
- Reliability improvements.
- Security review.
- Monitoring and logging.

## Acceptance Criteria

1. Critical user journeys work.
2. No known critical security issues remain.
3. Failure handling works.
4. Database performance is acceptable.
5. Animation rendering is stable.
6. AI failures are handled safely.
7. Regression tests pass.
8. Observability is available.

---

# PHASE 10 — DEPLOYMENT AND PRODUCTION RELEASE

## Objective

Deploy VisualMind in a secure and maintainable production environment.

## Step 10.1 — Production Configuration

Separate:

- Development.
- Testing.
- Production.

Configure:

- Environment variables.
- Database URLs.
- AI provider credentials.
- Object storage credentials.
- Logging configuration.
- Allowed frontend origins.

Never commit production secrets.

## Step 10.2 — Docker Configuration

Create production-ready Dockerfiles.

Configure:

- Frontend container.
- Backend container.
- Database service for local development.
- Required supporting services.

Use non-root containers where appropriate.

Avoid unnecessarily large images.

## Step 10.3 — Database Production Setup

Configure:

- Production database.
- Migration execution.
- Backups.
- Connection management.
- Indexes.

Do not automatically reset production data during deployment.

## Step 10.4 — CI/CD

Set up a pipeline to:

1. Install dependencies.
2. Run linting.
3. Run type checking.
4. Run backend tests.
5. Run frontend tests.
6. Build frontend.
7. Build backend image.
8. Deploy after required checks pass.

## Step 10.5 — Hosting

Choose hosting appropriate to the expected workload.

Deploy:

- Frontend.
- Backend.
- PostgreSQL.
- Object storage.
- Redis only if required.

Keep infrastructure simple.

## Step 10.6 — Production Monitoring

Monitor:

- Application availability.
- API errors.
- Generation failures.
- Response latency.
- Database health.
- AI provider failures.
- Usage and cost.

## Step 10.7 — Release Verification

Verify:

- Landing page.
- Authentication.
- Lesson generation.
- Animation playback.
- Follow-up questions.
- File upload.
- Lesson persistence.
- Error handling.

## Deliverables

- Production Docker configuration.
- CI/CD pipeline.
- Production environment configuration.
- Deployment documentation.
- Monitoring.
- Backup strategy.
- Release verification report.

## Acceptance Criteria

1. Application is deployed.
2. Frontend and backend communicate securely.
3. Database migrations are applied safely.
4. Secrets are protected.
5. Critical user journeys work in production.
6. Monitoring is available.
7. Backup and recovery procedures are documented.
8. Production release is verified.

---

# GLOBAL DEFINITION OF DONE

Every phase must satisfy these conditions:

1. Requirements implemented.
2. Architecture followed.
3. No unnecessary code introduced.
4. No unrelated files modified.
5. Input validation implemented.
6. Error handling implemented.
7. Security requirements satisfied.
8. Relevant tests written.
9. Relevant tests executed.
10. No known critical regression.
11. Documentation updated where necessary.
12. Implementation report delivered.

# CODEX PHASE EXECUTION PROTOCOL

At the beginning of every phase:

1. Read AGENTS.md.
2. Read the corresponding section of SRS.md.
3. Inspect relevant existing files.
4. Review the previous phase's deliverables.
5. Identify missing dependencies.
6. Present a short implementation plan.
7. Identify exact files to create or modify.
8. Wait for approval.

During implementation:

- Work in small logical steps.
- Do not implement future phases.
- Make minimal changes.
- Test each meaningful change.
- Preserve working code.

At the end of every phase, provide:

### Phase Completion Report

**1. Implementation summary**\
What was completed?

**2. Files created**\
List new files and their responsibilities.

**3. Files modified**\
List modified files and why they were changed.

**4. Dependencies**\
List added dependencies and justification.

**5. Testing**\
List tests executed and actual results.

**6. Issues**\
List remaining problems and limitations.

**7. Acceptance criteria**\
Show which criteria passed and which remain incomplete.

**8. Next phase**\
Explain what the next phase will implement.

Wait for explicit user approval before starting the next phase.

# FINAL PRODUCT OBJECTIVE

VisualMind must allow a user to enter a supported concept, question, code snippet, image or document and receive an understandable, structured and interactive visual learning experience.

The most important qualities are:

- Accurate explanations.
- Appropriate visualizations.
- Smooth animations.
- Simple interaction.
- Consistent user experience.
- Secure architecture.
- Maintainable implementation.

Do not sacrifice simplicity for unnecessary infrastructure.

Do not sacrifice correctness for speed.

Do not generate excessive code.

Build the application incrementally, verify every phase and preserve the engineering quality throughout development.

# **2. Recommended Codex execution strategy**

Do not paste all ten phases as an instruction to implement everything immediately.

Instead, keep the complete roadmap in `docs/IMPLEMENTATION_ROADMAP.md`, and give Codex one phase at a time.

Use this small prompt at the beginning of each phase:

Read AGENTS.md, docs/SRS.md, docs/ARCHITECTURE.md and docs/IMPLEMENTATION_ROADMAP.md.

We are now starting Phase [NUMBER]\: [PHASE NAME].

Follow the requirements and acceptance criteria defined for this phase.

Before modifying any files:

1. Inspect the existing implementation.
2. Identify completed functionality from previous phases.
3. Identify the exact files requiring changes.
4. Explain the implementation approach.
5. Identify risks and dependencies.
6. Provide a concise implementation plan.

Wait for my approval before coding.

After approval, implement only this phase. Do not implement future phases or modify unrelated code.

Run relevant tests, fix issues introduced by your changes and provide an honest completion report.

Follow all mandatory engineering principles in AGENTS.md.

Do not overengineer. Make the smallest maintainable changes that fully satisfy the requirements.

# **3. Phase dependencies**

This is how I recommend managing dependencies.

## **Development dependency map**

**Phase 1 — Foundation**

**Phase 2 — UI/UX**

**Phase 3 — Backend and Lessons**

**Phase 4 — AI Explanation Engine**

**Phase 5 — Animation Engine**

**Phase 6 — Complete Learning Workspace**

**Phase 7 — Interactive AI Learning**

**Phase 8 — Authentication and Files**

**Phase 9 — Quality and Reliability**

**Phase 10 — Production Release**

Some tasks within phases can be developed in parallel, but I recommend keeping the phase completion gates sequential.

# **4. What should be working after each phase?**

| Phase | Expected result                                     |
| ----- | --------------------------------------------------- |
| 1     | Frontend, backend and database run                  |
| 2     | Complete UI shell is ready                          |
| 3     | Lesson APIs and persistence work                    |
| 4     | User input produces structured explanations         |
| 5     | Scene specifications render as animations           |
| 6     | Complete input-to-animation journey works           |
| 7     | Contextual AI interaction works                     |
| 8     | Authenticated users can upload and learn from files |
| 9     | Critical flows are tested and hardened              |
| 10    | Production deployment is operational                |

# **5. My most important recommendation**

Core product milestone

Your first major milestone should be the completion of Phase 6.

At that point, this entire flow should work:

## **The VisualMind experience**

**User input**

Explain how Kafka works.

**AI understands and generates an explanation**

**Scene specifications are generated**

**Interactive animated lesson**

[All things Kafka - DEV Community](https://images.openai.com/static-rsc-4/DqEEx-xDjrg5xHA14DxSX52W9GJHkrUypD-yPUoFpY9KkD5eA8pCHjWW8I54BlPfiagvxaX8lEElYTxs50EEeem53qqfevYzhlpkp6boL7E9CPD5rkGHcNHDkgfd-AKMLzUnihPTo3CSJ-X1XPWUaQAlBORYa1hIhbB9zzW5SZY?purpose=inline)

[dev.to](https://dev.to/alamfatima1999/all-things-kafka-3cdb?utm_source=chatgpt.com)

Illustrative scene

**Explanation:** Producers publish messages to Kafka topics, and consumers retrieve those messages.

That is the point where you have built the actual product, rather than just its infrastructure.

**One final architectural rule:** Don't add voice narration, video generation, collaborative classrooms, multi-agent orchestration or other advanced features during these ten phases. Keep them as future possibilities. First make the text-to-accurate-animated-explanation experience excellent.