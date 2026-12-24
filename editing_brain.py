"""Deterministic decision layer for Editor Pro's AI editing agents.

This module does not replace the language model. It defines the editing
contract, priorities and safety gates that the model and specialist agents
must follow. User-approved style and explicit motion permission always win.
"""
from copy import deepcopy


BRAIN_VERSION = "1.0.0"
SUPPORTED_STYLES = {"static"}


def build_editing_strategy(*, sources, durations, speech, visual, references,
                           instructions="", style="static",
                           motion_requested=False):
    """Build a validated strategy from inspected media and explicit choices."""
    if not isinstance(sources, list) or not sources:
        raise ValueError("At least one source video is required")
    if not isinstance(durations, list) or len(durations) != len(sources):
        raise ValueError("One inspected duration is required per source")
    if any(not isinstance(value, (int, float)) or value <= 0 for value in durations):
        raise ValueError("Source durations must be positive numbers")

    normalized_style = str(style).strip().lower()
    if normalized_style not in SUPPORTED_STYLES:
        raise ValueError("Unsupported style profile: " + normalized_style)

    motion_enabled = bool(motion_requested)
    profile = {
        "static": {
            "name": "static-editorial",
            "motion_enabled": False,
            "animation": "none",
            "visual_priority": "presenter-led editorial collage",
        }
    }[normalized_style]

    if motion_enabled:
        motion_policy = {
            "enabled": True,
            "permission": "explicit-user-or-job-flag",
            "scope": "motion overlays only; preserve source footage and speech",
            "note": "Motion may be planned only because this job explicitly enabled it.",
        }
    else:
        motion_policy = {
            "enabled": False,
            "permission": "not-granted",
            "scope": "no animated layers, camera moves or kinetic typography",
            "note": "Static is the default; no motion may be inferred from reference media.",
        }

    return {
        "version": BRAIN_VERSION,
        "objective": "Create a source-grounded edit that follows the approved brief.",
        "style": normalized_style,
        "style_profile": deepcopy(profile),
        "motion_policy": motion_policy,
        "source_inventory": [
            {"index": i, "duration": float(duration)}
            for i, duration in enumerate(durations)
        ],
        "decision_priorities": [
            "current_user_instructions",
            "latest_human_approval",
            "verified_source_media_and_transcript",
            "approved_project_knowledge",
            "reference_media_as_style_evidence_only",
        ],
        "evidence_rules": [
            "Never invent speech, facts, names, numbers, footage, assets or timecodes.",
            "Separate sampled visual observations from facts and hypotheses.",
            "Use reference media to learn visual technique, not to copy its claims or assets.",
            "Preserve the meaning and uncertainty of the original speech.",
            "Never cut through a spoken word or fabricate missing context.",
        ],
        "composition_rules": [
            "Keep the presenter and important gestures unobstructed.",
            "Use supporting visuals only when present and verified in the supplied material.",
            "Keep text concise, legible on a phone and within safe areas.",
            "Choose visual actions only when they clarify, compare, orient, prove or close an idea.",
        ],
        "approval_gates": [
            "editing_intent",
            "scene_plan",
            "visual_keyframes",
            "motion_and_sound_if_enabled",
            "validated_master",
            "human_editorial_approval",
        ],
        "input_summary": {
            "source_count": len(sources),
            "speech_available": bool(speech),
            "visual_evidence_available": bool(visual),
            "reference_evidence_available": bool(references),
            "user_instructions_present": bool(str(instructions).strip()),
        },
    }


def director_goal(strategy):
    """Return the system-level planning contract for the director agent."""
    motion = strategy["motion_policy"]
    motion_instruction = (
        "Motion is explicitly enabled for this job. You may propose motion "
        "ideas, but do not invent assets or claim they have been rendered."
        if motion["enabled"] else
        "Motion is disabled. Do not return motion layers, camera animation "
        "or kinetic typography."
    )
    return (
        "Create a source-grounded editing plan. Return a JSON object with: "
        "cuts (array of {source: integer, start: number, end: number}), "
        "rationale, scene_briefs (exactly one per cut, each with headline "
        "max 65 characters and supporting_image exactly 'none' unless an "
        "actual relevant asset is present in the supplied material), and "
        "sound_briefs. Keep all cut boundaries outside spoken words. "
        "Preserve original speech. Headlines must be supported by transcript. "
        "Preserve uncertainty around allegations and investigations. "
        "Do not invent footage, names, numbers, claims, visuals, timecodes "
        "or observations. Only describe sampled frames as sampled. "
        + motion_instruction
    )


def strategy_snapshot(strategy):
    """Return a defensive copy suitable for reports and downstream agents."""
    return deepcopy(strategy)
