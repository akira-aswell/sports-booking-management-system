# DatSan — Specification index

The team reconstructed the Brownfield SDD baseline from the existing prototype on 2026-11-27. On 2026-12-29 the team approved seven BRs, 17 UCs, 76 AC/TC pairs and seven ADRs for the local demo. See the [review record](../docs/sdd/REVIEW_LOG.md#approvals) and [execution evidence](TRACEABILITY_MATRIX.md).

The post-PR #42 [refinement](../docs/sdd/REVIEW_LOG.md#refinement) adds 14 cases for 90 AC/TC pairs. The revised OD-08 prevents new bookings when a sport is locked.

## Read in this order
1. [Business requirement catalog](business-requirements/README.md) and [scope](PROJECT_SCOPE.md).
2. [User stories](user-stories/SPRINT_1.md), [Sprint 2](user-stories/SPRINT_2.md), [Sprint 3](user-stories/SPRINT_3.md).
3. [Use case index](use-cases/README.md), [business rules](BUSINESS_RULES.md), [entity model](entities/ENTITY_MODEL.md), [database rules](DATABASE_RULES.md).
4. [Design diagrams](diagrams/README.md), [API contracts](API_CONTRACTS.md), [UI specifications](UI_SPECIFICATIONS.md), [quality attributes](NON_FUNCTIONAL_REQUIREMENTS.md).
5. [Traceability](TRACEABILITY_MATRIX.md), [decision register](OPEN_DECISIONS.md), [QA](../docs/sdd/TEST_PLAN.md), [workflow](../docs/sdd/WORKFLOW.md).

IDs are stable. A UC's acceptance criteria are identified by its full ID, e.g. UC-007-AC-03. TC IDs use the corresponding UC and AC number. Update the spec before future behavior changes. Existing behavior is evidence for reconstruction, not automatically a correct requirement. Sprint 3 is integrated. The [source references](../docs/sdd/SOURCE_REFERENCES.md) preserve the prototype history.
