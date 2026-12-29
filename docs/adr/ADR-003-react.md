# ADR-003 — React and TypeScript

Status: Accepted

Reconstructed on 2026-11-27. Accepted on 2026-12-29. Owner: Vinh.

## Context
Role-based pages need reusable components and typed API interactions.

## Decision
Retain React, TypeScript, Vite and React Router.

## Alternatives considered
Server-rendered pages or plain JavaScript.

## Consequences / trade-offs
Requires Node build tooling or frontend Docker image; type checking does not replace runtime testing.

## Validation
UC-003/004/012–017 use the role-aware routes in [App.tsx](../../frontend/src/App.tsx). TypeScript and Vite built the application. Chrome exercised search, teams, tournaments and Admin through Nginx. See [RUN-008](../sdd/TEST_EXECUTION_LOG.md#run-008).

## Approval
Team consensus recorded by Khánh on 2026-12-29. [Approval source and scope](../sdd/REVIEW_LOG.md#approvals).
