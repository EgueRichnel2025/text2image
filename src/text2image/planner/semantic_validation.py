"""Deterministic consistency checks for generated visual plans.

These checks detect a narrow set of high-confidence contradictions. They do
not establish factual accuracy or replace a human review against the source.
"""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter
from typing import Any

_SEVERITY_ERROR = "error"
_SEVERITY_WARNING = "warning"

_SINGLE_ONLY_PHRASES = (
    "une seule personne",
    "une seule personne visible",
    "une personne seule",
    "un seul personnage",
    "un seul individu",
    "single person",
    "only one person",
    "one person only",
    "one adult participant",
    "one participant only",
    "single adult participant",
    "un seul participant",
    "une seule personne visible",
    "single individual",
    "one individual only",
    "one character only",
    "lone person",
    "one participant",
)
_GROUP_PHRASES = (
    "groupe",
    "equipe",
    "plusieurs personnes",
    "groupe de",
    "petit groupe",
    "collectif",
    "group",
    "small group",
    "group of",
    "team",
    "team of",
    "small team",
    "multiple people",
    "several people",
)
_MALE_TERMS = (
    "masculin",
    "masculine",
    "male",
    "homme",
    "hommes",
    "man",
    "men",
    "garcon",
    "garcons",
    "boy",
    "boys",
)
_FEMALE_TERMS = (
    "feminin",
    "feminine",
    "female",
    "femme",
    "femmes",
    "woman",
    "women",
    "fille",
    "filles",
    "girl",
    "girls",
)
_LOGO_POSITIVE_PATTERNS = (
    r"\binclude (the )?(official )?.{0,35}logo\b",
    r"\bshow (the )?(official )?.{0,35}logo\b",
    r"\bdepict (the )?(official )?.{0,35}logo\b",
    r"\bdisplay (the )?(official )?.{0,35}logo\b",
)
_LIGHTING_TERMS = (
    "lumiere",
    "eclairage",
    "lighting",
    "daylight",
    "soft light",
    "natural light",
    "harsh light",
    "ombre",
    "shadow",
    "crue",
    "diffuse",
)
_HARSH_LIGHT_TERMS = ("crue", "harsh light", "harsh lighting", "hard light", "hard lighting")
_SOFT_LIGHT_TERMS = (
    "soft light",
    "soft daylight",
    "natural light",
    "natural daylight",
    "lumiere douce",
    "lumiere naturelle",
    "diffuse",
)
_COMMON_BIGRAMS = {
    "a wide",
    "a specific",
    "a draft",
    "a stage",
    "and a",
    "and use",
    "as a",
    "in a",
    "in the",
    "do not",
    "of a",
    "of the",
    "on a",
    "on the",
    "the scene",
    "show a",
    "use a",
    "with a",
    "with the",
}


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", " ", decomposed.casefold()).strip()


def _contains_phrase(text: str, phrases: tuple[str, ...]) -> bool:
    normalized = f" {_normalize(text)} "
    return any(f" {_normalize(phrase)} " in normalized for phrase in phrases)


def _explicit_gender_markers(text: str) -> set[str]:
    tokens = set(_normalize(text).split())
    markers: set[str] = set()
    if tokens.intersection(_MALE_TERMS):
        markers.add("male")
    if tokens.intersection(_FEMALE_TERMS):
        markers.add("female")
    return markers


_SINGLE_ROLE_PATTERN = re.compile(
    r"\b(?:one person|single person|individual|individuel|individuelle|seul|seule|alone|solo|"
    r"developer|participant|candidate|student|personne|individu|developpeur|candidat|etudiant)\b"
)
_GROUP_ROLE_PATTERN = re.compile(r"\b(?:team|group|equipe|groupe|collectif)\b")

_FACT_STOPWORDS = {
    "les", "des", "une", "un", "dans", "avec", "pour", "par", "sur", "aux",
    "du", "de", "la", "le", "et", "ou", "a", "au", "en", "est", "sont",
    "qui", "que", "dont", "ce", "cette", "ces", "ses", "leur", "leurs", "il",
    "elle", "ils", "elles", "se", "son", "sa", "comme", "plus", "pas", "ne",
    "ni", "alors", "aussi", "selon", "chaque", "tout", "tous", "toute", "toutes",
    "jusqu", "jusque", "the", "a", "an", "and", "or", "in", "on", "at", "to",
    "from", "for", "with", "of", "that", "this", "are", "is", "be", "by", "as",
    "their", "its", "not", "do", "does", "did", "will", "can", "may",
}
_FACT_GENERIC_TOKENS = {
    "fiche", "source", "affiche", "affiches", "plusieurs", "information", "informations",
    "detail", "details", "annonce", "annonces", "annoncee", "annonces", "possible",
    "incluant", "propose", "proposee", "presente", "presentees",
}
_FACT_TOKEN_ALIASES = {
    "equipes": "equipe",
    "personnes": "personne",
    "individuel": "seul",
    "individuelle": "seul",
    "individuels": "seul",
    "individuelles": "seul",
    "seuls": "seul",
    "seule": "seul",
    "travail": "travaill",
    "travaille": "travaill",
    "travaillent": "travaill",
    "construisent": "constru",
    "construction": "constru",
    "presentation": "present",
    "presentent": "present",
    "commercialises": "commercial",
    "commercialise": "commercial",
    "commercialisant": "commercial",
    "produits": "produit",
    "residence": "resid",
    "residant": "resid",
    "resident": "resid",
    "residents": "resid",
    "australienne": "austral",
    "australie": "austral",
    "eligibilite": "eligib",
    "commerciale": "commercial",
    "demonstrable": "demonstr",
    "demonstration": "demonstr",
}
_GUIDANCE_ROLE_GROUPS = (
    ("mentor", "mentors", "mentoring", "mentorat", "mentoree"),
    (
        "guide", "guides", "guiding", "lead", "leads", "leading", "leader",
        "facilitator", "facilitators", "facilitateur", "facilitatrice", "facilitation",
        "animateur", "animatrice", "animer", "formateur", "formatrice", "formateurs",
        "trainer", "trainers", "instructor", "instructors", "teacher", "teachers",
        "tutor", "tutors", "coach", "coaches", "coaching",
    ),
    ("advisor", "adviser", "conseiller", "conseillere", "consultant", "consultante"),
    ("supervise", "supervisor", "supervises", "supervision", "encadre", "encadrant", "encadrement"),
)
_RESIDENCY_TERMS = (
    "resident", "residents", "residence", "residant", "residing", "domicilie", "domicilies",
)
_NATIONALITY_TERMS = (
    "ressortissant", "ressortissants", "national", "nationals", "nationalite", "citoyen",
    "citoyens", "citizen", "citizens", "citizenship",
)

# Explicit country/demonym groups for detecting invented national identity in
# image prompts. Regional terms such as "African" are intentionally excluded.
_COUNTRY_IDENTITY_GROUPS = (
    ("australia", "australia", "australie", "australian", "australians", "australien", "australienne"),
    ("benin", "benin", "beninese", "beninois", "beninoise"),
    ("united_states", "united states", "american", "americans"),
    ("united_kingdom", "united kingdom", "royaume uni", "scotland", "scottish", "ecosse", "british", "briton", "britons"),
    ("nigeria", "nigeria", "nigerian", "nigerians"),
    ("ghana", "ghana", "ghanaian", "ghanaians"),
    ("kenya", "kenya", "kenyan", "kenyans"),
    ("south_africa", "south africa", "south african", "south africans"),
    ("india", "india", "indian", "indians"),
    ("china", "china", "chinese"),
    ("germany", "germany", "german", "germans"),
    ("france", "france", "french"),
    ("canada", "canada", "canadian", "canadians"),
    ("japan", "japan", "japanese"),
    ("brazil", "brazil", "brazilian", "brazilians"),
    ("senegal", "senegal", "senegalese"),
    ("ivory_coast", "ivory coast", "ivorian", "ivorians"),
    ("morocco", "morocco", "moroccan", "moroccans"),
    ("egypt", "egypt", "egyptian", "egyptians"),
    ("ethiopia", "ethiopia", "ethiopian", "ethiopians"),
    ("rwanda", "rwanda", "rwandan", "rwandans"),
    ("uganda", "uganda", "ugandan", "ugandans"),
    ("mauritius", "mauritius", "maurice", "mauritian", "mauritians", "mauricien", "mauricienne", "mauriciens", "mauriciennes"),
)


def _country_identity_markers(text: str) -> set[str]:
    """Return country identities explicitly named in visible plan text."""
    normalized_text = _normalize(text)
    # Language names are not applicant nationalities when they describe text
    # or the language used in the image (e.g. "readable in French").
    normalized_text = re.sub(
        r"\b(?:in|en)\s+(?:the\s+)?(?:french|francais|francaise)\b",
        " ",
        normalized_text,
    )
    normalized_text = re.sub(
        r"\b(?:french|francais|francaise)\s+(?:text|language|caption|label|words|content)\b",
        " ",
        normalized_text,
    )
    normalized = f" {normalized_text} "
    return {
        group[0]
        for group in _COUNTRY_IDENTITY_GROUPS
        if any(f" {_normalize(term)} " in normalized for term in group[1:])
    }


def _coerce_source_record(source: dict[str, Any]) -> dict[str, Any]:
    """Unwrap structured source JSON embedded in planner model_input text.

    Some evaluation fixtures intentionally expose only the exact user prompt
    sent to the model. Extracting its FICHE SOURCE object lets the existing
    source-aware semantic checks use the same evidence without changing the
    model input or leaking any reviewer reference.
    """
    model_input = source.get("model_input")
    if not isinstance(model_input, str):
        return source
    marker = re.search(r"FICHE\s+SOURCE\s*:\s*", model_input, flags=re.IGNORECASE)
    if marker is None:
        return source
    payload = model_input[marker.end():].lstrip()
    try:
        record, _ = json.JSONDecoder().raw_decode(payload)
    except (json.JSONDecodeError, ValueError):
        return source
    return record if isinstance(record, dict) else source


def _source_applicant_identity_markers(text: str) -> set[str]:
    """Find country identities attached to applicant/person roles in a source.

    Country names used only for the study destination or host institution do
    not establish the applicants' nationality or identity.
    """
    roles = (
        "student", "students", "applicant", "applicants", "candidate", "candidates",
        "participant", "participants", "researcher", "researchers", "scholar", "scholars",
        "etudiant", "etudiants", "candidat", "candidats", "participante", "participants",
        "chercheur", "chercheurs", "citoyen", "citoyens", "ressortissant", "ressortissants",
    )
    role_regex = "|".join(map(re.escape, roles))
    markers: set[str] = set()
    for sentence in re.split(r"[.!?;]", text):
        normalized = _normalize(sentence)
        for group in _COUNTRY_IDENTITY_GROUPS:
            key, *terms = group
            for term in terms:
                country = _normalize(term)
                patterns = (
                    r"\b(?:" + role_regex + r")\s+" + re.escape(country) + r"\b",
                    r"\b" + re.escape(country) + r"\s+(?:" + role_regex + r")\b",
                    r"\b(?:" + role_regex + r")\b(?:\s+\w+){0,6}\s+"
                    r"(?:from|of|de|du|des|dont le|dont la)?\s*" + re.escape(country) + r"\b",
                    r"\b(?:citizen|citizens|citoyen|citoyens|national|nationals|ressortissant|ressortissants)"
                    r"\s+(?:of|from|de|du|des)\s+" + re.escape(country) + r"\b",
                )
                if any(re.search(pattern, normalized) for pattern in patterns):
                    markers.add(key)
                    break
    return markers


def _plan_applicant_identity_markers(text: str) -> set[str]:
    """Find country claims attached to a depicted applicant, not to a place.

    A campus in the United Kingdom is a location. A British student is an
    identity claim. This distinction prevents host-country references from
    being mistaken for nationality assignments.
    """
    roles = (
        "student", "students", "applicant", "applicants", "candidate", "candidates",
        "participant", "participants", "researcher", "researchers", "scholar", "scholars",
        "intern", "interns", "developer", "developers", "founder", "founders",
        "innovator", "innovators", "person", "people", "citizen", "citizens",
        "national", "nationals", "etudiant", "etudiants", "candidat", "candidats",
        "participant", "participants", "chercheur", "chercheurs", "citoyen", "citoyens",
        "ressortissant", "ressortissants", "stagiaire", "stagiaires",
    )
    role_regex = "|".join(map(re.escape, roles))
    markers: set[str] = set()
    for group in _COUNTRY_IDENTITY_GROUPS:
        key, *terms = group
        for term in terms:
            country = _normalize(term)
            patterns = (
                r"\b(?:" + role_regex + r")\b(?:\s+\w+){0,2}\s+" + re.escape(country) + r"\b",
                r"\b" + re.escape(country) + r"\s+(?:" + role_regex + r")\b",
                r"\b(?:citizen|citizens|citoyen|citoyens|national|nationals|ressortissant|ressortissants)"
                r"\s+(?:of|from|de|du|des)\s+" + re.escape(country) + r"\b",
                r"\b(?:residence|residency|residant|resident|residents)\s+(?:in|of|from|de|du|des|a|au|aux)\s+"
                + re.escape(country) + r"\b",
                r"\b" + re.escape(country) + r"\s+(?:residence|residency)\b",
            )
            if any(re.search(pattern, _normalize(text)) for pattern in patterns):
                markers.add(key)
                break
    return markers


def _grounding_tokens(text: str) -> set[str]:
    """Return conservative content tokens used for source-overlap alarms only."""
    tokens = _normalize(text).split()
    output: set[str] = set()
    for token in tokens:
        if len(token) < 3 or token in _FACT_STOPWORDS or token in _FACT_GENERIC_TOKENS:
            continue
        token = _FACT_TOKEN_ALIASES.get(token, token)
        if token.endswith("s") and len(token) > 4:
            token = token[:-1]
        output.add(token)
    return output


def _has_ambiguous_composition_alternative(text: str) -> bool:
    """Detect explicit person-vs-team alternatives in one plan field or prompt."""
    normalized = _normalize(text)
    if not normalized:
        return False
    for match in re.finditer(r"\b(?:or|ou)\b", normalized):
        left = normalized[max(0, match.start() - 90):match.start()]
        right = normalized[match.end():match.end() + 90]
        if (
            (_SINGLE_ROLE_PATTERN.search(left) and _GROUP_ROLE_PATTERN.search(right))
            or (_GROUP_ROLE_PATTERN.search(left) and _SINGLE_ROLE_PATTERN.search(right))
        ):
            return True
    return False


def _issue(code: str, severity: str, message: str, *fields: str) -> dict[str, Any]:
    return {
        "code": code,
        "severity": severity,
        "message": message,
        "fields": list(fields),
    }


def _as_text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return " ".join(item for item in value if isinstance(item, str))
    return ""


def validate_visual_plan_semantics(
    value: Any,
    *,
    source: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Return deterministic semantic consistency issues for a visual plan.

    Issues with severity ``error`` block the pipeline. ``warning`` issues are
    persisted for human review but do not prevent the factual-review stage.
    When supplied, ``source`` supports conservative source-overlap alarms for
    factual-basis claims, eligibility wording, actor relationships, and gender.
    These deterministic checks are not a semantic entailment model and never
    replace a human review against the original evidence.
    """
    if not isinstance(value, dict):
        return [_issue(
            "semantic_input_must_be_object",
            _SEVERITY_ERROR,
            "Semantic validation requires a parsed visual-plan object.",
        )]

    brief = value.get("visual_brief")
    rendering = value.get("rendering_constraints")
    prompt = _as_text(value.get("generation_prompt"))
    if not isinstance(brief, dict) or not isinstance(rendering, dict):
        return []  # Structural validation reports these contract failures first.

    issues: list[dict[str, Any]] = []
    brief_text = {
        "visual_brief.main_subject": _as_text(brief.get("main_subject")),
        "visual_brief.scene": _as_text(brief.get("scene")),
        "visual_brief.actors_and_objects": _as_text(brief.get("actors_and_objects")),
        "visual_brief.action": _as_text(brief.get("action")),
        "visual_brief.composition": _as_text(brief.get("composition")),
        "visual_brief.must_include": _as_text(brief.get("must_include")),
        "visual_brief.must_avoid": _as_text(brief.get("must_avoid")),
        "visual_brief.factual_basis": _as_text(brief.get("factual_basis")),
        "visual_brief.mood_and_lighting": _as_text(brief.get("mood_and_lighting")),
        "visual_brief.color_palette": _as_text(brief.get("color_palette")),
    }
    source_text = ""
    source_record: dict[str, Any] | None = None
    if source is not None:
        source_record = _coerce_source_record(source)
        source_text = " ".join(
            str(source_record.get(field, "") or "")
            for field in (
                "title", "description", "organizer", "location", "target_audience",
                "audience", "notes", "category", "application_status", "status",
                "start_date", "deadline",
            )
        )
        if not source_text:
            source_text = str(source.get("model_input", "") or "")

        # A factual_basis entry with no shared content terms is not demonstrably
        # grounded in the supplied record. This is a conservative alarm, not NLI.
        source_tokens = _grounding_tokens(source_text)
        unsupported_basis = []
        factual_basis = brief.get("factual_basis")
        if isinstance(factual_basis, list):
            for index, item in enumerate(factual_basis):
                if not isinstance(item, str):
                    continue
                claim_tokens = _grounding_tokens(item)
                if len(claim_tokens) >= 2 and not claim_tokens.intersection(source_tokens):
                    unsupported_basis.append(f"visual_brief.factual_basis[{index}]")
        if unsupported_basis:
            issues.append(_issue(
                "unanchored_factual_basis_claim",
                _SEVERITY_ERROR,
                (
                    "One or more factual_basis items have no shared key terms with the "
                    "source record. Remove them or rewrite them using source-supported facts."
                ),
                *unsupported_basis,
            ))

        # Do not infer a participant's country or nationality from an event's
        # online/worldwide scope. Only use a country identity when the source
        # record itself names that country/demonym.
        positive_identity_fields = {
            "visual_brief.main_subject": brief_text["visual_brief.main_subject"],
            "visual_brief.scene": brief_text["visual_brief.scene"],
            "visual_brief.actors_and_objects": brief_text["visual_brief.actors_and_objects"],
            "visual_brief.action": brief_text["visual_brief.action"],
            "visual_brief.environment": _as_text(brief.get("environment")),
            "visual_brief.composition": brief_text["visual_brief.composition"],
            "visual_brief.must_include": brief_text["visual_brief.must_include"],
            "visual_brief.factual_basis": brief_text["visual_brief.factual_basis"],
            "generation_prompt": prompt,
        }
        # Applicant identity must be grounded in the target-audience field,
        # not merely in the organizer or destination country. A scholarship
        # hosted in Mauritius does not make its applicants Mauritian.
        source_audience_text = " ".join(
            str(source_record.get(field, "") or "")
            for field in ("target_audience", "audience")
        ) if source_record is not None else ""
        if source_audience_text.strip():
            # Use audience wording only: country names elsewhere in the
            # description may refer to the host institution or destination.
            source_identity_text = source_audience_text
            source_country_markers = _source_applicant_identity_markers(source_identity_text)
        else:
            source_country_markers = _country_identity_markers(source_text)
        unsupported_country_fields = [
            field for field, text in positive_identity_fields.items()
            if _plan_applicant_identity_markers(text) - source_country_markers
        ]
        if unsupported_country_fields:
            issues.append(_issue(
                "unsupported_country_or_nationality_attribute",
                _SEVERITY_ERROR,
                (
                    "The visual plan assigns a country or nationality not named in the "
                    "source record. Remove the invented identity or use a neutral depiction."
                ),
                *unsupported_country_fields,
            ))

        # A residence restriction is not interchangeable with nationality or
        # citizenship. Preserve the exact eligibility concept stated by source.
        # Limit this check to fields that assert the subject's eligibility;
        # ordinary scene descriptions (e.g. a residential-looking room) are not
        # eligibility claims and must not trigger this rule.
        plan_eligibility_text = " ".join((
            brief_text["visual_brief.main_subject"],
            brief_text["visual_brief.scene"],
            brief_text["visual_brief.must_include"],
            brief_text["visual_brief.factual_basis"],
        ))
        normalized_plan_eligibility = _normalize(plan_eligibility_text)
        source_eligibility_text = " ".join((
            str(source_record.get("description", "") or ""),
            str(source_record.get("target_audience", "") or ""),
            str(source_record.get("audience", "") or ""),
        )) if source_record is not None else source_text
        source_has_nationality = _contains_phrase(source_eligibility_text, _NATIONALITY_TERMS)
        source_has_residency = _contains_phrase(source_eligibility_text, _RESIDENCY_TERMS)
        plan_has_residency = _contains_phrase(normalized_plan_eligibility, _RESIDENCY_TERMS)
        plan_has_nationality = _contains_phrase(normalized_plan_eligibility, _NATIONALITY_TERMS)
        eligibility_concept_changed = (
            source_has_nationality and not source_has_residency and plan_has_residency
        ) or (
            source_has_residency and not source_has_nationality and plan_has_nationality
        )
        if eligibility_concept_changed:
            issues.append(_issue(
                "residency_nationality_mismatch",
                _SEVERITY_ERROR,
                (
                    "The plan changes the source's eligibility concept between "
                    "nationality/citizenship and residence. Preserve the exact condition "
                    "stated by the source; do not substitute one for the other."
                ),
                "visual_brief.main_subject",
                "visual_brief.scene",
                "visual_brief.must_include",
                "visual_brief.factual_basis",
            ))

        # An open application must not be illustrated as though this specific
        # person has already received the award. Negative instructions in
        # must_avoid are deliberately excluded from the positive-claim scan.
        pending_application = (
            _contains_phrase(source_text, ("candidature", "candidatures", "application", "applications", "apply"))
            or bool(source_record and source_record.get("deadline"))
        )
        award_claim_patterns = (
            r"\brecevant (?:une|la) bourse\b",
            r"\bbourse (?:deja )?(?:accordee|attribuee)\b",
            r"\bbeneficiaire (?:de la|d une) bourse\b",
            r"\bscholarship recipient\b",
            r"\bhas received (?:a|the) scholarship\b",
            r"\bwas awarded (?:a|the) scholarship\b",
            r"\bawarded (?:a|the) scholarship\b",
            r"\brecipient of (?:a|the) scholarship\b",
        )
        award_claim_fields = {
            "visual_brief.main_subject": brief_text["visual_brief.main_subject"],
            "visual_brief.scene": brief_text["visual_brief.scene"],
            "visual_brief.action": brief_text["visual_brief.action"],
            "visual_brief.environment": _as_text(brief.get("environment")),
            "visual_brief.composition": brief_text["visual_brief.composition"],
            "visual_brief.must_include": brief_text["visual_brief.must_include"],
            "generation_prompt": prompt,
        }
        positive_award_claim_fields = []
        if pending_application:
            for field, text in award_claim_fields.items():
                normalized = _normalize(text)
                for pattern in award_claim_patterns:
                    match = re.search(pattern, normalized)
                    if match is None:
                        continue
                    clause = re.split(r"[.!?;]", normalized[:match.start()])[-1]
                    if re.search(r"\b(not|never|no|without|do not|ne pas|pas encore|sans)\b", clause):
                        continue
                    positive_award_claim_fields.append(field)
                    break
        if positive_award_claim_fields:
            issues.append(_issue(
                "unconfirmed_award_status",
                _SEVERITY_ERROR,
                (
                    "The source describes an application process, but the visual plan "
                    "depicts the subject as already receiving or holding the scholarship. "
                    "Show an applicant or a neutral study scene instead."
                ),
                *positive_award_claim_fields,
            ))

        # Do not invent mentoring/guidance relationships or additional social roles.
        plan_actor_text = " ".join((
            brief_text["visual_brief.main_subject"],
            brief_text["visual_brief.scene"],
            brief_text["visual_brief.actors_and_objects"],
            brief_text["visual_brief.action"],
            brief_text["visual_brief.composition"],
            prompt,
        ))
        unsupported_relationship_groups = [
            group for group in _GUIDANCE_ROLE_GROUPS
            if any(_contains_phrase(plan_actor_text, (term,)) for term in group)
            and not any(_contains_phrase(source_text, (term,)) for term in group)
        ]
        if unsupported_relationship_groups:
            actor_field_text = {
                "visual_brief.main_subject": brief_text["visual_brief.main_subject"],
                "visual_brief.scene": brief_text["visual_brief.scene"],
                "visual_brief.actors_and_objects": brief_text["visual_brief.actors_and_objects"],
                "visual_brief.action": brief_text["visual_brief.action"],
                "visual_brief.composition": brief_text["visual_brief.composition"],
                "generation_prompt": prompt,
            }
            affected_fields = [
                field for field, text in actor_field_text.items()
                if any(
                    _contains_phrase(text, (term,))
                    for group in unsupported_relationship_groups
                    for term in group
                )
            ]
            issues.append(_issue(
                "unsupported_actor_relationship",
                _SEVERITY_ERROR,
                (
                    "The plan introduces a guide, mentor, trainer or similar relationship "
                    "that is not stated in the source. Depict only source-supported roles."
                ),
                *(affected_fields or ["visual_brief.actors_and_objects"]),
            ))

    # A gender-specific depiction is an explicit demographic assertion.
    # Keep it out of the image plan unless the source itself states it.
    plan_gender_fields = {
        field: _explicit_gender_markers(text)
        for field, text in brief_text.items()
        if text
    }
    plan_gender_fields["generation_prompt"] = _explicit_gender_markers(prompt)
    plan_gender = set().union(*plan_gender_fields.values()) if plan_gender_fields else set()
    if source is not None:
        source_gender = _explicit_gender_markers(source_text)
        unsupported_gender = sorted(plan_gender - source_gender)
        if unsupported_gender:
            affected_fields = [
                field for field, markers in plan_gender_fields.items()
                if markers.intersection(unsupported_gender)
            ]
            issues.append(_issue(
                "unsupported_gender_attribute",
                _SEVERITY_ERROR,
                (
                    "The plan assigns a gender not stated in the source; "
                    "use a gender-neutral depiction."
                ),
                *affected_fields,
            ))

    # The model contract requires an English-only generation prompt.
    french_prompt_markers = (
        "creez",
        "creer",
        "utilisez",
        "utiliser",
        "aucun",
        "aucune",
        "lumiere",
        "equipe",
        "candidat",
        "candidature",
        "environnement",
        "evitez",
        "sans logo",
        "texte lisible",
    )
    normalized_prompt_for_language = _normalize(prompt)
    language_markers = [
        marker for marker in french_prompt_markers
        if f" {_normalize(marker)} " in f" {normalized_prompt_for_language} "
    ]
    if len(language_markers) >= 2:
        issues.append(_issue(
            "generation_prompt_must_be_english",
            _SEVERITY_ERROR,
            "The generation_prompt must be written in English only.",
            "generation_prompt",
        ))

    # Positive readable-text/caption instructions conflict with a no-text rendering policy.
    text_policy = _as_text(rendering.get("text_policy"))
    normalized_text_policy = _normalize(text_policy)
    policy_forbids_readable_text = any(
        phrase in normalized_text_policy
        for phrase in ("no readable text", "no text", "aucun texte lisible", "sans texte lisible")
    )
    positive_text_patterns = (
        r"\b(readable|legible|visible)\s+(?:[a-z]+\s+){0,2}"
        r"(text|caption|label|words|documents?|data|forms?|interfaces?|screens?|content)\b",
        r"\b(add|include|show|display)\s+(a\s+)?(caption|label|title)\b",
        r"\b(documents?|data|forms?|interfaces?|screens?)\s+(?:must\s+be\s+)?(readable|legible)\b",
        r"\b(?:keep|make|ensure|render)\s+(?:the\s+)?(?:text|documents?|data|forms?|interfaces?|screens?)\s+(?:readable|legible)\b",
    )
    requests_readable_text = False
    for pattern in positive_text_patterns:
        for match in re.finditer(pattern, normalized_prompt_for_language):
            # Consider only nearby wording so an earlier negative instruction
            # cannot mask a later positive request joined with "and".
            prefix = normalized_prompt_for_language[:match.start()]
            clause = re.split(r"[.!?;]", prefix)[-1]
            if pattern == positive_text_patterns[-1]:
                # This pattern begins with a positive imperative such as
                # "keep the text readable"; inspect only its immediate prefix.
                clause = clause[-28:]
            is_negative = bool(re.search(
                r"\b(do not|dont|avoid|without|no|exclude|excluding)\b",
                clause,
            ))
            if is_negative:
                continue
            requests_readable_text = True
            break
        if requests_readable_text:
            break
    if policy_forbids_readable_text and requests_readable_text:
        issues.append(_issue(
            "prompt_requests_readable_text_conflicts_with_policy",
            _SEVERITY_ERROR,
            "The English prompt requests readable text while the rendering policy forbids it.",
            "generation_prompt",
            "rendering_constraints.text_policy",
        ))

    # Required logos cannot be generated inside the image when the rendering
    # contract reserves logos for a separate compositing step.
    must_include = brief.get("must_include")
    required_logo_items = [
        item for item in must_include
        if isinstance(item, str) and _contains_phrase(item, ("logo", "logotype", "embleme"))
    ] if isinstance(must_include, list) else []
    logo_policy = _as_text(rendering.get("logo_policy"))
    text_policy = _as_text(rendering.get("text_policy"))
    normalized_prompt = _normalize(prompt)
    prompt_requests_logo = False
    for pattern in _LOGO_POSITIVE_PATTERNS:
        for match in re.finditer(pattern, normalized_prompt):
            prefix = normalized_prompt[max(0, match.start() - 18):match.start()].strip()
            if not re.search(r"(?:do not|dont|avoid|without|no)$", prefix):
                prompt_requests_logo = True
                break
        if prompt_requests_logo:
            break
    normalized_logo_policy = _normalize(logo_policy)
    normalized_text_policy = _normalize(text_policy)
    logo_is_added_separately = bool(re.search(
        r"\b(?:added|add|composited|compositing|inserted|placed)\b.{0,80}"
        r"\b(?:afterward|after|separate|separately)\b|"
        r"\b(?:separate|separately)\b.{0,80}\b(?:logo|logos|compositing)\b",
        normalized_logo_policy,
    ))
    text_policy_excludes_logos = bool(re.search(
        r"\b(?:no|without|exclude|excluding)\b.{0,100}\b(?:logo|logos|logotypes)\b|"
        r"\b(?:sans|aucun|aucune)\b.{0,60}\b(?:logo|logos)\b",
        normalized_text_policy,
    ))
    policy_separates_logos = logo_is_added_separately or text_policy_excludes_logos
    logo_positive_fields = {
        field: text
        for field, text in {
            "visual_brief.main_subject": brief_text["visual_brief.main_subject"],
            "visual_brief.scene": brief_text["visual_brief.scene"],
            "visual_brief.actors_and_objects": brief_text["visual_brief.actors_and_objects"],
            "visual_brief.action": brief_text["visual_brief.action"],
            "visual_brief.environment": _as_text(brief.get("environment")),
            "visual_brief.composition": brief_text["visual_brief.composition"],
            "visual_brief.must_include": brief_text["visual_brief.must_include"],
        }.items()
        if _contains_phrase(text, ("logo", "logos", "logotype", "embleme", "branding"))
    }
    if (required_logo_items or logo_positive_fields) and policy_separates_logos:
        logo_fields = sorted(set(logo_positive_fields) | ({"visual_brief.must_include"} if required_logo_items else set()))
        issues.append(_issue(
            "required_logo_conflicts_with_rendering_policy",
            _SEVERITY_ERROR,
            (
                "A logo is listed as a positive visual element even though generated logos "
                "are prohibited and official marks are added separately."
            ),
            *logo_fields,
            "rendering_constraints.logo_policy",
            "rendering_constraints.text_policy",
        ))
    elif prompt_requests_logo and policy_separates_logos:
        issues.append(_issue(
            "prompt_logo_conflicts_with_rendering_policy",
            _SEVERITY_ERROR,
            (
                "The English prompt requests a logo although the rendering policy "
                "excludes generated logos."
            ),
            "generation_prompt",
            "rendering_constraints.logo_policy",
            "rendering_constraints.text_policy",
        ))

    # An explicit "person OR team" leaves the image composition undecided even
    # when the brief and prompt repeat the same alternative. Block that ambiguity.
    composition_fields = {
        "visual_brief.main_subject": brief_text["visual_brief.main_subject"],
        "visual_brief.scene": brief_text["visual_brief.scene"],
        "visual_brief.actors_and_objects": brief_text["visual_brief.actors_and_objects"],
        "visual_brief.action": brief_text["visual_brief.action"],
        "visual_brief.composition": brief_text["visual_brief.composition"],
        "visual_brief.must_include": brief_text["visual_brief.must_include"],
        "generation_prompt": prompt,
    }
    ambiguous_composition_fields = [
        field for field, text in composition_fields.items()
        if _has_ambiguous_composition_alternative(text)
    ]
    if ambiguous_composition_fields:
        issues.append(_issue(
            "ambiguous_composition_cardinality",
            _SEVERITY_ERROR,
            (
                "The plan leaves the visible cast undecided between an individual "
                "and a team; choose one composition and state the visible count."
            ),
            *ambiguous_composition_fields,
        ))

    # Catch the most consequential scene mismatch: a one-person-only brief
    # paired with a group prompt, or the reverse.
    brief_single_only = any(
        _contains_phrase(brief_text[field], _SINGLE_ONLY_PHRASES)
        for field in (
            "visual_brief.scene",
            "visual_brief.actors_and_objects",
            "visual_brief.composition",
            "visual_brief.must_include",
        )
    )
    brief_group = any(
        _contains_phrase(brief_text[field], _GROUP_PHRASES)
        for field in (
            "visual_brief.scene",
            "visual_brief.actors_and_objects",
            "visual_brief.composition",
            "visual_brief.must_include",
        )
    )
    prompt_single_only = _contains_phrase(prompt, _SINGLE_ONLY_PHRASES)
    prompt_group = _contains_phrase(prompt, _GROUP_PHRASES)
    if not ambiguous_composition_fields and (
        (brief_single_only and prompt_group) or (brief_group and prompt_single_only)
    ):
        issues.append(_issue(
            "composition_prompt_cardinality_conflict",
            _SEVERITY_ERROR,
            (
                "The brief and English prompt disagree on whether the scene shows "
                "one person or a group."
            ),
            "visual_brief.scene",
            "visual_brief.actors_and_objects",
            "visual_brief.composition",
            "generation_prompt",
        ))

    # Lighting descriptors belong in mood_and_lighting, not color_palette.
    palette = brief_text["visual_brief.color_palette"]
    if _contains_phrase(palette, _LIGHTING_TERMS):
        issues.append(_issue(
            "lighting_descriptor_in_color_palette",
            _SEVERITY_ERROR,
            "Move lighting descriptions from color_palette to mood_and_lighting.",
            "visual_brief.color_palette",
            "visual_brief.mood_and_lighting",
        ))

    brief_lighting = " ".join((
        brief_text["visual_brief.mood_and_lighting"],
        brief_text["visual_brief.color_palette"],
    ))
    brief_is_harsh = _contains_phrase(brief_lighting, _HARSH_LIGHT_TERMS)
    brief_is_soft = _contains_phrase(brief_lighting, _SOFT_LIGHT_TERMS)
    prompt_is_harsh = _contains_phrase(prompt, _HARSH_LIGHT_TERMS)
    prompt_is_soft = _contains_phrase(prompt, _SOFT_LIGHT_TERMS)
    if (brief_is_harsh and prompt_is_soft) or (brief_is_soft and prompt_is_harsh):
        issues.append(_issue(
            "lighting_description_conflict",
            _SEVERITY_WARNING,
            "The brief and English prompt use conflicting lighting directions.",
            "visual_brief.mood_and_lighting",
            "visual_brief.color_palette",
            "generation_prompt",
        ))

    # Remove repetitive exact bigrams such as "readable text ... readable text".
    prompt_tokens = _normalize(prompt).split()
    bigrams = [" ".join(prompt_tokens[index:index + 2]) for index in range(len(prompt_tokens) - 1)]
    repeated = sorted(
        phrase for phrase, count in Counter(bigrams).items()
        if count > 1 and phrase not in _COMMON_BIGRAMS
    )
    if repeated:
        issues.append(_issue(
            "repeated_prompt_phrases",
            _SEVERITY_WARNING,
            f"The English prompt repeats phrase(s): {', '.join(repeated[:5])}.",
            "generation_prompt",
        ))

    return issues
