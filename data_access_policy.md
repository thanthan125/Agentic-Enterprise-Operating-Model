# Data Access Policy (Internal)

## Purpose
Ensure secure, minimal, and auditable access to enterprise data.

## Rules
- No exporting customer PII outside approved systems.
- Use tool snapshots for metrics and decisions; do not “guess” internal numbers.
- All tool calls must be logged with:
  - dataset/snapshot id
  - purpose
  - timestamp
  - agent identity

## Allowed Data
- Aggregated churn metrics
- Aggregate SLA metrics
- Aggregate budget metrics

## Restricted Data
- Customer-level identifiers and PII
- Sensitive health-related fields
- Any data not in approved tools

## External Company Mode
- If analyzing real companies externally, only use public sources and cite URLs.
- Avoid disclosing or inferring private/non-public company data.
