import json
import re
from copy import deepcopy


PACK_VERSION = "1.0.0"

RULES = [
    {
        "rule_id": "HMQL-001",
        "failure_mode": "stale_project_reference",
        "name": "Stale project reference",
        "rule": "A task must not depend on an old project name, retired initiative, outdated milestone, or superseded card unless the task states why that reference is still current.",
        "source_signal_required": "Current canonical project name, active milestone, or dated source note showing the reference is still valid.",
        "review_question": "Would a contributor know this is current without private context or memory of old discussions?",
        "fix_pattern": "Replace stale labels with the active project identifier and include a public or sanitized dated source signal.",
        "severity": "high",
    },
    {
        "rule_id": "HMQL-002",
        "failure_mode": "missing_source_signal",
        "name": "Missing source signal",
        "rule": "A task must identify the sanitized source signal that justifies why the task exists now.",
        "source_signal_required": "A public link, sanitized issue reference, dated observation, user request summary, or explicit data signal.",
        "review_question": "Can a reviewer trace the task to evidence without asking the writer where it came from?",
        "fix_pattern": "Add a concise source signal with date, origin type, and the specific observation that triggered the task.",
        "severity": "high",
    },
    {
        "rule_id": "HMQL-003",
        "failure_mode": "unclear_deliverable",
        "name": "Unclear deliverable",
        "rule": "A task must state the concrete artifact, acceptance standard, and submission format expected from the contributor.",
        "source_signal_required": "Deliverable type, required fields, output format, and completion criteria.",
        "review_question": "Could two qualified contributors produce incompatible outputs and both think they complied?",
        "fix_pattern": "Name the artifact, define done, and specify the exact format reviewers will inspect.",
        "severity": "high",
    },
    {
        "rule_id": "HMQL-004",
        "failure_mode": "duplicated_or_already_shipped_risk",
        "name": "Duplicate or already-shipped risk",
        "rule": "A task must check whether equivalent work already exists, is already shipped, or is actively assigned before issuing new work.",
        "source_signal_required": "Sanitized search result, existing artifact check, open-card check, or explicit gap against prior work.",
        "review_question": "Is the task clearly incremental instead of asking the network to rediscover completed work?",
        "fix_pattern": "State what was checked, what exists, and the precise remaining gap this task should close.",
        "severity": "medium",
    },
    {
        "rule_id": "HMQL-005",
        "failure_mode": "ambiguous_evidence",
        "name": "Ambiguous evidence",
        "rule": "A task must distinguish evidence, inference, and open uncertainty so contributors do not treat guesses as facts.",
        "source_signal_required": "Evidence list with labels for observed facts, inferred claims, and unknowns.",
        "review_question": "Can a reviewer see which claims are proven and which are hypotheses to test?",
        "fix_pattern": "Convert vague claims into labeled evidence bullets and make the requested validation explicit.",
        "severity": "medium",
    },
    {
        "rule_id": "HMQL-006",
        "failure_mode": "overbroad_scope",
        "name": "Overbroad scope",
        "rule": "A task must be small enough for one contributor to complete and for one reviewer to evaluate against bounded criteria.",
        "source_signal_required": "Specific scope boundary, excluded areas, and expected depth or sample size.",
        "review_question": "Can this be completed without turning into strategy, implementation, and research all at once?",
        "fix_pattern": "Narrow the task to one decision, one artifact, one subsystem, or a named sample set.",
        "severity": "high",
    },
    {
        "rule_id": "HMQL-007",
        "failure_mode": "unreviewable_collaboration_ask",
        "name": "Unreviewable collaboration ask",
        "rule": "A task asking for collaboration must still produce a reviewable artifact rather than asking for vague help, brainstorming, or discussion.",
        "source_signal_required": "Named collaboration role, reviewable output, and decision or artifact produced by the collaboration.",
        "review_question": "Can the work be accepted or rejected from the submitted artifact alone?",
        "fix_pattern": "Turn the collaboration into a concrete artifact such as a decision log, annotated critique, or merged checklist.",
        "severity": "medium",
    },
    {
        "rule_id": "HMQL-008",
        "failure_mode": "missing_pft_value_rationale",
        "name": "Missing PFT value rationale",
        "rule": "A task must explain why completing it creates PFT-network value, not just why it is interesting or operationally convenient.",
        "source_signal_required": "Value path tied to network quality, routing accuracy, contributor trust, useful public knowledge, or measurable adoption.",
        "review_question": "Would the task still look worth funding after removing internal urgency language?",
        "fix_pattern": "Add a one-sentence value rationale connecting the output to network benefit and review utility.",
        "severity": "high",
    },
    {
        "rule_id": "HMQL-009",
        "failure_mode": "wrong_contributor_archetype",
        "name": "Wrong contributor archetype",
        "rule": "A task must match the requested work to the contributor archetype best suited to execute it.",
        "source_signal_required": "Required skills, expected judgment type, and contributor archetype label.",
        "review_question": "Is the task routed to the person type most likely to produce a strong answer on the first pass?",
        "fix_pattern": "State the contributor archetype and adjust the task so the required skill, evidence, and output fit that archetype.",
        "severity": "medium",
    },
    {
        "rule_id": "HMQL-010",
        "failure_mode": "user_facing_privacy_leakage",
        "name": "User-facing privacy leakage",
        "rule": "A task must not expose private user details, credentials, internal hostnames, raw conversation snippets, or identifying operational context.",
        "source_signal_required": "Sanitized source summary with private identifiers removed or generalized.",
        "review_question": "Could this card be shown to a public contributor without revealing who, where, or how the private request originated?",
        "fix_pattern": "Replace private specifics with role-safe descriptions, public identifiers, or synthetic examples that preserve the work objective.",
        "severity": "critical",
    },
]

REWRITES = [
    {
        "rewrite_id": "HMRW-001",
        "primary_rule_id": "HMQL-001",
        "failure_mode": "stale_project_reference",
        "before": "Update the old routing dashboard plan from last quarter so it matches the new cards.",
        "after": "Create a one-page update note for the active Hive Mind routing-quality lint pack, using the current sanitized card-generation checklist as the source signal dated 2026-05-01. Deliver Markdown with sections for changed assumptions, still-valid prior references, and removed stale labels.",
        "why_fixed": "The rewrite replaces the old unnamed project reference with the active artifact and requires a dated source signal.",
    },
    {
        "rewrite_id": "HMRW-002",
        "primary_rule_id": "HMQL-002",
        "failure_mode": "missing_source_signal",
        "before": "Make a task about bad task routing because we keep seeing it happen.",
        "after": "Draft three lint checks from the sanitized source signal: reviewer notes dated 2026-05-01 found repeated task cards without evidence links. Deliver a JSON list with check_id, failure_mode, evidence_prompt, and reviewer_action.",
        "why_fixed": "The rewrite states why the task exists now and gives the reviewer a traceable sanitized origin.",
    },
    {
        "rewrite_id": "HMRW-003",
        "primary_rule_id": "HMQL-003",
        "failure_mode": "unclear_deliverable",
        "before": "Improve the card so contributors understand it better.",
        "after": "Rewrite one task card into an issuance-ready network task. Submit Markdown with exactly four headings: Source Signal, Contributor Fit, Deliverable, and Acceptance Test. The task is complete only if each heading has two or fewer concise bullets.",
        "why_fixed": "The rewrite names the artifact, structure, and acceptance standard.",
    },
    {
        "rewrite_id": "HMRW-004",
        "primary_rule_id": "HMQL-004",
        "failure_mode": "duplicated_or_already_shipped_risk",
        "before": "Research whether we need another task-quality checklist.",
        "after": "Compare the proposed task-quality checklist against the sanitized existing checklist index. Deliver a gap table with columns for existing_check, proposed_check, overlap_level, and net_new_gap. Only recommend a new task if at least one net-new gap remains.",
        "why_fixed": "The rewrite requires an existing-work check and defines the incremental gap.",
    },
    {
        "rewrite_id": "HMRW-005",
        "primary_rule_id": "HMQL-005",
        "failure_mode": "ambiguous_evidence",
        "before": "The recent failures prove contributors do not understand quality, so write a stronger card.",
        "after": "Separate observed evidence from inference for three sanitized routing failures. Deliver a table with rows labeled observed_fact, inference, uncertainty, and validation_needed, then propose one task-card sentence that only claims what the evidence supports.",
        "why_fixed": "The rewrite prevents an unsupported conclusion from being treated as fact.",
    },
    {
        "rewrite_id": "HMRW-006",
        "primary_rule_id": "HMQL-006",
        "failure_mode": "overbroad_scope",
        "before": "Fix Hive Mind task creation, contributor matching, incentives, review process, and privacy.",
        "after": "Define the privacy lint section only for pre-issuance Hive Mind task cards. Deliver five checks that detect user-facing leakage, with one bad example and one corrected example for each check. Exclude incentive design, reviewer staffing, and routing algorithms.",
        "why_fixed": "The rewrite narrows the task to one bounded artifact and explicitly excludes adjacent work.",
    },
    {
        "rewrite_id": "HMRW-007",
        "primary_rule_id": "HMQL-007",
        "failure_mode": "unreviewable_collaboration_ask",
        "before": "Work with someone from the network to figure out what the card should say.",
        "after": "Pair with one reviewer archetype to produce a decision log for a single task card. Submit the final card plus a five-row decision log covering disputed wording, chosen wording, rationale, evidence used, and unresolved risk.",
        "why_fixed": "The rewrite turns collaboration into a concrete artifact that can be reviewed asynchronously.",
    },
    {
        "rewrite_id": "HMRW-008",
        "primary_rule_id": "HMQL-008",
        "failure_mode": "missing_pft_value_rationale",
        "before": "Make this lint pack because it would be useful for operations.",
        "after": "Create a lint-pack task that explains its PFT value path: better pre-issuance task quality should reduce wasted contributor effort and improve reviewer trust. Deliver one value-rationale sentence plus three measurable review signals the network can reuse.",
        "why_fixed": "The rewrite connects the work to network value instead of internal convenience.",
    },
    {
        "rewrite_id": "HMRW-009",
        "primary_rule_id": "HMQL-009",
        "failure_mode": "wrong_contributor_archetype",
        "before": "Ask a growth contributor to audit the Python validator and rewrite the rules.",
        "after": "Route the Python validator audit to a quality-engineering contributor archetype. Deliver a test matrix covering uniqueness, coverage, required fields, deterministic ordering, and privacy-safe fixture checks. Exclude market-positioning copy.",
        "why_fixed": "The rewrite matches technical validation work to the contributor type with the right skill profile.",
    },
    {
        "rewrite_id": "HMRW-010",
        "primary_rule_id": "HMQL-010",
        "failure_mode": "user_facing_privacy_leakage",
        "before": "Use the requester's private chat and server details to explain why this task matters.",
        "after": "Use a sanitized source summary: a requester observed routing failures in recent task cards. Deliver a privacy-safe task rationale that removes names, credentials, infrastructure details, raw chat text, and private operational context while preserving the quality-improvement objective.",
        "why_fixed": "The rewrite removes private context and keeps only the public-safe task objective.",
    },
]

REQUIRED_RULE_FIELDS = {
    "rule_id",
    "failure_mode",
    "name",
    "rule",
    "source_signal_required",
    "review_question",
    "fix_pattern",
    "severity",
}
REQUIRED_REWRITE_FIELDS = {
    "rewrite_id",
    "primary_rule_id",
    "failure_mode",
    "before",
    "after",
    "why_fixed",
}
EXPECTED_FAILURE_MODES = [
    "stale_project_reference",
    "missing_source_signal",
    "unclear_deliverable",
    "duplicated_or_already_shipped_risk",
    "ambiguous_evidence",
    "overbroad_scope",
    "unreviewable_collaboration_ask",
    "missing_pft_value_rationale",
    "wrong_contributor_archetype",
    "user_facing_privacy_leakage",
]
PRIVACY_PATTERNS = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in [
        r"ssh\s+-i",
        r"BEGIN [A-Z ]*PRIVATE KEY",
        r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}",
        r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
        r"https?://(?:localhost|internal|private|corp|intranet)[^\s]*",
        r"\b(api[_-]?key|secret|token|password|credential)s?\b\s*[:=]",
    ]
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def assert_required_fields(items, required_fields, label):
    for item in items:
        item_id = item.get("rule_id") or item.get("rewrite_id")
        missing = sorted(required_fields - item.keys())
        require(not missing, f"{label} {item_id} missing fields: {missing}")
        blank = sorted(field for field in required_fields if not str(item[field]).strip())
        require(not blank, f"{label} {item_id} blank fields: {blank}")


def assert_privacy_safe(items):
    for item in items:
        item_id = item.get("rule_id") or item.get("rewrite_id")
        for field, value in item.items():
            if isinstance(value, str):
                for pattern in PRIVACY_PATTERNS:
                    require(not pattern.search(value), f"privacy risk in {item_id} field {field}")


def validate_pack(rules, rewrites):
    require(len(rules) == 10, "expected exactly 10 lint rules")
    require(len(rewrites) == 10, "expected exactly 10 before/after rewrites")
    assert_required_fields(rules, REQUIRED_RULE_FIELDS, "rule")
    assert_required_fields(rewrites, REQUIRED_REWRITE_FIELDS, "rewrite")

    rule_ids = [rule["rule_id"] for rule in rules]
    failure_modes = [rule["failure_mode"] for rule in rules]
    require(len(rule_ids) == len(set(rule_ids)), "rule_id values must be unique")
    require(len(failure_modes) == len(set(failure_modes)), "failure_mode values must be unique")
    require(sorted(failure_modes) == sorted(EXPECTED_FAILURE_MODES), "rules must match the required failure modes")

    rule_by_id = {rule["rule_id"]: rule for rule in rules}
    rewrite_rule_ids = [rewrite["primary_rule_id"] for rewrite in rewrites]
    require(set(rewrite_rule_ids) == set(rule_ids), "rewrites must cover each rule exactly once")
    require(len(rewrite_rule_ids) == len(set(rewrite_rule_ids)), "each rewrite must map to exactly one unique primary rule")

    for rewrite in rewrites:
        rule = rule_by_id[rewrite["primary_rule_id"]]
        require(
            rewrite["failure_mode"] == rule["failure_mode"],
            f"rewrite {rewrite['rewrite_id']} failure_mode must match its primary rule",
        )
        require(
            "Deliver" in rewrite["after"] or "Submit" in rewrite["after"],
            f"rewrite {rewrite['rewrite_id']} must include a reviewable deliverable",
        )

    assert_privacy_safe(rules)
    assert_privacy_safe(rewrites)


def build_markdown(rules):
    rows = [
        "# Hive Mind Task-Quality Lint Pack",
        "",
        "| Rule | Failure mode | Reviewer check | Fix pattern |",
        "|---|---|---|---|",
    ]
    for rule in sorted(rules, key=lambda item: item["rule_id"]):
        rows.append(f"| {rule['rule_id']} | {rule['name']} | {rule['review_question']} | {rule['fix_pattern']} |")
    rows.extend(
        [
            "",
            "## Reviewer Checklist",
            "- Confirm every card has a current source signal.",
            "- Confirm the deliverable is concrete and reviewable.",
            "- Confirm duplicate, already-shipped, and privacy risks were checked before issuance.",
            "- Confirm contributor archetype and PFT value rationale are explicit.",
        ]
    )
    return "\n".join(rows)


def build_output():
    rules = deepcopy(RULES)
    rewrites = deepcopy(REWRITES)
    validate_pack(rules, rewrites)

    sorted_rules = sorted(rules, key=lambda item: item["failure_mode"])
    sorted_rewrites = sorted(rewrites, key=lambda item: item["primary_rule_id"])
    rules_by_failure_mode = {rule["failure_mode"]: rule for rule in sorted_rules}

    compact_pack = {
        "pack_version": PACK_VERSION,
        "rules": [
            {
                "rule_id": rule["rule_id"],
                "failure_mode": rule["failure_mode"],
                "name": rule["name"],
                "rule": rule["rule"],
                "fix_pattern": rule["fix_pattern"],
            }
            for rule in sorted(rules, key=lambda item: item["rule_id"])
        ],
    }

    return {
        "pack_version": PACK_VERSION,
        "rule_count": len(sorted_rules),
        "rewrite_count": len(sorted_rewrites),
        "rules_by_failure_mode": rules_by_failure_mode,
        "before_after_rewrites": sorted_rewrites,
        "compact_json_pack": json.dumps(compact_pack, sort_keys=True, separators=(",", ":")),
        "markdown_explanation": build_markdown(rules),
        "reviewer_checklist": [
            "Verify exactly 10 unique lint rules and 10 rewrites.",
            "Verify every required failure mode appears once.",
            "Verify every rewrite maps to exactly one primary lint rule.",
            "Verify each rewritten task has a concrete deliverable or submission format.",
            "Verify no fixture contains private identifiers, credentials, infrastructure details, or raw user context.",
            "Verify output is generated with sorted keys and stable ordering.",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(build_output(), sort_keys=True, indent=2))
