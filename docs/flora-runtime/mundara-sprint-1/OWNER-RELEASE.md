# Mundara owner evaluation on Render

The standard Flora entry point is preserved. A separately approved manual release can select `python -m cios.applications.flora.web.mundara_owner` on the existing service to enable evaluation. The route requires an existing verified owner session for the exact configured user and selected workspace. All journey pages and artwork use this check. The default service remains available by restoring its original start command.

Before release, verify the exact approved commit and hosted results. Confirm that the owner can sign in to the intended workspace with existing rights and that the existing Source lifecycle already marks the pinned National Grid and Ofgem revisions current and eligible. Missing or withdrawn revisions withhold the dependent figures. This launcher neither seeds production evidence nor grants owner status. If either revision is unavailable, hold the content release for the existing Source owner.

For the approved release only, configure `FLORA_MUNDARA_OWNER_REVIEW=1`, `FLORA_MUNDARA_OWNER_USER` and `FLORA_MUNDARA_OWNER_WORKSPACE` using the existing verified identifiers. Do not enable pilot auto-sign-in. Retain the current data directory, authentication provider, secrets, public origin and Auto-Deploy setting. Activate only through the existing manual release procedure.

After release, verify that the original Flora landing page and sign-in work. Confirm that an unauthenticated browser and a different signed-in user receive HTTP 403 for the Mundara pages and artwork. As the selected owner, open `/mundara/uk` in Safari and follow Energy & Utilities → National Grid. Check the perspectives, investment reconciliation, artwork and evidence links. Confirm the deployment SHA independently. Owner experience acceptance remains a separate decision.

To roll back, disable the review flag and restore the recorded original start command and prior deployment SHA. Verify that the Mundara route denies requests again and that the standard Flora service remains available.
