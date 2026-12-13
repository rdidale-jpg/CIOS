# Mundara managed sign-in

Mundara uses Supabase Auth for individual identity and the existing CIOS authority store for workspace membership, role, ACL, audit and commercial data. Public intelligence remains available anonymously. A Sales Director selecting a workspace with commercial access lands on My Opportunities. The existing idle and provider expiry limits apply. Mundara keeps the opaque session through an ordinary reload and does not retain a Supabase refresh token.

## Commission a separate project

1. In Supabase use a dedicated Mundara project. Verify its project reference against Elliott before configuring Render. Enable email/password, require verified email, disable public signups and anonymous sign-ins, and configure minimum password length 15. Verify that the project's email delivery can reach the intended invited address.
2. Set Site URL to the actual Mundara HTTPS origin. Allowlist the exact invite and recovery routes, without wildcards. In the Supabase invite and recovery templates set the email links respectively to the following. Keep the fragments so tokens stay out of request URLs and service logs.

   - `{{ .SiteURL }}/auth/accept-invite#token_hash={{ .TokenHash }}`
   - `{{ .SiteURL }}/auth/reset-password#token_hash={{ .TokenHash }}`

3. In the Supabase dashboard, invite the intended individual and verify the Auth UUID in that project. An authorised deployment operator verifies the existing CIOS principal and workspace through the established authority procedure, then uses the existing audited Supabase binding workflow with the exact reviewed issuer, UUID and principal. Do not infer binding from an email match. If the approved owner principal is still absent, the operator must apply the approved CIOS workspace-wide binding through the existing operator first, preserving the store. The owner only needs the normal dashboard invitation and browser sign-in.
4. Keep the existing Render service, disk and Auto-Deploy settings. Back up the existing protected store using the established process before commissioning. Configure the separate project's URL, publishable key and server-only session encryption key in Render's protected configuration, with the correct public origin. Defer production configuration changes that trigger a restart and any manual deployment to the approved release window.
5. Review the invite link before submission and set a password in Mundara. Sign in and select the intended workspace. Verify My Opportunities, reload, and reopen a saved pursuit through its existing ACL. Sign out and use Forgot your password. Verify new password login, rejection of the old password, one-time links and invalidation of prior Mundara sessions. Verify anonymous public access and authenticated cross-workspace denial with isolated records. Check that no invitation secret, password or private commercial content appears in logs.

A successful mock-provider test does not verify the hosted project's policy, email delivery, real template semantics, production bindings or session recovery. Keep production cutover on hold until these checks are performed on a separate authorised project and the exact candidate is approved for manual deployment. This change has no schema migration. Rollback uses the previously validated Render commit and provider settings with the existing persistent authority store.
