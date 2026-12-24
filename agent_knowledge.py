"""Approved editorial knowledge distilled from the two project knowledge banks.

The source files are recorded for provenance. The operational rules below are
the reviewed, executable subset of COMECE-AQUI.md.txt and Kit_Edicao_Luciana.zip.
No reference scripts are executed and no third source is consulted.
"""
from copy import deepcopy

KNOWLEDGE_SOURCES = (
    {"id":"manual-mestre","file":"COMECE-AQUI.md.txt","role":"normative","priority":1},
    {"id":"kit-edicao","file":"Kit_Edicao_Luciana.zip","role":"supporting","priority":2},
)

# Rules distilled from the manual's workflow and the kit's SKILL.md, study,
# inventory, plan example, validator notes and motion helper documentation.
EDITORIAL_METHOD = {
    "language": "pt-BR",
    "priority_order": [
        "current_user_brief", "latest_user_approval", "source_media_and_verified_transcript",
        "manual-mestre", "kit-edicao"
    ],
    "briefing": [
        "Identify audience, objective, format, duration limit, CTA and deliverable.",
        "Treat a folder of takes as one edit unless the user says otherwise.",
        "Ask only for information that blocks a safe, correct decision."
    ],
    "source_integrity": [
        "Inspect actual media metadata, rotation, frame rate, duration, audio and decode status.",
        "Preserve originals and approved versions; never overwrite or publish without authorization.",
        "Do not invent footage, speech, timecodes, numbers, evidence, testimonials, brands or assets.",
        "Distinguish sampled observations, documented facts, automatic transcripts and hypotheses.",
        "Do not claim unsampled frames, full audio or continuous motion were reviewed."
    ],
    "story": [
        "Build the hook from the actual source; organize context, explanation, proof/result and CTA.",
        "Keep complete spoken words and useful breaths; do not cut through word timestamps.",
        "Use B-roll only when it genuinely explains the spoken content and is available/verified.",
        "Do not copy source-reference brand assets, faces, text, claims or music."
    ],
    "composition": [
        "One idea and one emphasized word per block; normally 2-6 words and preferably no more than two lines.",
        "Keep eyes, mouth, hands and important UI clear; use negative space when subject isolation is not verified.",
        "Use a visual action only when it reveals, compares, orients, proves or closes an idea.",
        "Check text at phone size, accents, line breaks, clipping and safe areas."
    ],
    "audio_color": [
        "Original voice has priority; do not invent narration or music.",
        "Use only authorized music and sound assets; keep music below speech.",
        "Identify source color space before any LOG-to-Rec.709 transform and apply it only when justified.",
        "Keep graphics and logos outside footage LUT processing."
    ],
    "approval_delivery": [
        "For a new direction, approve three real keyframes (hook, middle, result) before a long render.",
        "A technical pass is not editorial approval; human approval remains required.",
        "Validate the actual master: dimensions, frame rate, duration, audio, decode, first/last frame and legibility.",
        "Never claim native 4K from an upscale or call a mockup a render."
    ],
    "plan_schema": {
        "cut": ["source", "start", "end"],
        "scene": ["headline", "supporting_image"],
        "motion": ["start", "end", "trigger", "intent", "action", "position", "entry_frames", "exit_frames", "sfx", "source"]
    }
}

AGENT_POLICY = {
    "language":"pt-BR",
    "preserve_originals":True,
    "never_publish_without_authorization":True,
    "never_execute_reference_scripts_automatically":True,
    "never_invent_footage_speech_numbers_or_evidence":True,
    "never_claim_uninspected_media_was_reviewed":True,
    "motion_default":False,
    "human_approval_required_for_new_direction":True,
    "approval_gates":["intent","visual_keyframes","motion_and_sound_if_requested","validated_master"],
    "source_of_truth_order":EDITORIAL_METHOD["priority_order"],
}
STATIC_EDITORIAL_DEFAULTS = {
    "enabled":True,"canvas":"9:16",
    "palette":{"background":"#090909","foreground":"#F5F5F5","accent":"#E32636","secondary":"#BDBDBD"},
    "presenter_priority":"high","support_images":"only_verified_relevant_assets",
    "paper_texture":"subtle","torn_paper_edges":True,"typography":"bold_editorial",
    "animation":"none","motion":False,
}

def get_agent_policy():
    return deepcopy(AGENT_POLICY)

def get_knowledge_sources():
    return deepcopy(KNOWLEDGE_SOURCES)

def get_editorial_method():
    return deepcopy(EDITORIAL_METHOD)

def get_static_editorial_defaults():
    return deepcopy(STATIC_EDITORIAL_DEFAULTS)

def build_system_rules():
    """Compact prompt payload shared by every planning agent."""
    return {
        "approved_sources": get_knowledge_sources(),
        "method": get_editorial_method(),
        "hard_policy": get_agent_policy(),
        "static_defaults": get_static_editorial_defaults(),
    }

def assert_motion_permission(*, explicitly_enabled=False):
    return bool(explicitly_enabled)
