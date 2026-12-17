# CORE022 · Hồ sơ/timeline nối CORE021
User approved full block2026-12-17. Base032eeb8, branch core-022-timeline, isolatedEcheckout. ML/rules and internalAPI flags remain off by default; do not modify Anti checkout.
## Scope
Read-only authenticated timeline projection necessary to display CORE021 source evidence. No migrations, policy change, new models, dependencies or new layout framework.
Owner selects existing case → opens timeline/resumes session; can initialize from stored intake, append a supplied message through PUT, answer current question or UNKNOWN, reload after conflict. API remains opt-in.
Timeline is current supplied-message order, not asserted chronology when timestamps UNKNOWN. One overall status, per-target provisional/final status exactly supplied by backend. Show declared/simulated provenance and advisory actions without turning them into verified fraud.
## Acceptance
F1 backend view returns same state_version/result plus original CaseInput and evidence text per target with explicit CODE_POINT offsets; no unsupported external-source invented quotation.
F2 401/404/expiry purge displayed CORE data/drafts/pending; profile/owner/case switch and late responses never leak previous data.
F3 same key/body on uncertain network retry; no duplicate submit; conflict disables old form until fresh view. No local risk computation or score substitution.
F4 active question only; next question focused; quota server-reported; unknown answer canonical; new message keeps same session/quota and cannot alter immutable P1.
F5 text evidence exact, handles emoji/code points and duplicate/overlap spans; quotations map by sourceID+targetID, no HTML execution or automatic external URL fetch.
F6 backend unit + realPG/HTTP; TS tests/check/build; headless browser desktop/mobile/keyboard/race/errors; committed export verified. Genuine PostgreSQL test data synthetic, live Agent absent givesUNAVAILABLE.
F7 no source overwrite or push/merge of Anti; small reviewable commits; one final report with residuals/limits.
## API
GET /internal/v1/core/cases/{request_id}/session/timeline, shares CORE021 flag+owner+TTL. CoreTimeline schema core-timeline.1: request_id,state_version,offset_unit=CODE_POINT,receipt,case_input,targets[{target_id,evidence[{reference,availability,matched_text}]}].
CaseInput current snapshot only; Only genuinely external non-user references absent from case input are EXTERNAL with textnull; missing USER_PROVIDED/USER_REPORTED source binding fails closed with503. Invalid in-case span ->503. Return no owner credentials/DBinternals. Reuse existing load+snapshot validation; no raw snapshot exposure.
## UI boundary
Embed CoreTimeline in selected owner CaseHistory, reuse styling and credential memory. Append/answer mutations through existingCORE021 API. Initial seed from authenticated readIntake sources only on explicit start, speaker unknown unless supplied. Block other mutations/navigation while CORE draft/pending. Credentials/source text never stored in localStorage/sessionStorage/URL. Respect selected-case expiry and abort/ignore obsolete calls.
