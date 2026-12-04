# Utilix diagrams

The Mermaid sources are the editable originals. PNG exports are scaled for slides; SVG exports remain resolution-independent. Every diagram uses a white background and the Utilix purple-and-white palette.

| File | Suggested pitch-deck placement |
| --- | --- |
| `d1_system_flow` | Product overview: meter-to-bill workflow and human decision point |
| `d2_detection_tree` | Technical approach: how a reading becomes an exception |
| `d3_exception_lifecycle` | Controls: review states, billing gate, and release conditions |
| `d4_learning_loop` | Learning mode: practice, scoring, and feedback |
| `d5_architecture` | Technical architecture: offline engine, local knowledge, optional LLM |
| `d6_challenge` | Evidence: before-versus-assisted challenge design |
| `d7_manual_today` | Problem slide: current manual work in steps 2-4 |
| `d8_before_after` | Value slide: manual and assisted review comparison |

Render from the repository root with Mermaid CLI (`mmdc`). Use a white background and scale 2 for PNG files. The system uses Arial as a widely available slide-safe font.
