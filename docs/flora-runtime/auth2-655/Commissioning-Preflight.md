# Owner commissioning incident preflight

The 13 December attempt on 92f173ef logged only `held` and did not expose the failed check. The service recovered on the same code with local sign-in and commissioning disabled. Avoid live activation until the cause and authority state are known.

## Diagnostic release

Use explicit approval for the exact diagnostic commit. Keep `FLORA_AUTH_PROVIDER=local` and `FLORA_MUNDARA_OWNER_COMMISSION=disabled`. Set the temporary `FLORA_MUNDARA_COMMISSION_PREFLIGHT` with Render Save only. Its JSON fields are `diagnostic_commit` and `previous_manifest`. The latter is the exact manifest supplied for the failed release, including its original expiry. Compare it at the original attempt timestamp rather than granting a fresh approval. Keep the manifest private.

On startup the diagnostic emits one restricted Render log with PASS/FAIL and fixed reason codes. It does not issue an authority transaction or contact Supabase. SQLite is opened using an immutable read-only connection only when the service, path and mounted disk match, the operation is disarmed, and no protected journal or SQLite sidecars exist. If the authority changes while being read, discard the database observations. The diagnostic and activation are mutually exclusive. Local sign-in remains available through the regular startup path.

Record release, service, runtime, issuer, manifest, storage, membership, conflict and revocation, SQLite and audit, receipt and backup observations. A matching committed audit and receipt establish an applied transaction. A matching audit without a receipt is inconsistent and holds release. Absence of both indicates no committed transaction for this approval, conditional on a valid inspected store. Backup files without a receipt can remain after an interruption and are not proof of a grant. Pending journals are reported and left in place.

Read this as evidence about the current authority state and the reconstructed approval. It cannot reconstruct transient I/O failures or historical environment values absent from the original logs. If it cannot reproduce a failure, report that limit and keep activation on hold. Never repair an identity conflict, restore a backup, or rearm approval merely because a later readiness check passes.

Check only the public health and deployment fingerprint endpoints during the inspection. Avoid probing an auth route, which can create a preauthentication record or recover a pending journal through normal service behaviour. After retrieving the sanitized log, set the diagnostic variable to `disabled` using Save only. Propose the smallest correction for verified failures, with separately approved activation. Do not request owner mail before the actual binding is verified.

## Historical Release Checks

The live incident baseline is `92f173ef65a8f1ef93fcf49727c11bc24f272fc6`. Its historical banking and financial owner checks encounter the later public route registry from the native twin release (`f209fa62`). AUTH-1 and AUTH-2 encounter the Growth dispatcher changes from `edcb70ee`, `8bb9b019` and `8ed829e6` after their existing Colleague Alpha and commissioning predecessors are applied. The compatibility helper compares each entire file against the exact committed release and retrieves that commit's exact parent revision. The AUTH-2, UX-R1 and RUD-1 records and assertions remain unchanged.

The historical browser checks use the retained `/flora` entry point for the original UK scene. Mundara Today owns the unqualified `/` route. The browser scenarios still visit the running candidate and exercise their original controls, source details and protected routes.
