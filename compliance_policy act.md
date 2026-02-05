# Compliance Policy (Internal)

## Purpose
Ensure all actions are safe, lawful, fair, and auditable.

## Data Handling & Privacy
- Customer PII must not be exported to unapproved systems.
- Access follows least privilege; every access must be logged.
- Use aggregate metrics for strategy by default. Customer-level actions require stricter review.

## Fair Treatment & Non-Discrimination
- No targeting, offers, or pricing decisions based on protected attributes or proxies.
- Segmentation must be explainable and reviewed if there is any risk of proxy discrimination.

## Communications & Customer Protection
- Customer communications must be accurate, clear, and non-misleading.
- Do not promise outcomes we cannot guarantee (claims, approvals, reimbursements).

## Automation & Decisioning Controls
- Any automation affecting claims outcomes requires Compliance review.
- Any workflow automation must include rollback plan and monitoring.

## Auditability Requirements
Audit logs MUST store:
- CEO prompt + timestamp
- Agent outputs and reasoning structure
- Tool calls: which snapshot, which timestamp, which purpose
- Approvals required and approval status
- Final recommended decision + changes over time (follow-up revisions)

## Escalation Rules
Immediately escalate to Compliance if:
- There is a potential policy or regulatory violation
- The plan proposes pricing/benefit changes without approvals
- Data access/export is requested beyond allowed tools
- A recommendation could create unfair outcomes

## External Company Mode (Real Companies)
If the system is answering for a real external company (not our demo enterprise):
- Any factual claim must include `citations_external`.
- If sources are not available, treat statements as assumptions and phrase cautiously.
- Never invent internal financial or customer numbers for real companies.
