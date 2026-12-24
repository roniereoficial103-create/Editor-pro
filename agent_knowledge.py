"""Central knowledge policy for the Editor Pro agents.

The only approved editorial knowledge sources for this project are:
1. COMECE-AQUI.md (the self-contained master manual)
2. Kit_Edicao_Luciana.zip (the companion kit: SKILL.md, study, inventory,
   plan schema, and optional helper scripts)

This module records provenance and hard constraints. It does not execute
scripts from the kit, fetch the linked Drive folder, or treat reference media
as factual evidence for a new client's edit.
"""

from copy import deepcopy

KNOWLEDGE_SOURCES = (
    {
        "id": "manual-mestre",
        "file": "COMECE-AQUI.md.txt",
        "role": "normative",
        "priority": 1,
        "use": "briefing, source inspection, story, timeline, composition, "
               "color, audio, approval gates, export and delivery",
    },
    {
        "id": "kit-edicao",
        "file": "Kit_Edicao_Luciana.zip",
        "role": "supporting",
        "priority": 2,
        "use": "SKILL.md, study, inventory, example plan, optional validator "
               "and motion helper functions",
    },
)

AGENT_POLICY = {
    "language": "pt-BR",
    "preserve_originals": True,
    "never_publish_without_authorization": True,
    "never_execute_reference_scripts_automatically": True,
    "never_invent_footage_speech_numbers_or_evidence": True,
    "never_claim_uninspected_media_was_reviewed": True,
    "motion_default": False,
    "human_approval_required_for_new_direction": True,
    "approval_gates": (
        "intent",
        "visual_keyframes",
        "motion_and_sound_if_requested",
        "validated_master",
    ),
    "source_of_truth_order": (
        "current_user_brief",
        "latest_user_approval",
        "source_media_and_verified_transcript",
        "manual-mestre",
        "kit-edicao",
    ),
}

STATIC_EDITORIAL_DEFAULTS = {
    "enabled": True,
    "canvas": "9:16",
    "palette": {
        "background": "#090909",
        "foreground": "#F5F5F5",
        "accent": "#E32636",
        "secondary": "#BDBDBD",
    },
    "presenter_priority": "high",
    "support_images": "monochrome_when_relevant_and_available",
    "paper_texture": "subtle",
    "torn_paper_edges": True,
    "typography": "bold_editorial",
    "animation": "none",
    "motion": False,
}


def get_agent_policy():
    """Return a defensive copy for agent prompts and runtime checks."""
    return deepcopy(AGENT_POLICY)


def get_knowledge_sources():
    """Return the two approved sources, in precedence order."""
    return deepcopy(KNOWLEDGE_SOURCES)


def get_static_editorial_defaults():
    """Return the approved static visual defaults."""
    return deepcopy(STATIC_EDITORIAL_DEFAULTS)


def assert_motion_permission(*, explicitly_enabled=False):
    """Prevent motion generation unless the current job opts in explicitly."""
    if not explicitly_enabled:
        return False
    return True
