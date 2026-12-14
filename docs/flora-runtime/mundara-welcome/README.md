# Welcome and personalisation

The v18.1 navigation and progressive profile use the existing authenticated Commercial Mission and Employer Context authorities. Profile sections persist against the verified person and selected workspace. New sections are explicit, so a legacy record retains its preferences and can resume the guide. Preferences affect ordering of eligible content and the presentation of existing destinations. They do not grant access.

Public organisation choices point to the six available native enterprise references. A match is a seller declaration. The associated Twin remains the source for its research. Private approved offer choices still require the workspace's existing Offer entitlement and eligibility. General catalogue choices are identified separately. No admitted Sopra Steria profile or offer evidence was found for this implementation, so a user can represent it by manual declaration.

The private v18.1 and v4 HTML references were fingerprint-verified outside the repository. No private prototype content or data were incorporated. The invitation and password recovery URLs keep their existing managed-auth and authority service calls. The recovery link sits outside the password form.

The candidate leaves production on the preceding release. To reverse the release after authorised deployment, redeploy the preceding exact Git commit. Profile fields are additive on the existing storage. An earlier UI may not display the added choices. Do not restore or overwrite private data as part of a code rollback.

Run the standalone responsive browser proof with `python -m pytest tools/ci/test_mundara_welcome_browser.py` from the repository root. The proof uses the existing isolated authentication provider fixture, with no email or production requests. It requires Playwright's WebKit runtime and Chromium.

## Owner-evaluation remediation

The 14 December save incident returned 503 in 5,015 ms. An isolated reproduction on the live baseline returned 503 in 5.08 seconds while a competing SQLite writer held the authority lock. The production request log records the status and duration, but cannot establish the lock holder or whether the original save committed. The authorised Render connection provided no read-only access to the owner’s persisted profile. No production profile, database or settings were modified during remediation.

Authority transactions retain the same provider verification, write lock, journal, audit and rollback checks. A committed journal can be cleaned by the next participating transaction when another writer has already acquired the lock. The profile form preserves unsaved entries in the page and retries once only when SQLite could not start the transaction. Stale versions, access failures and uncertain storage failures use distinct safe responses and reason codes.

The organisation chooser includes the native Twins and the existing reviewed Technology provider index. Sopra Steria uses its lightweight provider reference and registered public source links. Unbound provider research confers no employer authority. Offer choices distinguish the catalogue and approved workspace records. A governed Sopra Steria offer inventory remains unavailable.

The browser proof exercises the responsive illustrated profile, the structured controls and fresh sessions. WebKit testing uses tablet-sized contexts and remains separate from physical Safari and print acceptance.
