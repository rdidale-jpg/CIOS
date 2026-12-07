# Mundara owner evaluation on Render

The standard Flora entry point is preserved. A separately approved manual release can select `python -m cios.applications.flora.web.mundara_owner` on the existing service to enable evaluation. The route requires an existing verified owner session for the exact configured user and selected workspace. All journey pages and artwork use this check. The default service remains available by restoring its original start command.

Before release, verify the exact approved commit and hosted results. Confirm that the owner can sign in to the intended workspace with existing rights and that the existing Source lifecycle already marks the pinned National Grid and Ofgem revisions current and eligible. Missing or withdrawn revisions withhold the dependent figures. This launcher neither seeds production evidence nor grants owner status. If either revision is unavailable, hold the content release for the existing Source owner.

For the approved release only, configure `FLORA_MUNDARA_OWNER_REVIEW=1`, `FLORA_MUNDARA_OWNER_USER` and `FLORA_MUNDARA_OWNER_WORKSPACE` using the existing verified identifiers. Do not enable pilot auto-sign-in. Retain the current data directory, authentication provider, secrets, public origin and Auto-Deploy setting. Activate only through the existing manual release procedure.

After release, verify that the original Flora landing page and sign-in work. Confirm that an unauthenticated browser and a different signed-in user receive HTTP 403 for the Mundara pages and artwork. As the selected owner, open `/mundara/uk` in Safari and follow Energy & Utilities → National Grid. Check the perspectives, investment reconciliation, artwork and evidence links. Confirm the deployment SHA independently. Owner experience acceptance remains a separate decision.

To roll back, disable the review flag and restore the recorded original start command and prior deployment SHA. Verify that the Mundara route denies requests again and that the standard Flora service remains available.

## Permanent owner enterprise coverage

Use one `cios_owner` membership in `mundara-owner-workspace` for `mundara-owner`, with `enterprise_ids: ["workspace:all"]` and no recovery grant. The existing operator records this exact identifier in the plan, receipt and audit. Review and confirm a new plan digest. The earlier Lloyds-only plan remains unapplied.

The grant covers enterprise requests scoped to the owner’s selected workspace, using the existing enterprise access evaluator. It requires an active verified owner membership. Requests with absent or foreign resource scope remain ineligible through this grant. Existing resource ACL, capability and evidence checks still apply. Newly admitted enterprises use their ordinary workspace and resource bindings.

Before applying the new plan, verify that the active Flora Current release supports this grant. The earlier release stores the literal as an ordinary enterprise ID. No reinitialisation is needed. After applying the reviewed plan, enroll privately and verify sign-in and the selected workspace before proceeding to Source eligibility and separate Mundara activation.
