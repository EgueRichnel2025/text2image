from __future__ import annotations

import copy
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE_ZIP = ROOT / "data/training/text2image_visual_planner_pilot_v0.2.zip"
OUTPUT_JSON = ROOT / "data/training/visual_planning_pairs_pilot_v0.2.1_candidate.json"
OUTPUT_ZIP = ROOT / "data/training/text2image_visual_planner_pilot_v0.2.1_candidate.zip"
AUDIT_PATH = ROOT / "benchmark/reports/AUDIT_DATASET_V0.2.1_CANDIDATE_2026-12-28.md"

CANONICAL_STYLE_FR = "illustration éditoriale 3D semi-réaliste"
CANONICAL_OPENING = (
    "Create a polished semi-realistic 3D editorial illustration in a wide "
    "16:9 landscape composition."
)

PROMPT_OVERRIDES = {
    "TI-OPP-001-V1": (
        CANONICAL_OPENING + " Show an adult African student reviewing an online scholarship "
        "application on a laptop in a calm, generic study space. The laptop screen contains "
        "only abstract, unreadable interface blocks; do not reproduce an actual university "
        "portal. Include a few neutral study books as secondary objects. Use a clear medium-wide "
        "three-quarter composition, warm focused light and restrained navy, ivory and natural "
        "wood tones. Do not show a paper application form, institutional logo, named campus, "
        "flag, award certificate, readable text or a scholarship already granted."
    ),
    "TI-OPP-001-V2": (
        CANONICAL_OPENING + " Use an alternate elevated three-quarter view of an adult African "
        "student seated at a desk, with a laptop displaying an abstract, unreadable online "
        "application interface. Keep the student, laptop and study setting as the main visual "
        "elements; books may appear only as neutral accessories. Use balanced negative space, "
        "soft daylight and refined navy, cream and warm wood materials. Do not depict a paper "
        "application form, identifiable university, logo, flag, certificate, readable text or "
        "a scholarship already awarded."
    ),
    "TI-OPP-005-V1": (
        CANONICAL_OPENING + " Depict a small group of young adult innovators discussing an idea "
        "for an artificial-intelligence solution to an African challenge around a laptop. The "
        "screen shows only abstract data shapes, not a working product, named application or "
        "specific use case. Choose a direct, eye-level composition with the group in the "
        "foreground and subtle data-inspired forms in the background. Use optimistic but "
        "restrained cyan, deep blue and warm neutral lighting. Do not show a prototype, physical "
        "device, robot, specific sector, identifiable event venue, logo, readable text or prize "
        "already won."
    ),
    "TI-OPP-005-V2": (
        CANONICAL_OPENING + " Show the same broad activity from an over-the-shoulder, slightly "
        "elevated angle: young adult innovators exchange ideas about a possible AI solution for "
        "an African challenge, with a laptop and abstract data-inspired visual elements. Keep "
        "the visual language cross-sector and conceptual rather than assigning the idea to "
        "health, agriculture, finance or another single field. Use a coherent single scene, "
        "layered depth and a blue-green palette with soft studio light. Do not depict a prototype, "
        "finished product, specific application, robot, jury, event logo, readable text or "
        "unconfirmed award."
    ),
    "TI-OPP-007-V1": (
        CANONICAL_OPENING + " Show a small team of young adult innovators reviewing a concept "
        "for a scientific or technological improvement in the African downstream energy sector. "
        "Use neutral engineering sketches and abstract process diagrams on a table, without "
        "depicting a specific refinery, gas process, machine or energy technology as the team's "
        "actual proposal. Frame the collaborators and concept materials in one readable scene, "
        "with precise but non-specific industrial design cues and warm technical lighting. Avoid "
        "logos, readable labels, invented facilities and a finished solution presented as real."
    ),
    "TI-OPP-007-V2": (
        CANONICAL_OPENING + " Use an alternate three-quarter view of young adult innovators "
        "connecting broad, abstract concepts for energy, logistics and infrastructure on a "
        "large planning surface. The visual should represent proposal development, not a "
        "confirmed technical prototype or a particular industrial process. Keep equipment "
        "generic and secondary, with a clear foreground-to-background hierarchy, muted steel "
        "blue and amber accents, and soft cinematic lighting. No named facility, specific "
        "machine, logo, readable text or invented technical claim."
    ),
    "TI-OPP-008-V1": (
        CANONICAL_OPENING + " Depict an international technology intern working at a computer "
        "in a neutral technical workspace in Hangzhou. The display contains abstract, unreadable "
        "visualizations that suggest the broad fields listed for the internship, without "
        "assigning the intern to a specific project or track. Use a balanced medium-wide scene, "
        "subtle engineering details and cool blue daylight. Do not show a satellite model, "
        "rocket, identifiable STAR.VISION facility, company logo, readable text or a specific "
        "device that the source does not identify."
    ),
    "TI-OPP-008-V2": (
        CANONICAL_OPENING + " Show two interns collaborating at a workstation, reviewing "
        "abstract data visualizations and neutral technical diagrams. The composition should "
        "suggest an in-person technology internship while remaining broad across the announced "
        "fields of space engineering, robotics, AI, satellite data and international partnerships. "
        "Use a side three-quarter camera angle, restrained blue and silver tones and soft "
        "technical lighting. Do not depict a satellite, rocket, named project, identifiable "
        "company laboratory, company logo or readable text."
    ),
    "TI-OPP-015-V1": (
        CANONICAL_OPENING + " Show a small African startup team presenting its existing AI "
        "product in a neutral technology exhibition setting. Represent the product through an "
        "unbranded laptop display with abstract, unreadable interface elements; do not make it "
        "look like an unfinished prototype. A few professional visitors may listen and ask "
        "questions. Use a clear wide composition, warm professional lighting and a refined "
        "blue-green palette. Avoid invented product categories, company names, sponsor logos, "
        "readable text, funding claims and any suggestion that the team is already selected."
    ),
    "TI-OPP-015-V2": (
        CANONICAL_OPENING + " Use a closer, conversational view of two African startup founders "
        "showing their existing AI product on a laptop to a mentor or professional visitor. Keep "
        "the product generic and the interface abstract and unreadable; it is an existing product "
        "being demonstrated, not a prototype. Use natural body language, a quiet professional "
        "workspace and soft directional light. Do not assign a specific AI sector, invent a "
        "company identity, add sponsor logos or imply that selection has already occurred."
    ),
    "TI-OPP-016-V2": (
        CANONICAL_OPENING + " Depict small groups of adult students, researchers and practitioners "
        "talking informally in a generic university conference foyer in Johannesburg during a "
        "break at a machine-learning gathering. Focus on peer exchange and community, not a "
        "stage presentation. Use a single coherent foyer scene, medium-wide framing, subtle "
        "conference atmosphere and natural daylight. Avoid a stage, speaker podium, auditorium "
        "seating, identifiable people, event logo, readable badges or invented programme text."
    ),
    "TI-OPP-018-V1": (
        CANONICAL_OPENING + " Show an African student or research team discussing a generic "
        "assistive-technology concept with an adult user in an inclusive, neutral demonstration "
        "space. Represent the technology only through abstract interface shapes on a laptop "
        "and shared design discussion; do not invent a particular medical or mobility device. "
        "Keep all participants as equal collaborators, with respectful interaction, accessible "
        "composition, warm natural lighting and a restrained blue-green palette. No clinical "
        "setting, logo, readable text or stereotyped depiction of disability."
    ),
    "TI-OPP-018-V2": (
        CANONICAL_OPENING + " Use a closer three-quarter view of an adult user and a small "
        "African design team jointly reviewing an abstract digital interface that represents "
        "an assistive-technology idea. The specific solution is intentionally unspecified; do "
        "not turn it into a named device or medical treatment. Show mutual discussion and "
        "feedback, with respectful equal interaction, a calm inclusive workspace and soft "
        "daylight. Avoid clinical imagery, stereotypes, logos and readable text."
    ),
    "TI-OPP-020-V1": (
        CANONICAL_OPENING + " Depict founders of an African startup demonstrating an existing, "
        "already marketed but visually generic technology product to professional visitors in "
        "a neutral product-demo setting. Make the product feel established rather than a "
        "prototype, but do not assign it to fintech, health, agriculture or any other specific "
        "sector. Use a clear wide composition with the founders and product as the focus, "
        "refined exhibition lighting and deep-blue, warm-neutral accents. Do not show an "
        "investor jury or finalist pitch, which applies only to the six finalists; avoid awards, "
        "logos, readable metrics, company names and invented product details."
    ),
    "TI-OPP-020-V2": (
        CANONICAL_OPENING + " Use an alternate, closer composition of an African startup team "
        "explaining its existing commercial technology product across a demonstration table to "
        "professional visitors. The product is generic, unbranded and already on the market; it "
        "must not look like an unfinished prototype. Keep the sector unspecified and the setting "
        "editorial rather than portraying a documented real event. Do not include an investor "
        "jury or finalist pitch, awards, logos, readable traction figures, company names or "
        "invented product features."
    ),
}


PROMPT_OVERRIDES.update({
    "TI-OPP-003-V1": (
        CANONICAL_OPENING + " Depict a small group of young African adult innovators discussing "
        "an early-stage entrepreneurial concept connected to sustainable development. Show "
        "sketches, neutral planning notes and a laptop with abstract shapes; do not imply that "
        "a finished prototype or product already exists. Use a collaborative eye-level scene, "
        "soft natural light, sage green, warm sand and deep-blue accents. No official SDG logos, "
        "invented symbols, readable text or a Demo Day already in progress."
    ),
    "TI-OPP-003-V2": (
        CANONICAL_OPENING + " Use a slightly elevated view of young African innovators comparing "
        "concept sketches and neutral material samples while shaping a sustainable business "
        "idea. Keep all objects exploratory and non-specific rather than showing a confirmed "
        "prototype or finished product. Use a single calm collaborative scene, tactile paper "
        "and material textures, sage green and warm neutral lighting. No official SDG logos, "
        "invented track names, readable text or a staged Demo Day."
    ),
    "TI-OPP-004-V1": (
        CANONICAL_OPENING + " Show a team of up to four young African adults preparing to present "
        "an idea or young enterprise addressing a social or environmental problem. Use a neutral "
        "presentation surface with abstract, unreadable visual material; do not show a specific "
        "prototype or judging panel. Compose the group in a clear horizontal scene with confident "
        "but natural body language, warm amber and deep-blue accents. Avoid logos, national flags, "
        "invented funding claims, readable text or an award ceremony."
    ),
    "TI-OPP-004-V2": (
        CANONICAL_OPENING + " Depict a small team of young African adults refining a presentation "
        "about an idea or young enterprise for a social or environmental challenge. Show "
        "collaborative preparation around neutral concept sketches and a laptop, without "
        "portraying a completed prototype or implying that the team has already been selected "
        "as a finalist. Use a medium-wide table-height composition, slate blue, muted amber and "
        "natural light. No jury, logo, readable text or invented prize."
    ),
    "TI-OPP-012-V1": (
        CANONICAL_OPENING + " Show an African researcher preparing an original AI or machine-"
        "learning research article at a desk, reviewing a manuscript draft and a laptop. The "
        "scene represents preparation for submission, not an accepted paper or conference talk. "
        "Use a focused medium-wide composition, abstract unreadable charts only as subtle "
        "secondary elements, deep-blue and ivory tones, and calm academic lighting. No event "
        "logo, invented equations, fabricated results, acceptance certificate or stage."
    ),
    "TI-OPP-012-V2": (
        CANONICAL_OPENING + " Depict two researchers reviewing and editing a draft AI or machine-"
        "learning article together at a research desk. Keep the manuscript visibly a draft and "
        "the discussion focused on preparing an original submission. Use a side three-quarter "
        "view with paper and laptop in the foreground, soft wood and slate-blue tones. Do not "
        "show a conference presentation, accepted paper, invented formulas, readable results, "
        "event logo or award."
    ),
    "TI-OPP-013-V2": (
        CANONICAL_OPENING + " Show a facilitator leading a small participatory demonstration "
        "with adult attendees actively discussing and contributing. Keep the activity format "
        "open and generic, since the call accepts workshops, conversations, exhibitions, "
        "storytelling and other community formats. Use one coherent open-room scene, a medium-"
        "wide composition, warm daylight and balanced blue-green accents. No fixed lecture "
        "podium, invented workshop topic, event logo or readable text."
    ),
    "TI-OPP-017-V1": (
        CANONICAL_OPENING + " Depict a founder of an early-stage startup presenting a business "
        "pitch to a small group of investors in a neutral professional setting. Show a laptop "
        "or screen with abstract unreadable pitch-deck shapes, not a specific prototype or "
        "product. Use a confident but credible composition, deep navy, warm highlights and "
        "clear separation between founder and audience. No SWEAT logo, invented money amounts, "
        "readable text or suggestion that the founder has already won."
    ),
    "TI-OPP-017-V2": (
        CANONICAL_OPENING + " Show two early-stage startup founders rehearsing a pitch together "
        "beside a laptop with abstract, unreadable presentation slides. Focus on preparation and "
        "refinement before the selection stages, not on a completed final or award. Use a side "
        "medium shot, deep-blue and soft-grey tones, warm practical lighting and natural "
        "collaboration. No investor jury in the rehearsal scene, SWEAT logo, invented funding "
        "amounts or readable text."
    ),
    "TI-OPP-019-V1": (
        CANONICAL_OPENING + " Show founders of an African space-sector startup preparing a "
        "pitch deck on a laptop in a neutral workspace. The display contains abstract, unreadable "
        "slides with broad space-sector visual cues, but no specific spacecraft, satellite, "
        "rocket or hardware model. Use a clean three-quarter composition, deep navy, silver and "
        "soft white light. This is preparation for a competition, not a documented real event "
        "or proof of finalist selection. No logos or readable text."
    ),
    "TI-OPP-019-V2": (
        CANONICAL_OPENING + " Depict a small African space-sector startup team rehearsing a "
        "company and project presentation around a laptop with neutral abstract slides. Keep "
        "the technical subject broad and avoid assigning a particular product or device. Use "
        "a slightly elevated view, clear team interaction, cool silver and deep-blue tones, "
        "and refined technical lighting. Do not show a satellite, rocket, specific hardware, "
        "actual conference stage, finalist award, logo or readable text."
    ),
})


def load_json_member(archive: zipfile.ZipFile, suffix: str):
    matches = [name for name in archive.namelist() if name.endswith(suffix)]
    if len(matches) != 1:
        raise RuntimeError(f"Expected one archive member ending in {suffix!r}, got {matches}")
    return json.loads(archive.read(matches[0]).decode("utf-8")), matches[0]


def replace_prompt_style(prompt: str) -> str:
    prompt = re.sub(r"^Create [^.]*\.", CANONICAL_OPENING, prompt.strip(), count=1)
    replacements = [
        (r"\bphotorealistic\b", "semi-realistic 3D"),
        (r"\bphotographic\b", "illustrative"),
        (r"\bphotograph\b", "illustration"),
        (r"\bdocumentary-style\b", "editorial"),
        (r"\bdocumentary\b", "editorial"),
    ]
    for pattern, replacement in replacements:
        prompt = re.sub(pattern, replacement, prompt, flags=re.IGNORECASE)
    return prompt


def set_brief(brief: dict, *, main_subject=None, scene=None, actors=None, action=None, environment=None,
              must_include=None, must_avoid=None, factual_basis=None, uncertainties=None):
    updates = {
        "main_subject": main_subject,
        "scene": scene,
        "actors_and_objects": actors,
        "action": action,
        "environment": environment,
        "must_include": must_include,
        "must_avoid": must_avoid,
        "factual_basis": factual_basis,
        "uncertainties": uncertainties,
    }
    for key, value in updates.items():
        if value is not None:
            brief[key] = value
    brief["visual_style"] = CANONICAL_STYLE_FR


def revise_example(example: dict):
    eid = example["example_id"]
    target = example["target"]
    brief = target["visual_brief"]

    # Establish the intended visual identity consistently across the 40 examples.
    brief["visual_style"] = CANONICAL_STYLE_FR
    target["generation_prompt"] = replace_prompt_style(target["generation_prompt"])

    # Specific factual and scene-coherence corrections from the complementary audit.
    if eid == "TI-OPP-001-V1":
        set_brief(
            brief,
            scene="Un étudiant adulte consulte sur son ordinateur les informations d'une bourse et prépare une candidature en ligne dans un espace d'étude générique.",
            actors=["étudiant adulte", "ordinateur portable", "quelques livres ou carnet neutres"],
            action="consulter un appel de bourse et préparer une candidature en ligne",
            must_include=["étudiant en situation d'étude", "ordinateur portable", "interface en ligne abstraite et illisible"],
            must_avoid=["formulaire papier présenté comme formulaire officiel", "logo BID", "campus identifiable", "texte lisible", "bourse présentée comme déjà obtenue"],
        )
    elif eid == "TI-OPP-001-V2":
        set_brief(
            brief,
            scene="Vue de trois-quarts d'un bureau d'étude où un étudiant consulte un ordinateur affichant une interface abstraite de candidature en ligne.",
            actors=["étudiant adulte", "ordinateur portable", "livres ou carnet neutres"],
            action="consulter les informations d'une bourse et préparer une candidature en ligne",
            must_include=["étudiant en situation d'étude", "ordinateur portable", "interface en ligne non lisible"],
            must_avoid=["formulaire papier officiel inventé", "logo BID", "bâtiment ou campus identifiable", "texte lisible", "bourse présentée comme déjà attribuée"],
        )
    elif eid in {"TI-OPP-005-V1", "TI-OPP-005-V2"}:
        variant = example.get("variant_id", 1)
        set_brief(
            brief,
            scene=(
                "Une petite équipe de jeunes innovateurs échange autour d'un ordinateur au sujet d'une proposition de solution d'IA pour un défi africain."
                if variant == 1 else
                "Vue en surplomb léger d'une équipe de jeunes innovateurs qui compare des idées de solutions d'IA pour différents défis africains."
            ),
            actors=["jeunes innovateurs adultes", "ordinateur portable", "formes abstraites évoquant les données et l'IA"],
            action="formuler et discuter une proposition de solution d'intelligence artificielle pour un défi africain",
            environment="espace de travail collaboratif générique, traité comme décor éditorial et non comme lieu réel du concours",
            must_include=["équipe de jeunes innovateurs", "échange collaboratif", "indices abstraits d'IA et de données"],
            must_avoid=["prototype ou produit présenté comme fait confirmé", "secteur unique imposé", "robot ou appareil spécifique", "jury non mentionné", "logo ou texte inventé"],
            factual_basis=["le concours invite les jeunes innovateurs à proposer une solution d'IA répondant à un défi africain", "plusieurs thèmes sont affichés dans la fiche source"],
            uncertainties=["le défi choisi par chaque candidat et le secteur de sa proposition ne sont pas déterminés par la fiche"],
        )
    elif eid in {"TI-OPP-007-V1", "TI-OPP-007-V2"}:
        variant = example.get("variant_id", 1)
        set_brief(
            brief,
            scene=(
                "Une équipe examine des croquis et diagrammes conceptuels pour une proposition scientifique ou technologique liée aux secteurs énergétiques aval et intermédiaire."
                if variant == 1 else
                "Une équipe relie des idées générales sur l'énergie et la logistique sur une grande planche de conception, sans représenter une installation précise."
            ),
            actors=["jeunes adultes", "croquis de conception", "diagrammes abstraits", "ordinateur portable"],
            action="examiner et développer une proposition de solution scientifique ou technologique",
            environment="atelier de conception générique, sans installation industrielle identifiable",
            must_include=["équipe en discussion", "éléments conceptuels de conception", "contexte général des secteurs énergétiques aval et intermédiaire"],
            must_avoid=["prototype physique présenté comme confirmé", "procédé industriel précis non indiqué", "installation ou marque identifiable", "texte technique inventé"],
            uncertainties=["le sujet technique et le procédé choisi par chaque candidat ne sont pas précisés"],
        )
    elif eid in {"TI-OPP-008-V1", "TI-OPP-008-V2"}:
        variant = example.get("variant_id", 1)
        set_brief(
            brief,
            scene=(
                "Un stagiaire travaille sur un ordinateur dans un espace technique générique à Hangzhou, avec des visualisations abstraites de données."
                if variant == 1 else
                "Deux stagiaires collaborent devant un poste de travail et examinent des visualisations de données et des schémas techniques abstraits."
            ),
            actors=["stagiaire adulte", "ordinateur", "visualisations abstraites de données", "schémas techniques non spécifiques"],
            action="travailler sur des sujets relevant des domaines annoncés pour le stage",
            environment="espace de travail technique générique, sans prétendre représenter les locaux réels de l'entreprise",
            must_include=["activité de stage technologique", "poste de travail", "indices visuels abstraits liés aux domaines annoncés"],
            must_avoid=["maquette de satellite ou fusée comme matériel confirmé", "projet spécifique attribué au stagiaire", "logo d'entreprise", "texte lisible"],
            uncertainties=["le domaine et le projet attribués à chaque stagiaire ne sont pas précisés"],
        )
    elif eid in {"TI-OPP-015-V1", "TI-OPP-015-V2"}:
        set_brief(
            brief,
            actors=["fondateurs adultes", "ordinateur ou écran de démonstration", "visiteurs ou mentor"],
            action="présenter un produit d'IA existant et échanger avec l'écosystème",
            must_avoid=["prototype logiciel présenté comme statut du produit", "secteur précis non indiqué", "logo Deep Learning Indaba", "montant ou sélection déjà acquis"],
            factual_basis=["Startup Track destiné aux startups africaines utilisant l'IA, le ML ou le DL", "exposition, pitch et mentorat possibles pour les startups sélectionnées"],
            uncertainties=["le produit et son secteur précis dépendent de chaque startup", "la sélection est requise pour les activités réservées aux startups retenues"],
        )
    elif eid == "TI-OPP-016-V2":
        set_brief(
            brief,
            scene="Des chercheurs, étudiants et praticiens discutent en petits groupes dans un foyer universitaire générique pendant une pause de conférence.",
            actors=["participants adultes", "petits groupes en discussion", "espace d'accueil universitaire", "badges neutres sans texte"],
            action="échanger autour du machine learning pendant une pause de conférence",
            environment="foyer universitaire générique à Johannesburg, sans bâtiment identifiable",
            must_include=["participants de conférence", "petits groupes en discussion", "échanges communautaires autour du machine learning"],
            must_avoid=["intervenant sur scène", "podium", "rangées de sièges d'auditorium", "logo ou programme inventé"],
        )
    elif eid in {"TI-OPP-018-V1", "TI-OPP-018-V2"}:
        variant = example.get("variant_id", 1)
        set_brief(
            brief,
            scene=(
                "Une équipe étudiante ou de recherche discute d'un concept générique de technologie d'assistance avec un utilisateur adulte."
                if variant == 1 else
                "Un utilisateur adulte et une petite équipe de conception examinent ensemble une représentation numérique abstraite d'une idée de technologie d'assistance."
            ),
            actors=["étudiants ou jeunes chercheurs adultes", "utilisateur adulte", "ordinateur avec formes d'interface abstraites"],
            action="présenter et discuter une idée de technologie d'assistance sans imposer un dispositif particulier",
            environment="espace de démonstration inclusif et générique, non médicalisé",
            must_include=["équipe africaine", "interaction respectueuse entre concepteurs et utilisateur", "concept générique de technologie d'assistance"],
            must_avoid=["appareil médical ou de mobilité spécifique inventé", "stéréotypes du handicap", "personne réduite au rôle d'accessoire", "logo ou texte inventé"],
            uncertainties=["la solution d'assistance et sa forme technique ne sont pas précisées dans la fiche"],
        )
    elif eid in {"TI-OPP-020-V1", "TI-OPP-020-V2"}:
        variant = example.get("variant_id", 1)
        set_brief(
            brief,
            main_subject="Équipe fondatrice d'une startup africaine présentant un produit technologique déjà commercialisé",
            scene=(
                "Des fondateurs présentent un produit technologique générique déjà commercialisé à des visiteurs professionnels dans un espace de démonstration neutre."
                if variant == 1 else
                "Une petite équipe fondatrice explique un produit technologique existant à des visiteurs autour d'une table de démonstration."
            ),
            actors=["fondateurs adultes", "produit technologique générique déjà commercialisé", "visiteurs professionnels", "table de démonstration"],
            action="présenter un produit existant et expliquer son usage sans lui attribuer un secteur précis",
            environment="espace de démonstration éditorial générique, non identifié comme un événement réel",
            must_include=["startup basée en Afrique", "produit existant et commercialisé", "présentation professionnelle sans secteur spécifié"],
            must_avoid=["prototype ou produit non commercialisé", "pitch devant un jury attribué à toutes les candidatures alors qu'il est réservé aux six finalistes", "logo VivaTech, RFI ou France 24", "secteur précis inventé", "prix déjà remporté", "chiffres de traction inventés"],
            factual_basis=["les startups candidates sont basées en Afrique", "les produits sont commercialisés sur au moins un marché africain et une traction doit être démontrable", "seuls les six finalistes sont invités à Paris pour pitcher devant un jury d'investisseurs et de décideurs"],
            uncertainties=["le type de produit et le secteur de chaque startup ne sont pas précisés", "le pitch devant le jury concerne les six finalistes uniquement"],
        )

    if eid in PROMPT_OVERRIDES:
        target["generation_prompt"] = PROMPT_OVERRIDES[eid]

    # Additional corrections from the second full-corpus pass.
    if eid in {"TI-OPP-003-V1", "TI-OPP-003-V2"}:
        variant = example.get("variant_id", 1)
        set_brief(
            brief,
            main_subject="Jeunes innovateurs africains développant un concept entrepreneurial lié au développement durable",
            scene=(
                "Une petite équipe échange autour de croquis et de notes de conception pour transformer une innovation durable en projet entrepreneurial."
                if variant == 1 else
                "Des membres d'une équipe comparent des croquis et des échantillons neutres en affinant une idée d'entreprise liée au développement durable."
            ),
            actors=["jeunes adultes", "croquis de conception", "ordinateur portable", "notes de projet neutres"],
            action="développer et structurer un concept entrepreneurial lié au développement durable",
            must_include=["équipe de jeunes innovateurs", "concept lié au développement durable", "travail collaboratif"],
            must_avoid=["prototype ou produit fini présenté comme déjà existant", "logos SDG officiels non fournis", "tracks ou symboles inventés", "Demo Day présenté comme déjà en cours"],
        )
    elif eid in {"TI-OPP-004-V1", "TI-OPP-004-V2"}:
        variant = example.get("variant_id", 1)
        set_brief(
            brief,
            scene=(
                "Une équipe de jeunes adultes prépare la présentation d'une idée ou d'une jeune entreprise répondant à un problème social ou environnemental."
                if variant == 1 else
                "Une petite équipe affine ses supports de présentation et échange autour d'un concept de solution sociale ou environnementale."
            ),
            actors=["équipe de jeunes adultes, jusqu'à quatre personnes", "ordinateur portable", "croquis ou support de présentation abstrait"],
            action="présenter ou préparer une idée de projet ou une jeune entreprise à impact social ou environnemental",
            environment="espace de préparation ou de présentation générique, sans prétendre représenter la finale réelle",
            must_include=["porteur ou équipe de jeunes", "idée ou jeune entreprise", "problème social ou environnemental"],
            must_avoid=["prototype précis non confirmé", "jury présenté comme fait confirmé", "logo AACOSE", "drapeau national inventé", "promesse de financement"],
            uncertainties=["la scène ne représente pas nécessairement un finaliste ni la présentation continentale réelle"],
        )
    elif eid in {"TI-OPP-012-V1", "TI-OPP-012-V2"}:
        variant = example.get("variant_id", 1)
        set_brief(
            brief,
            main_subject="Chercheur préparant un article original en intelligence artificielle ou machine learning",
            scene=(
                "Un chercheur prépare un manuscrit de recherche original sur son ordinateur dans un espace de travail universitaire générique."
                if variant == 1 else
                "Deux chercheurs relisent et discutent un brouillon d'article scientifique autour d'un ordinateur et de documents de travail."
            ),
            actors=["chercheur ou chercheurs adultes", "ordinateur portable", "manuscrit en cours de préparation", "notes de recherche"],
            action="préparer et relire un article original en IA ou machine learning avant soumission",
            environment="espace de recherche universitaire générique, sans scène de conférence",
            must_include=["chercheur", "brouillon de document scientifique", "contexte IA ou machine learning"],
            must_avoid=["article présenté comme déjà accepté", "présentation en conférence déjà obtenue", "résultats ou équations inventés", "logo ou certificat"],
            factual_basis=["appel à soumettre des travaux de recherche originaux en IA et domaines associés", "format demandé de sept pages au style IJCAI"],
            uncertainties=["l'acceptation et la présentation éventuelle lors de l'événement ne sont pas encore acquises"],
        )
    elif eid == "TI-OPP-013-V2":
        set_brief(
            brief,
            scene="Un facilitateur conduit une démonstration participative tandis que des adultes échangent et contribuent dans un espace ouvert.",
            actors=["facilitateur adulte", "participants adultes", "support de démonstration neutre", "espace collaboratif ouvert"],
            action="animer une activité participative et encourager les échanges",
            must_include=["facilitation", "participation active", "interaction entre présentateur et participants"],
            must_avoid=["cours magistral imposé", "thème exact inventé", "cartes d'idées si elles ne sont pas visibles dans la scène", "logo ou texte lisible"],
        )
    elif eid in {"TI-OPP-017-V1", "TI-OPP-017-V2"}:
        variant = example.get("variant_id", 1)
        set_brief(
            brief,
            actors=(
                ["fondateur de startup", "investisseurs", "ordinateur ou écran avec pitch deck abstrait"]
                if variant == 1 else
                ["deux fondateurs de startup", "ordinateur portable avec diapositives abstraites"]
            ),
            action=(
                "présenter une startup en phase pré-seed ou seed à des investisseurs"
                if variant == 1 else
                "répéter et améliorer le pitch d'une startup avant les étapes de sélection"
            ),
            must_include=(
                ["fondateur de startup", "présentation orale", "investisseurs", "pitch deck"]
                if variant == 1 else
                ["deux fondateurs", "préparation du pitch", "support de présentation"]
            ),
            must_avoid=["prototype ou produit spécifique non confirmé", "logos SWEAT", "montants de financement inventés", "sélection ou victoire présentée comme déjà acquise", "texte lisible"],
        )
    elif eid in {"TI-OPP-019-V1", "TI-OPP-019-V2"}:
        variant = example.get("variant_id", 1)
        set_brief(
            brief,
            scene=(
                "Des fondateurs d'une startup spatiale africaine préparent un pitch deck sur un ordinateur dans un espace de travail neutre."
                if variant == 1 else
                "Une petite équipe d'une startup spatiale africaine répète la présentation de son entreprise et de son projet autour d'un ordinateur."
            ),
            actors=["fondateurs adultes", "ordinateur portable avec diapositives abstraites", "documents de présentation neutres"],
            action="préparer la présentation d'une entreprise et d'un projet du secteur spatial africain",
            environment="espace de travail générique, non assimilé à la conférence réelle",
            must_include=["startup du secteur spatial africain", "préparation d'un pitch deck", "équipe fondatrice"],
            must_avoid=["maquette de satellite ou de fusée non confirmée", "matériel spatial spécifique inventé", "logo NewSpace Africa", "présenter l'équipe comme finaliste déjà sélectionnée", "texte lisible"],
            uncertainties=["la technologie exacte de la startup n'est pas précisée", "seules cinq équipes seront sélectionnées pour pitcher en direct"],
        )

    # Final consistency pass: eliminate stale wording in fields inherited from v0.2.
    if eid == "TI-OPP-001-V1":
        brief["composition"] = "plan moyen centré sur l'étudiant et son ordinateur, avec quelques livres neutres en second plan ; aucun formulaire papier au premier plan"
    elif eid == "TI-OPP-003-V1":
        brief["composition"] = "plan moyen large, équipe et croquis de conception visibles sur la table, sans prototype"
    elif eid == "TI-OPP-004-V1":
        brief["composition"] = "équipe au premier plan, support de présentation abstrait en second plan, cadrage horizontal"
    elif eid == "TI-OPP-004-V2":
        brief["composition"] = "plan moyen horizontal à hauteur de table, équipe et croquis de conception visibles dans une même scène"
    elif eid in {"TI-OPP-005-V1", "TI-OPP-005-V2"}:
        brief["main_subject"] = "Jeunes innovateurs proposant une solution d'intelligence artificielle pour un défi africain"
    elif eid in {"TI-OPP-007-V1", "TI-OPP-007-V2"}:
        brief["main_subject"] = "Jeunes innovateurs élaborant une proposition scientifique ou technologique pour les secteurs énergétiques aval et intermédiaire"
        brief["composition"] = (
            "plan moyen sur les jeunes innovateurs et les croquis conceptuels disposés sur une table"
            if example.get("variant_id") == 1 else
            "vue trois-quarts de la planche de conception abstraite et de l'équipe qui l'examine"
        )
    elif eid in {"TI-OPP-008-V1", "TI-OPP-008-V2"}:
        brief["main_subject"] = "Stagiaires internationaux participant à un programme de stage dans plusieurs domaines technologiques annoncés"
        if example.get("variant_id") == 2:
            brief["actors_and_objects"] = [
                "deux stagiaires adultes",
                "ordinateur",
                "visualisations abstraites de données",
                "schémas techniques non spécifiques"
            ]
        brief["composition"] = (
            "plan moyen du stagiaire devant un ordinateur, avec visualisations abstraites en arrière-plan"
            if example.get("variant_id") == 1 else
            "plan moyen rapproché montrant deux stagiaires et leur poste de travail, avec les visualisations techniques en arrière-plan"
        )
    elif eid == "TI-OPP-009-V2":
        brief["actors_and_objects"] = [
            "deux développeurs adultes dans le même espace de travail",
            "coéquipier à distance visible dans une seule fenêtre d'appel",
            "ordinateur portable",
            "écran secondaire"
        ]
        brief["composition"] = "plan latéral, deux personnes au premier plan et une seule fenêtre d'appel secondaire en arrière-plan"
    elif eid == "TI-OPP-010-V1":
        brief["scene"] = "Une équipe multidisciplinaire travaille ensemble sur une démonstration logicielle d'IA et d'automatisation, avec des schémas abstraits de flux de travail sur un écran."
    elif eid == "TI-OPP-011-V2":
        brief["actors_and_objects"] = [
            "participant adulte",
            "ordinateur portable",
            "interface abstraite d'une session virtuelle"
        ]
        brief["must_include"] = [
            "participation à un atelier pratique à distance",
            "travail sur ordinateur",
            "test d'une démonstration d'IA"
        ]
        brief["must_avoid"] = [
            "logo Africoders",
            "drapeaux nationaux",
            "restriction géographique présentée comme résolue sans confirmation",
            "texte lisible"
        ]
    elif eid in {"TI-OPP-014-V1", "TI-OPP-014-V2"}:
        brief["main_subject"] = "Contributeur présentant et documentant un jeu de données africain"
        if example.get("variant_id") == 2:
            brief["actors_and_objects"] = [
                "deux contributeurs adultes",
                "ordinateur portable",
                "documents de provenance et de structure",
                "visualisation abstraite de données"
            ]
    elif eid == "TI-OPP-017-V2":
        brief["environment"] = "espace de travail professionnel générique utilisé pour préparer un pitch, sans scène de finale"
    elif eid in {"TI-OPP-018-V1", "TI-OPP-018-V2"}:
        brief["composition"] = (
            "plan moyen à hauteur des personnes, équipe et utilisateur en discussion autour d'une interface abstraite"
            if example.get("variant_id") == 1 else
            "plan moyen à hauteur des personnes, interface abstraite visible entre les participants"
        )
    elif eid in {"TI-OPP-019-V1", "TI-OPP-019-V2"}:
        brief["main_subject"] = "Fondateurs d'une startup spatiale africaine préparant la présentation de leur entreprise et de leur projet"
        brief["composition"] = (
            "plan trois-quarts sur l'équipe fondatrice et l'ordinateur affichant un pitch deck abstrait"
            if example.get("variant_id") == 1 else
            "vue légèrement plongeante sur les fondateurs réunis autour de l'ordinateur et de documents neutres"
        )

    return example


def main():
    if not SOURCE_ZIP.is_file():
        raise FileNotFoundError(SOURCE_ZIP)
    if OUTPUT_JSON.exists() or OUTPUT_ZIP.exists() or AUDIT_PATH.exists():
        raise FileExistsError("A v0.2.1 candidate output already exists; refusing to overwrite.")

    source_hash = hashlib.sha256(SOURCE_ZIP.read_bytes()).hexdigest()

    with zipfile.ZipFile(SOURCE_ZIP, "r") as source:
        pairs_doc, pairs_member = load_json_member(source, "visual_planning_pairs_pilot_v0.2.json")
        revised_doc = copy.deepcopy(pairs_doc)
        revised_doc["version"] = "0.2.1-candidate"
        revised_doc["created_at"] = "2026-12-28"
        revised_doc["change_log"] = [
            "Harmonisation des 40 cibles vers une illustration éditoriale 3D semi-réaliste.",
            "Corrections ciblées des exemples identifiés lors de l'audit complémentaire.",
            "Conservation des 20 fiches et des 40 identifiants d'exemples.",
            "Version candidate non approuvée pour entraînement avant revue humaine."
        ]
        revised_doc["examples"] = [revise_example(copy.deepcopy(x)) for x in revised_doc["examples"]]

        # Full structural validation before any output is written.
        top = {"visual_brief", "generation_prompt", "rendering_constraints"}
        brief_keys = {
            "main_subject", "scene", "actors_and_objects", "action", "environment",
            "composition", "visual_style", "mood_and_lighting", "color_palette",
            "must_include", "must_avoid", "factual_basis", "uncertainties"
        }
        render_keys = {"aspect_ratio", "text_policy", "logo_policy", "factual_policy"}
        list_fields = {"actors_and_objects", "must_include", "must_avoid", "factual_basis", "uncertainties"}
        ids = set()
        assert len(revised_doc["examples"]) == 40
        for e in revised_doc["examples"]:
            assert e["example_id"] not in ids, e["example_id"]
            ids.add(e["example_id"])
            t = e["target"]
            b = t["visual_brief"]
            r = t["rendering_constraints"]
            assert set(t) == top, e["example_id"]
            assert set(b) == brief_keys, e["example_id"]
            assert set(r) == render_keys, e["example_id"]
            assert all(isinstance(b[k], list) and all(isinstance(v, str) for v in b[k]) for k in list_fields)
            assert all(isinstance(b[k], str) for k in brief_keys - list_fields)
            assert r["aspect_ratio"] == "16:9"
            assert b["visual_style"] == CANONICAL_STYLE_FR
            assert len(t["generation_prompt"].strip()) >= 150
            assert "photograph" not in t["generation_prompt"].lower(), e["example_id"]

        # Write standalone JSON and rebuilt ZIP; preserve all unrelated source archive entries.
        serialized = json.dumps(revised_doc, ensure_ascii=False, indent=2) + "\n"
        OUTPUT_JSON.write_text(serialized, encoding="utf-8")

        audit_text = """# Text2Image v0.2.1 — candidate dataset audit

Date: 28 décembre 2026  
Statut: CANDIDAT — revue humaine obligatoire avant tout entraînement.

## Provenance
Cette version est dérivée de l'archive v0.2. L'archive et le JSON v0.2 originaux ne sont pas modifiés. Les 20 fiches sources et les 40 identifiants d'exemples sont conservés.

## Modifications incluses
- Uniformisation des 40 cibles vers le style « illustration éditoriale 3D semi-réaliste ».
- TI-OPP-001-V1/V2 : représentation d'une candidature en ligne, sans formulaire papier inventé.
- TI-OPP-005-V1/V2 : retrait des prototypes et des cas d'usage IA non confirmés ; scène recentrée sur la proposition et la discussion d'idées.
- TI-OPP-007-V1/V2 : représentation d'une proposition conceptuelle, sans prototype ni procédé énergétique précis.
- TI-OPP-003-V1/V2 : remplacement du prototype implicite par un concept entrepreneurial lié au développement durable.
- TI-OPP-004-V1/V2 : retrait du prototype et du jury non confirmés ; représentation d'une idée ou d'une jeune entreprise.
- TI-OPP-007-V1/V2 : représentation d'une proposition conceptuelle, sans prototype ni procédé énergétique précis.
- TI-OPP-008-V1/V2 : retrait de la maquette de satellite et des projets spécifiques attribués aux stagiaires.
- TI-OPP-012-V1/V2 : scène recentrée sur la préparation d'un article avant acceptation, sans conférence déjà acquise.
- TI-OPP-013-V2 : harmonisation des acteurs et objets avec la scène de démonstration participative.
- TI-OPP-015-V1/V2 : produit existant présenté comme produit, sans le qualifier de prototype.
- TI-OPP-016-V2 : cohérence entre scène de foyer, acteurs, objets et éléments obligatoires.
- TI-OPP-017-V1/V2 : retrait du prototype générique non nécessaire ; distinction entre pitch et répétition du pitch.
- TI-OPP-019-V1/V2 : préparation du pitch deck sans maquette technique ou équipement spatial inventé.
- TI-OPP-018-V1/V2 : technologie d'assistance conservée à un niveau générique, sans dispositif précis inventé.
- TI-OPP-020-V1/V2 : produit commercialisé explicite ; retrait du prototype ; distinction entre toutes les candidatures et le pitch réservé aux six finalistes.
- Contrôle final de cohérence des champs : retrait des mentions résiduelles de jury/prototype dans les compositions, correction du sujet principal et alignement des acteurs, objets et scènes pour les exemples concernés.
- TI-OPP-009-V2 : mention explicite du coéquipier à distance dans les acteurs et objets.
- TI-OPP-010-V1 : traduction de la scène en français pour respecter la langue du brief.
- TI-OPP-011-V2 : retrait du mentor des acteurs obligatoires dans la variante individuelle à distance.
- TI-OPP-014-V2 : acteurs corrigés pour une scène montrant deux contributeurs.
- TI-OPP-017-V2 : environnement de répétition du pitch distingué d'une scène de finale.
- TI-OPP-019-V1/V2 : sujet principal et composition alignés sur la préparation du pitch deck.

## Contrôles automatiques réalisés
- 40 exemples présents et identifiants uniques.
- Schéma JSON cible inchangé : clés supérieures, brief et contraintes de rendu conformes.
- Types de champs vérifiés.
- Ratio 16:9 présent pour tous les exemples.
- Un seul vocabulaire de style 3D éditorial appliqué aux briefs.
- Prompts de génération contrôlés pour exclure les termes de photographie.

## Limites et validation restante
Cette version est une proposition de correction, pas une validation humaine finale. Les 40 exemples doivent être relus avec leurs fiches sources, notamment les choix de décor et la distinction entre faits confirmés et décisions artistiques. Les faits des opportunités doivent être revalidés à la source avant publication ou candidature.

Le jeu de test TI-OPP-005/TI-OPP-020 a déjà servi au développement des prompts ; il ne constitue plus un test indépendant. Un nouveau jeu de test fondé sur des fiches jamais vues est nécessaire.

Aucun entraînement n'a été lancé avec cette version. L'adaptateur v0.2 reste inchangé.
"""
        AUDIT_PATH.write_text(audit_text, encoding="utf-8")

        opportunity_data, opportunity_member = load_json_member(source, "opportunities_pilot_v0.1.json")
        original_audit_matches = [n for n in source.namelist() if n.endswith("AUDIT_DATASET_V0.2.md")]
        original_audit_data = source.read(original_audit_matches[0]) if len(original_audit_matches) == 1 else b""

        with zipfile.ZipFile(OUTPUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as output:
            # Keep the candidate bundle unambiguous: original source fiches, new candidate
            # pairs, and both audit records. Do not bundle stale v0.2 derived briefs/prompts.
            output.writestr("opportunities_pilot_v0.1.json", source.read(opportunity_member))
            output.writestr("visual_planning_pairs_pilot_v0.2.1_candidate.json", serialized.encode("utf-8"))
            if original_audit_data:
                output.writestr("AUDIT_DATASET_V0.2.md", original_audit_data)
            output.writestr("AUDIT_DATASET_V0.2.1_CANDIDATE.md", audit_text.encode("utf-8"))
            output.writestr(
                "PROVENANCE_V0.2_ORIGINAL_SHA256.txt",
                (source_hash + "  text2image_visual_planner_pilot_v0.2.zip\n").encode("utf-8")
            )

    new_hash = hashlib.sha256(SOURCE_ZIP.read_bytes()).hexdigest()
    assert source_hash == new_hash, "Original v0.2 ZIP unexpectedly changed."

    print("CANDIDATE CREATED")
    print("JSON:", OUTPUT_JSON)
    print("ZIP:", OUTPUT_ZIP)
    print("AUDIT:", AUDIT_PATH)
    print("EXAMPLES:", len(revised_doc["examples"]))
    print("UNIQUE STYLES:", sorted({x["target"]["visual_brief"]["visual_style"] for x in revised_doc["examples"]}))
    print("SOURCE ZIP UNCHANGED:", source_hash == new_hash)
    print("OUTPUT SIZES:", OUTPUT_JSON.stat().st_size, OUTPUT_ZIP.stat().st_size)


if __name__ == "__main__":
    main()
