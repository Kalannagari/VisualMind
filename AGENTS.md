# Working on VisualMind

Read docs/SRS.md, docs/ARCHITECTURE.md and the current phase in docs/IMPLEMENTATION_ROADMAP.md before editing. Inspect affected callers, tests and local changes. Preserve unrelated work.

Present the phase plan and obtain approval before starting each major phase. Implement one phase at a time. Write and run relevant tests, report actual results and unresolved issues, and update API and architecture documentation as contracts evolve.

Keep the backend a modular monolith. Add modules and dependencies for demonstrated needs. Keep provider credentials on the server. Treat generated content and uploads as untrusted data. Render only validated scene specifications through predefined components.

Keep secrets out of source, logs and client responses. Never reset a database as part of normal setup or migrations.
