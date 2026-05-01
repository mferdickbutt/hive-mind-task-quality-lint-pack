# Hive Mind Task-Quality Lint Pack

A privacy-safe, deterministic Python lint-pack generator for improving Hive Mind task card quality before issuance.

The pack converts common task-routing failures into reusable review rules and sanitized before/after rewrites. It is designed for task writers and reviewers who need a compact, repeatable checklist before publishing work to a contributor network.

## What It Covers

- Stale project references
- Missing source signals
- Unclear deliverables
- Duplicate or already-shipped risk
- Ambiguous evidence
- Overbroad scope
- Unreviewable collaboration asks
- Missing PFT value rationale
- Wrong contributor archetype
- User-facing privacy leakage

## Run

```bash
python3 hive_mind_task_quality_lint_pack.py
```

The script uses only the Python standard library. It does not read external files, call a network service, or require private inputs.

## Output

The emitted JSON includes:

- `pack_version`
- `rule_count`
- `rewrite_count`
- `rules_by_failure_mode`
- `before_after_rewrites`
- `compact_json_pack`
- `markdown_explanation`
- `reviewer_checklist`

The script validates the embedded pack before printing output. Validation fails closed if required fields are missing, rule coverage is incomplete, rewrites do not map one-to-one to rules, or obvious privacy-sensitive patterns appear in the sanitized fixtures.

## Privacy Model

This repository contains synthetic and sanitized examples only. It intentionally excludes raw user messages, credentials, server details, private hostnames, internal URLs, and identifying operational context.

The included privacy validator is a deterministic guardrail, not a full data-loss-prevention system. It catches obvious unsafe patterns such as credential labels, private-key markers, IP addresses, internal URLs, and email addresses.

## Determinism

Output is stable across repeated runs because the script uses embedded fixtures, explicit sorting, and `json.dumps(..., sort_keys=True)`.
