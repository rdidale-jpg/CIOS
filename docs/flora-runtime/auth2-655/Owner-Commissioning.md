# Flora Current owner commissioning

This is an operator release procedure. The web application has no commissioning endpoint. With the arming variable absent or set to `disabled`, startup follows its normal path.

## Verify and approve

Check the exact candidate against the hosted workflow, confirm Auto-Deploy is off, confirm the attached disk is mounted at /var/data/flora and retain the previous Render deployment and authentication settings. Verify the dedicated CIOS Supabase project URL and Rob's exact Auth Users subject through authorised project evidence. Verify eligibility of his mailbox for the default Supabase sender. Keep standard templates.

Record explicit owner approval for the exact commit, Flora Current, the verified issuer and subject, and the existing approved mundara-owner / mundara-owner-workspace scope. The subject is represented by a digest in public source and stays in the private operational approval. The single owner scope is cios_owner, workspace:all, with recovery off. Existing differently scoped, disabled, revoked or conflicting identities hold the operation.

## Execute

After approval, stage `FLORA_MUNDARA_OWNER_COMMISSION` with Render deploy false and leave the other environment settings intact. It is a JSON object with exactly these fields

| Field | Value |
| --- | --- |
| commit | Exact approved candidate SHA |
| issuer | Independently verified CIOS Supabase Project URL followed by /auth/v1, matching the configured provider |
| subject | Exact approved Auth user UUID |
| user | mundara-owner |
| workspace | mundara-owner-workspace |
| action | activate |
| approval | The approved review reference, 1 to 100 letters, digits, dots, dashes or underscores |
| expires | A short future Unix timestamp in seconds |

Manually deploy the exact reviewed SHA once, then check the public deployment fingerprint and the restricted Render log. The successful startup event prints only the state, audit digest and backup checksum. The backup is a private, reopened SQLite file under the existing security directory. Verify the active receipt before setting the arming variable to `disabled` using Render Save only. A restart with the same approval only reports the same committed receipt. An expired unconsumed approval, wrong release, wrong mount or conflicting state holds startup.

Rob can then open Sign in, choose Forgot your password and complete the standard Supabase email journey. Verify owner workspace and My Opportunities in the same browser. The staged identity settings do not enable colleague invitations.

## Rollback

With separate approval, run the same exact candidate with an approved manifest whose action is rollback. This deactivates only the Supabase link introduced by commissioning, revokes its sessions and permanently retains a consumed receipt. Existing local authority and business data are preserved. Set the arming variable to `disabled` and restore the prior provider configuration and exact prior deployment through Render. Do not use a whole-disk snapshot to undo a membership. Store replacement from the verified SQLite backup is reserved for separately approved data-integrity recovery.
