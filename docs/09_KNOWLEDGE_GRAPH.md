# Knowledge Graph — Version 2 Design

## Purpose

The knowledge graph is a writer-controlled map of relationships and narrative promises. Its job is to help a writer remember what they established, not judge the quality of their story.

## Version 2 graph nodes

- Character
- Scene
- Story Bible entry
- Theme
- Symbol or motif
- Object
- Location
- Narrative thread / question / promise
- Timeline event

## Edges

Examples: `appears_in`, `knows`, `conflicts_with`, `carries`, `symbolizes`, `foreshadows`, `resolves`, `belongs_to`, `happens_before`, `mentions`.

## Data policy

Initial relationships are created manually or from explicit links in Version 1 data. Automated extraction, confidence scores and natural-language inference are later optional helpers—not source-of-truth facts.

## Narrative health

The dashboard should show factual status, such as a manually tracked thread with no linked resolution scene. It should say “Unresolved tracked thread” rather than declare a plot hole. Suggestions remain dismissible and explain why they appeared.

## Future experience

Selecting a character shows linked scenes, relationships, motifs, notes and timeline events. Selecting an unresolved setup shows where it was introduced and any manually associated callbacks. The graph must be useful in lists and search even if the visual graph view is never opened.
