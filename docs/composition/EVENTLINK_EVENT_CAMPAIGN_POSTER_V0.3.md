# EventLink event-specific campaign poster — v0.3

## Product intent

Text2Image creates a promotional campaign visual for each EventLink opportunity. It does not create an information sheet. The artwork and composition must express the actual event; the full description, eligibility rules, audience, location and detailed conditions remain on the EventLink opportunity page.

The visual reference supplied on 1 January 2027 (AI Solution Expo campaign artwork) is a reference for advertising impact, visual hierarchy and low information density only. It is not a fixed color, composition, medium or template.

## Canonical EventLink identity

The palette mirrors the EventLink repository files lib/config/theme.dart and lib/models/event_model.dart:

| EventLink category | Color |
|---|---|
| Formation | #1E88E5 |
| Opportunité | #43A047 |
| Hackathon | #8E24AA |
| Bourse | #FFB300 |
| Événement | #FF6B1A |
| Ressource | #00897B |
| Autre | #757575 |

An explicit eventlink_category takes precedence over the source feed's broader category. When the caller supplies eventlink_category_color, that exact HEX value is used. Otherwise the canonical app mapping is used. Unknown explicit categories and malformed color values fail closed.

The category color is a visual identity anchor, not a command to fill the entire image with one color. Supporting colors are selected to suit the event's theme and subject.

## Art direction and generation

The artwork prompt interprets the published title, description, theme, objectives, domains, audience and format to identify the actual activity and outcome before choosing a visual concept. It also extracts explicit participation limits rather than inventing a team size. For the AI Solution Makers pilot, the source permits solo participation or teams of up to four and describes building a demonstration for a panel. The art direction therefore chooses one solo maker presenting an abstract proof-of-concept, avoiding a generic crowd scene. The prompt uses that solo visual option only because the source explicitly allows participants to work alone; when solo participation is not published, the same limit is converted into a maximum visible team size. EventLink category supplies identity color and broad context only; it must not dictate a generic hero object. The prompt deliberately does not pass the event title, organizer name, category label, hexadecimal color, raw description, JSON, or labelled prompt sections to the image model. The rejected TI-OPP-009 artwork reproduced prompt headings and source labels as visible pseudo-signage, so these text-bearing inputs are excluded.

The prompt describes one physical scene in concise natural language. It does not ask the model to draw a typography-safe panel: the deterministic renderer fills the canvas and applies a soft gradient scrim behind the copy area. The text, selected source facts, and official EventLink app icon are added separately by the renderer. This prompt revision is identified as source_grounded_campaign_v1.2; its hash is bound to each artwork sidecar so images from older prompts cannot be reused as current output.

## Poster composition

Renderer version 0.3.0 produces a 1600×900, 16:9 full-bleed campaign poster:
- The supplied artwork fills the whole canvas.
- A soft gradient scrim is applied only behind the selected copy area.
- The category, event title and organizer form the main copy hierarchy.
- Zero to two short, source-grounded highlights may be displayed.
- A short CTA is shown only when a valid official/application URL is available.
- The full description and detailed source fields are retained in the audit sidecar, not painted on the poster.
- The official square EventLink app icon remains a small bottom-right signature.

The layout orientation is selected deterministically from the opportunity ID and is included in both the artwork prompt and renderer metadata. The concept, color treatment and artwork remain event-specific.

## Review and publication safety

All new outputs remain preview_not_approved. Human visual review and human factual review are still required before publication. Artwork provenance must match the exact opportunity, source-record hash and current artwork-prompt hash. A previous image generated with an older prompt must not be represented as verified output for this renderer version.

Automated image checks reject missing, unreadable, black or near-uniform artwork. They do not prove that an image contains no pseudo-text or that its visual concept is appropriate; those points still require human visual review.


### Z-Image-Turbo prompt constraints

Z-Image-Turbo is a distilled model that runs with guidance scale 0.0. Its maintainers state that it does not use classifier-free guidance or negative prompts. Therefore the poster workflow does not rely on a negative_prompt parameter or long lists of forbidden objects. It constructs the scene positively, avoids naming visual clichés in the prompt, and uses one source-grounded hero action. Automated checks and a human review still decide whether an individual generated image is usable.
