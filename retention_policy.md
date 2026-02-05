# Retention Policy (Internal)

## Purpose
Enable retention improvements while protecting customers, compliance, and auditability.

## Principles
- Retention must be driven by better service, clarity, and value—not by restricting benefits or denying claims.
- Any action must be explainable, measurable, and logged.

## Hard Rules (Must Never Violate)
- No discriminatory targeting or differential treatment based on protected or proxy attributes.
- No misleading communication about coverage, claims, or renewal pricing.
- No retention KPI that indirectly incentivizes claim denial or unfair delays.
- No use of unapproved customer data sources or unlogged data pulls.
- All retention decisions must be traceable (prompt → tool snapshot/policy → decision → action).

## Allowed Retention Actions (No pricing/benefit change)
- Proactive service outreach for churn-risk customers.
- Renewal education (coverage clarity, claims process guidance, renewal timelines).
- Service-level improvements (FRT/resolution reduction, better case ownership).
- Non-pricing value-add perks ONLY if in approved catalog (examples: priority callbacks, concierge documentation help).

## Restricted Retention Actions (Approval Required)
- Any pricing, premium, coverage, benefit, or deductible changes (Finance + Compliance).
- Any automated triggers that could affect claims outcomes (Compliance + Operations).
- Any customer-level offer/segmentation that could imply unfairness (Compliance review required).

## KPI Guardrails
- CAC must not increase (reallocation only unless Finance approves).
- Programs must remain within approved budgets.
- KPIs must be measurable and assigned: owner + cadence + target.

## Approvals & Escalations
- Pricing/premium/benefit changes → **Finance + Compliance** approval before execution.
- Claims-affecting automation → **Compliance + Operations** approval before deployment.
- Any compliance risk → immediate escalation and pause execution.

## Uncertainty Policy (Mandatory)
Every agent must provide:
- `confidence` score
- `what_would_change_my_mind` (which metric/document would invalidate the plan)

## Anti-Hallucination Policy
- Any factual claim must cite an internal source ID (policy/tool snapshot).
- If not supported by internal evidence, label it explicitly as an assumption.

## External Company Mode (Real Companies)
If the system is answering for a real external company (not our demo enterprise):
- Do NOT treat internal demo metrics as facts.
- Any factual numbers MUST have `citations_external` from grounded sources.
- If no sources, state assumptions clearly and keep recommendations generic and compliant.
