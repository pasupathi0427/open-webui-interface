# CHANGELOG-MASSGPT

Append an entry for every change set (template: CLAUDE.md section 9).
No change merges without a changelog entry.

## Upstream touchpoints
Every hunk in an upstream Open WebUI file is marked `CUSTOM:` and listed here, so an upstream merge is a checklist.
- src/routes/+layout.svelte — one import of `$lib/styles/theme-tokens.css` after `app.css`
- src/lib/stores/index.ts — `Settings` type: `appTheme`, `hasSeenModelPicker`
- backend/open_webui/models/users.py — `InterfaceAppTheme` model + `appTheme`, `hasSeenModelPicker` on `InterfaceSettings`
- src/routes/(app)/+layout.svelte — import + one reactive line applying the accent
- src/lib/components/chat/Chat.svelte — import, 4 reactive lines, one `{#if themeBackground}` block before the existing background block
- src/lib/components/chat/SettingsModal.svelte — Appearance tab: Swatch import, `appearance` group entry, tab entry, tab button, lazy `{#await import('./Settings/Appearance.svelte')}` panel
- src/lib/i18n/locales/en-US/translation.json — new keys only (appearance.*, accent/pattern names)
- src/lib/components/chat/Suggestions.svelte — import + list markup replaced by `<SuggestionCards>` (Fuse filtering untouched); dead waterfall CSS removed
- src/lib/components/layout/Sidebar.svelte — 2 imports; `brandLogoCircle` import commented out; collapsed-rail `<img>` → `<BrandMark>`; expanded header logo `<img>` + `{$WEBUI_NAME}` text → one `<BrandWordmark>` link (LICENSE comments kept)
- src/app.html — `<title>` "Open WebUI" → "Karix"; apple-touch-icon SVG → PNG; 3 iOS/Android web-app meta tags
- src/lib/constants.ts — `APP_NAME` 'Open WebUI' → 'Karix' (initial `WEBUI_NAME` store value)
- backend/open_webui/main.py — `/manifest.json`: `background_color` #343541 → #ffffff, `theme_color` added, SVG maskable icon replaced by PNG 192/512 + padded maskable 512
- src/lib/components/chat/Placeholder.svelte — landing heading (model image stack + name + description + author) replaced by `<LandingHero>`; old imports left in place to keep the diff small
- src/lib/components/chat/Navbar.svelte — 3 imports + `models` store; `selectedModelId`/`onChooseModel` props; first-login trigger; "Choose model" button before Temporary Chat; `<ModelPickerModal>` mount
- src/lib/components/chat/Chat.svelte — passes `selectedModelId` / `onChooseModel` (sets `selectedModels = [id]`) to Navbar
- src/lib/components/layout/Sidebar/UserMenu.svelte — Swatch import, `profile-menu` class, header name + role, "Customize" item, scoped `<style>` skin
- backend/open_webui/routers/users.py — `appTheme`, `hasSeenModelPicker` exempt from the Interface-permission strip
- backend/open_webui/main.py — usage router import + `include_router('/api/v1/usage')`; token-limit pre-check at the top of `chat_completion` (429 `USAGE_LIMIT_REACHED`)
- backend/open_webui/utils/middleware.py — `Usage` import; new `record_usage_from_ctx()`; one call at the start of `outlet_filter_handler`
- src/lib/components/chat/MessageInput.svelte — import + `<UsageLimitBanner />` as first child of the input form
- src/lib/components/chat/Chat.svelte — `handleOpenAIError`: strip `USAGE_LIMIT_REACHED:` prefix, refresh usage status
- src/lib/components/admin/Users/Groups/EditGroupModal.svelte — `UsageTab` import, `usageGroupId`, "Usage" tab button + panel
- src/lib/components/admin/Users/Groups/EditGroupModal.svelte (also) — tab bar `[&>button]:shrink-0 [&>button]:whitespace-nowrap` (mobile fix)
- src/lib/components/admin/Users/Groups/GroupItem.svelte — `'usage'` added to the edit modal's tabs
- src/lib/components/chat/Settings/General.svelte — theme row, `applyTheme`/`themeChangeHandler`, `themes`/`selectedTheme` removed (moved to `utils/themeMode.ts` + Appearance); `theme` import dropped
- backend/open_webui/config.py — `ENABLE_CHAT_GLANCE` env + `DEFAULT_CONFIG['ui.enable_chat_glance']`
- backend/open_webui/routers/auths.py — `ADMIN_CONFIG_KEYS['ENABLE_CHAT_GLANCE']`, `AdminConfig.ENABLE_CHAT_GLANCE: bool = False`
- backend/open_webui/main.py (also) — `ui.enable_chat_glance` in `/api/config` get_many + `features.enable_chat_glance`
- src/lib/components/admin/Settings/Features.svelte — "Chat space at a glance", response model name/logo switches after User Status, chat disclaimer after Response watermark, and their `settingLabels` entries (moved from General.svelte in v0.14.1)
- src/lib/stores/index.ts (also) — `Config.features.enable_chat_glance`
- src/lib/components/chat/Placeholder.svelte (also) — `ChatGlance` import + gated mount above the landing heading
- src/routes/auth/+page.svelte — BrandWordmark import; `brandLogoCircle` import dropped; both sign-in logo `<img>`s → `<span id="logo"><BrandWordmark/></span>` (LICENSE comments kept)
- src/lib/components/chat/Messages/ResponseMessage.svelte — model logo column and model name wrapped in `features.enable_response_model_logo` / `enable_response_model_name` checks (display only)
- src/lib/components/common/ToolCallDisplay.svelte, src/lib/components/chat/Messages/Markdown/ConsecutiveDetailsGroup.svelte — status icon wrappers → `tool-status` chips (Check instead of CheckCircle), single rotating ChevronDown (`tool-chevron`), slide 300→240ms; group root `tool-group` + content `tool-group-body`. Logic, approvals, embeds unchanged.
- src/lib/components/chat/Placeholder.svelte — suggestions wrapper `max-w-2xl` → `max-w-3xl w-full` (aligns cards with input box)
- src/lib/components/chat/Placeholder.svelte — landing always shows suggestion cards (model's own, else defaults), like v0.13.4; v0.13.5's Recent chats list (which replaced the cards once a user had chats) removed from the landing — RecentChats import, `showRecentChats`/`waitingForRecentChats` and the onMount refresh dropped
- backend/open_webui/main.py (also) — `model_groups` router import + `include_router('/api/v1/model-groups')`
- src/lib/components/AddConnectionModal.svelte — `ConnectionLabelFields` import; `name`/`groupId` vars, init, reset; `name`/`group_id` in the saved config (admin only, `!direct`); `<ConnectionLabelFields>` above the URL row
- src/lib/components/admin/Settings/Connections/OpenAIConnection.svelte, OllamaConnection.svelte — `ConnectionLabel` + `hasConnectionLabel` imports. The read-only URL `<input>` is wrapped in `{#if hasConnectionLabel(config)}<ConnectionLabel/>{:else}…{/if}`; the input itself is unchanged, only re-indented.
- src/lib/components/admin/Settings/Models.svelte — model-group imports, `selectedGroup`/`showGroupsModal`/`modelGroupMembers`, one group filter line, `loadModelGroups` in `init`, `<ManageModelGroupsModal>` mount, Group `TagSelector`, "Manage Groups" action, `<ModelGroupChips>` in the row
- docker-compose.sso.yaml — `ENABLE_OWRF_SYNC=${ENABLE_OWRF_SYNC:-false}`
- docker-compose.sso.yaml (also) — `postgres` service + `owui-postgres` volume; `open-webui` gets `depends_on: postgres`, `DATABASE_URL` (SQLite default) and pool vars; commented `minio`/`redis` services, volumes and env lines
- .env.example — appended CUSTOM block: Postgres (active), MinIO/S3 and Redis (commented)
- backend/start_windows.bat — `--loop asyncio:SelectorEventLoop` added to the uvicorn command (+ CUSTOM comment)
- backend/open_webui/config.py (also) — `USER_PERMISSIONS_CHAT_EDIT_RESPONSE` env (defaults to `USER_PERMISSIONS_CHAT_EDIT`) + `'edit_response'` in `DEFAULT_USER_PERMISSIONS['chat']`
- backend/open_webui/routers/users.py (also) — `ChatPermissions.edit_response: bool = True`
- src/lib/constants/permissions.ts — `chat.edit_response: true`
- src/lib/components/admin/Users/Groups/Permissions.svelte — "Allow Chat Edit" label → "Allow User Message Edit" (still `chat.edit`); new "Allow Response Edit" switch (`chat.edit_response`)
- src/lib/components/chat/Messages/ResponseMessage.svelte (also) — reply Edit button checks `chat.edit_response` instead of `chat.edit`
- src/lib/i18n/locales/en-US/translation.json (also) — keys "Allow Response Edit", "Allow User Message Edit"
- src/lib/components/admin/Users/Groups/Permissions.svelte (also) — root `permission-rows` class + `<style>` block at the end (row hover highlight)
- src/lib/components/common/InterfaceSettings.svelte — `settingRowClass` gains hover highlight classes
- backend/open_webui/utils/mcp/client.py — `MCPClient(apps_enabled=True)`; `call_tool` returns the text result instead of `MCPAppResult` when it is false
- backend/open_webui/utils/tools.py — `connect_mcp_server` passes `config.enable_apps` (default true) to `MCPClient`
- backend/open_webui/routers/tools.py — `mcp_app_rpc` returns 403 when the connection's widgets are off
- src/lib/components/AddToolServerModal.svelte — `enableApps` var, init, reset, `config.enable_apps` (MCP only), "Show MCP App widgets" switch under the function filter
- src/lib/i18n/locales/en-US/translation.json (also) — "Show MCP App widgets" and its hint
- backend/open_webui/utils/oauth.py — dynamic client registration `client_name` 'Open WebUI' → 'Karix One' (LICENSE comment kept, plus a CUSTOM note)
- src/lib/components/admin/Users/UserList.svelte — Checkbox + BulkActions imports; selection state (`selectedIds`, `allTotal`, `selfId`, `pageUsers`); in `getUserList`: empty page after a delete jumps back, selection cleared; `<BulkActions>` replaces the search row while selecting; user count before Add User; header select-all column; row checkbox, hover and selected background
- src/lib/i18n/locales/en-US/translation.json (also) — bulk action and user count keys
- src/lib/components/admin/Settings/Models/RouterModel.svelte — `brandVariant` import + `&theme=` on the router model image
- src/lib/components/admin/Settings/Models/RouterModelModal.svelte — default router image `favicon.png` → `karix-icons/light-circle.svg` (5 places)
- src/lib/components/admin/Settings/Models/RouterModelModal.svelte (also) — `Switch` import; `api_format: 'decisions'` in `DEFAULT_DECISIONS` + `DECISIONS_API_HINTS`; loading maps a saved `use_systemone_proxy` to `api_format: 'systemone'`; "API format" picker (Decisions / System One / Chat completions) with a one-line hint under the Decisions prompt
- backend/open_webui/routers/configs.py — `RouterModelDecisionsConfig.api_format: Literal['decisions', 'systemone', 'chat']` + a `before` validator that turns a saved `use_systemone_proxy: true` into `api_format: 'systemone'`
- backend/open_webui/utils/router_models.py — `post_systemone` and `post_chat_decisions` imports; new `get_decisions_api_format`; `score_routes_with_decisions` posts through the client for the router's `api_format`
- src/lib/i18n/locales/en-US/translation.json (also) — "API format", the three format names and their hints
- backend/open_webui/routers/configs.py (also) — `RouterModelMeta.patterns_latest_message: bool = True`
- backend/open_webui/utils/router_models.py (also) — new `get_pattern_messages`; `resolve_router_model` matches patterns on the latest user message unless `patterns_latest_message` is off
- src/lib/components/admin/Settings/Models/RouterModelModal.svelte (also) — `patternsLatestMessage` state (load, save, reset) and a "Match latest user message only" switch under the Patterns list
- src/lib/i18n/locales/en-US/translation.json (also) — "Match latest user message only" and its description
- src/lib/components/chat/Messages/ResponseMessage.svelte — `ThinkingIndicator` import; the waiting cursor block shows the cursor only once text streams, and `<ThinkingIndicator />` before the first text or status
- backend/open_webui/migrations/versions/f1c8e3a7b250_merge_custom_with_v0_13_5.py — merge revision (custom chain + upstream v0.13.5 chain)
- backend/open_webui/models/tools.py — `update_user_valves_by_id_and_user_id`: one `export_user_valves(...)` call after the settings save (tool credentials export)
- backend/open_webui/models/users.py — `delete_user_by_id`: one `remove_user(id)` call after the commit (tool credentials export)
- backend/open_webui/main.py (also) — `install_credentials_export(async_engine)` before the OWRF sync lifespan
- docker-compose.sso.yaml (also) — `TOOL_CREDENTIALS_EXPORT`, `TOOL_CREDENTIALS_EXPORT_KEY` (empty = off)
- backend/open_webui/utils/oauth.py (also) — `_normalize_oauth_groups()` after `_parse_blocked_groups`; `update_user_groups` uses it instead of the inline list/str/separator parsing
- src/lib/components/chat/Messages/CodeBlock.svelte — `EmailDraft` import; `showEmailCard`/`showEmailSource`; `<EmailDraft>` above the code view, which gets `class:hidden={showEmailCard}`
- src/lib/i18n/locales/en-US/translation.json (also) — email draft card keys
- src/lib/components/chat/Navbar.svelte (also) — `AnnouncementBar` import; `closedBannerIds: string[]`; the `{#each $banners…}<Banner>` loop replaced by one `<AnnouncementBar>` with the same dismissal rules (license banners unchanged)
- src/lib/i18n/locales/en-US/translation.json (also) — announcement ribbon keys
- src/lib/stores/index.ts (also) — `announcementVisible` store (set by AnnouncementBar)
- src/lib/components/chat/Placeholder.svelte (also) — `announcementVisible` import; the ChatGlance wrapper is pulled up less (`md:-translate-y-4`, phones `mt-12`) while the ribbon shows, `md:-translate-y-20` otherwise
- backend/open_webui/models/automations.py — `AutomationData.notify`; `AutomationRunTable.insert`: `result` param + success branch that adds the "Notify me" Inbox item (savepoint) and a local `emit_changes` import
- backend/open_webui/models/notifications.py — `AutomationResultData` + `automation.run_completed` in `DATA_TYPES`
- backend/open_webui/utils/inbox.py — `validate_source` branch, visibility list and `consume_event` branch for `automation.run_completed`
- backend/open_webui/utils/automations.py — `import re`; both success `_record_run` calls pass a result preview; `_record_run(result=)`; `_result_preview()`
- backend/open_webui/routers/notifications.py — `delete` import; `DELETE /inbox/{id}` (remove own item)
- src/lib/apis/notifications/inbox.ts — `automation.run_completed` label, `chat_id`/`channel_id` data fields, `removeInboxItem()`
- src/lib/apis/automations/index.ts — `notify?` on automation data
- src/lib/components/layout/InboxHost.svelte — `automation.run_completed` opens the result chat / channel message
- src/lib/components/layout/InboxPanel.svelte — row wrapped in `group relative` div; × remove on read items (`remove()`, XMark import); `automation.run_completed` preview `line-clamp-4` + `title` tooltip
- src/lib/components/automations/AutomationEditor.svelte — `notify` field (reset/dirty/save) + "Notify me" row with Switch, Bell import
- src/lib/components/AutomationModal.svelte — `notify` field (edit/clone/new/save) + toolbar "Notify me" toggle, Bell import
- src/lib/i18n/locales/en-US/translation.json (also) — Notify me / remove-from-list keys
- src/lib/components/chat/AskUserCard.svelte — rebuilt as the "Island" ask dialog (same props/events; new `modelName` prop); the dialog is moved to <body> and laid over the chat pane (`[data-chat]`)
- src/lib/components/chat/MessageInput.svelte (also) — `AskUserPrompt.modelId`; `askUserModelName`; composer `inert` + faded while `askUser.show`; placeholder "Answer or close the question above to continue"
- src/lib/components/chat/Chat.svelte (also) — `savedAskUserPrompt.modelId`; `submitHandler` returns `deferred` (with a toast) while an ask_user question is open
- src/lib/i18n/locales/en-US/translation.json (also) — ask dialog keys
- backend/open_webui/utils/ask_user.py — `ASK_USER_CLOSED_NOTE`
- backend/open_webui/utils/tool_approval.py — import; ask_user reject output = `ASK_USER_CLOSED_NOTE` (other tools keep "Error: tool call rejected by user."); timed-out payload gains `note`
- backend/open_webui/tools/builtin.py — `ask_user`: cancelled payload gains `note`; docstring says what an option label is (no generic "Recommended"/"Alternative" labels)
- backend/open_webui/constants.py — `SERVER_CONNECTION_ERROR` = 'One UI: Server Connection Error'
- backend/open_webui/routers/openai.py — 3 literal 'Open WebUI: Server Connection Error' → 'One UI: …' (lines ~632, ~898, ~2117)
- backend/open_webui/routers/audio/__init__.py — 5 literal 'Open WebUI: Server Connection Error' → 'One UI: …'
- src/lib/components/admin/Users/UserList.svelte — over-50-users sponsorship card block removed (`CUSTOM` comment in its place)
- src/lib/components/layout/Overlay/AccountPending.svelte, src/routes/+error.svelte, src/routes/error/+page.svelte — corner OI `favicon.png` `<img>` → `<BrandWordmark className="h-6">`; `WEBUI_BASE_URL` import dropped (no other use)
- src/lib/components/common/ChatParticipants.svelte — avatar `onerror` fallback `favicon.png` → `$brandLogoCircle`; `brandLogoCircle` import, `WEBUI_BASE_URL` import dropped
- src/lib/components/chat/Chat.svelte — `embed as _embed` store import; `openEmbedPreview()` helper; `isPreview` flag lets a `preview:open` message from our own embed iframes past the same-origin filter; `preview:open` branch after the source-chat check
- src/lib/components/chat/Messages/Markdown/MarkdownTokens.svelte — table: last header cell `pr-14!`; Copy / Export-to-CSV button group gets `rounded-lg` and a translucent background (`CUSTOM` comment)
- backend/open_webui/migrations/versions/b3e9d71c4a58_merge_custom_with_v0_14_1.py — new merge revision (custom head f1c8e3a7b250 + upstream head 7d2f4b9c1e60)
- backend/open_webui/migrations/versions/68fed817af47_automation_triggers_and_actions.py — `to_new`/`to_old` carry `notify` across (upstream's reshape dropped it)
- src/lib/components/automations/AutomationModal.svelte — `notify` field (clone/reset/save) + "Notify me" row after Expires, Bell import
- src/lib/components/common/ToolCallDisplay.svelte, ConsecutiveDetailsGroup.svelte (also) — `Spinner` import re-added (upstream removed it with the status icons)
- src/lib/components/icons/QueueList.svelte — kept (upstream deleted it; Navbar's Choose-model button uses it)
- src/lib/components/chat/AskUserCard.svelte (also) — upstream's IME fix ported: `keydown` ignores `isComposing` / keyCode 229

## [2026-10-05] Phase 0 - analysis only, no source changes
- Author: Claude (Phase 0 session) / reviewer: <owner>
- Files modified: none
- Files created:
  - docs/PLAN.md - Phase 0 analysis and plan
  - CHANGELOG-MASSGPT.md - this file
- Files deleted: none
- Config added: none
- DB migration: none
- Risk / regression notes: none (no source changes)
- Verified: read-only analysis of repo; reference HTML reviewed

## [2026-10-05] P1 Foundations — theme tokens, theme helpers, icon, store types
- Author: Claude / reviewer: <owner>
- Naming rule (owner): feature-oriented, global names; no product prefix in code (`theme-*`, `--theme-*`, `appTheme`).
- Files modified:
  - src/app.css — import theme tokens (additive, nothing existing changed)
  - src/lib/stores/index.ts — optional `appTheme`, `hasSeenModelPicker` on `Settings` type
- Files created:
  - src/lib/styles/theme-tokens.css — neutrals, 10 accents (light/dark), derived tints, tones, shadows as `--theme-*` vars; `<html data-accent>` selects accent
  - src/lib/utils/themes.ts — accent list, 6 pattern tiles, `normalizeAppTheme`, `themePatternImage`, `applyThemeAccent`
  - src/lib/components/icons/LayoutGrid.svelte — icon for model picker button
- Files deleted: none
- Config added: none
- DB migration: none
- Risk / regression notes: no visible change (variables unused until P2; no `data-accent` set). Backend `InterfaceSettings` (`extra='forbid'`) must get `appTheme`/`hasSeenModelPicker` in P2/P3 before the UI saves them.
- Verified: `vite build` succeeds; PostCSS/Tailwind compiles app.css with tokens inlined; themes.ts type-checks. Not yet run: lint/check, device/PWA checklist (no UI yet).

## [2026-10-05] P2 Themes & backgrounds (F4) — accent, pattern, strength in Settings → Interface
- Author: Claude / reviewer: <owner>
- Files modified: see "Upstream touchpoints" above (backend users.py, +layout.svelte, Chat.svelte, InterfaceSettings.svelte, en-US translation.json)
- Files created: none
- Files deleted: none
- Config added: none (per-user `settings.ui.appTheme = {accent, pattern, strength}`; `null` clears it)
- DB migration: none (`settings` is a JSON column)
- Behaviour: users with no `appTheme` see exactly the previous UI. When set: `<html data-accent>` drives `--theme-*` tokens; chat space gets page tint + optional pattern (light/dark variants via `dark:` classes). Precedence unchanged for images: folder/model image → user image → licence image; theme background shows only when no image applies. Existing background upload/reset control untouched.
- Risk / regression notes: Chat.svelte edits are outside all DO-NOT-TOUCH regions (imports, reactive block near line 190, background markup near 4285). Backend validates accent/pattern/strength (unknown values rejected by `extra='forbid'`).
- Verified: svelte-check error count identical to baseline (7001 before/after; none in new code); backend model accepts valid / rejects bad accent; en-US JSON valid; Tailwind compiles every new class (`bg-(--theme-page)`, `dark:hidden`, `dark:block`, `bg-(--c)`, `dark:bg-(--cd)`). Full `vite build` reached the adapter stage with no errors but exceeded the 10 min tool limit on the final run, so a complete build is still to be confirmed. Not yet run: manual device/PWA/regression checklist in browser.

## [2026-10-05] P2 rework (F4) — global accent + dedicated Appearance tab (owner feedback)
- Author: Claude / reviewer: <owner>
- Why: the first cut only tinted the pattern and was squeezed into Interface; owner wants the token-file behaviour (accent tints buttons, sidebar, page) and the reference Appearance design.
- Files modified:
  - src/lib/styles/theme-tokens.css — global accent layer: `:root[data-accent]` redefines Tailwind `--color-gray-*` (accent-tinted neutrals) and `--color-blue-*` (accent scale), same mechanism as existing `html.karix`; primary inverse buttons, switches, range inputs, selection use the accent. Dark surfaces use `!important` because existing theme code writes gray-800..950 inline.
  - src/lib/utils/themes.ts — `themePatternMask` (preview tiles), `applyThemeAccent` now also syncs `<meta name="theme-color">` to the tinted page colour and restores the original when cleared.
  - src/routes/(app)/+layout.svelte — imports `theme` store; accent re-applied on light/dark change.
  - src/lib/components/chat/SettingsModal.svelte — registers Appearance tab (Basics group, after Interface).
- Reverted: src/lib/components/common/InterfaceSettings.svelte back to upstream (zero diff).
- Files created:
  - src/lib/components/chat/Settings/Appearance.svelte — live preview, accent cards (3/2 cols), pattern preview tiles (4/3 cols), Subtle–Bold strength slider, reset; radio-group semantics with arrow keys.
  - src/lib/components/icons/Swatch.svelte — tab icon.
- Config added: none. DB migration: none.
- Known limits: OLED-dark users who pick an accent get the reference dark neutrals instead of pure black; the karix theme's navy input box keeps its own colour; `theme-color` is not re-synced on OS light/dark auto-switch until the next theme/accent change; browsers without `color-mix` fall back to flat accent greys (all current evergreen browsers support it).
- Verified: svelte-check 7001 errors = baseline, none in new files; Tailwind compiles all new classes and accent rules. Not yet verified in a browser (owner to check).

## [2026-10-05] P2 fix — theme tokens were never loaded
- Author: Claude / reviewer: <owner>
- Cause: the `@import` added to `src/app.css` sat after Tailwind's `@reference` directive; an `@import` after other statements is invalid CSS, so it was dropped and every `--theme-*` variable (and the global accent layer) was missing. Only the chat pattern showed because its colour is baked into the SVG.
- Fix: `src/app.css` reverted to upstream (zero diff); tokens imported from `src/routes/+layout.svelte` alongside `tailwind.css` / `app.css`.
- Verified: dev server serves theme-tokens.css with the `:root[data-accent]` gray/blue overrides; served app.css previously contained 0 token references.

## [2026-10-05] F4 fix + suggestion cards — untinted chat surface, prompts as cards (owner feedback)
- Author: Claude / reviewer: <owner>
- Why: compared with the reference, the accent tint covered the whole chat space. In the reference only the sidebar is tinted (`.nav{background:var(--side)}`); the chat area stays white (`.main{background:var(--bg)}`) with the pattern on top. Owner also asked for suggested prompts as cards ("Suggested questions" in the reference) instead of the list.
- Files modified:
  - src/lib/components/chat/Chat.svelte — theme layer no longer paints `--theme-page`; it is a transparent pattern overlay on the existing `bg-white dark:bg-gray-900` surface, rendered only when a pattern is chosen
  - src/lib/components/chat/Settings/Appearance.svelte — live preview shows a tinted sidebar strip beside an untinted chat surface
  - src/lib/utils/themes.ts — `theme-color` meta follows `--theme-bg` (chat surface) instead of the tinted page colour
  - src/lib/components/chat/Suggestions.svelte, src/lib/components/chat/Placeholder.svelte — see Upstream touchpoints
- Files created:
  - src/lib/components/chat/SuggestionCards.svelte — reference `.rc/.sgc` card: 92px decorative thumbnail (chat bubbles / document with check / bar chart, cycling), title + subtitle with accent dot, hover lift + arrow badge. 3 per row on ≥640px, 72%-wide snap-scroll row on mobile; more than 3 prompts scroll horizontally. Arrow badge always visible on touch (`hover: none`); reduced-motion respected; all colours from `--theme-*` tokens (light/dark).
- Files deleted: none. Config added: none. DB migration: none.
- Risk / regression notes: suggestion click still calls `onSelect({type:'prompt', data})` exactly as before; search-as-you-type filtering unchanged. ChatPlaceholder also uses Suggestions, so its `grid-cols-2` className is now unused (one svelte-check warning). Sidebar accent tint unchanged (global gray-50 override).
- Verified: svelte-check 6998 errors (baseline 7001; 0 in new/changed custom code). Not yet verified in a browser on desktop/tablet/mobile (owner to check).

## [2026-10-05] Branding — reference logos in the sidebar (owner request)
- Author: Claude / reviewer: <owner>
- Why: sidebar logo came from config (`brandLogoCircle` image + `WEBUI_NAME` text); owner wants the reference SVG logos, switching with the theme.
- Files modified:
  - src/lib/components/layout/Sidebar.svelte — see Upstream touchpoints. Header link keeps `href="/"` + `newChatHandler`, gains `aria-label={$WEBUI_NAME}` so screen readers still announce the name.
- Files created:
  - src/lib/components/icons/BrandWordmark.svelte — reference `KX_LOGO` (navy wordmark + gradient dot / white wordmark for dark), path data verified identical to the reference
  - src/lib/components/icons/BrandMark.svelte — reference `KX_MARK` (navy square K / white square K for dark) for the collapsed rail
- Behaviour: variants switch on the existing `.dark` class, so light, dark, OLED-dark, karix (`dark karix`) and system all pick the right logo with no extra state. Each instance gets unique gradient ids, so the hidden variant cannot break the visible one's gradient. Logo colours are the fixed brand identity and live in the icon components (not theme tokens; they do not follow the accent, as in the reference).
- Not changed: favicon / PWA icons / splash (`static/static/karix-icons`, manifest), model avatars, `AppSidebar` (desktop app), and other uses of `brandLogoCircle` (model fallback images).
- Config added: none. DB migration: none.
- Verified: svelte-check 6998 errors / 199 warnings (unchanged; none in new files). Not yet verified in a browser.

## [2026-10-05] Title, PWA icons, mobile suggestion cards (owner feedback)
- Author: Claude / reviewer: <owner>
- Why: (1) the tab showed "Open WebUI" while the app loaded: hard-coded `<title>` in app.html and the `APP_NAME` initial store value; the backend name already defaults to Karix (env.py `WEBUI_NAME`). (2) Suggestion cards were clipped by the page padding on phones and switched layout on viewport width rather than the space available. (3) PWA review: iOS ignores SVG `apple-touch-icon`, the only PNG icons in `static/static` were the Open WebUI "OI" mark, and the install splash background was dark grey (#343541) behind a navy logo.
- Files modified: see Upstream touchpoints (app.html, constants.ts, main.py, Placeholder.svelte) and:
  - src/lib/components/chat/SuggestionCards.svelte — container query (`@container (min-width: 560px)`) instead of a viewport media query: narrow = 72% snap-scroll row (reference mobile), wide = 3 columns (reference tablet/desktop). Narrow row bleeds to the screen edge via `--sc-bleed` (Placeholder sets it to its 1.25rem padding); `overscroll-behavior-x: contain`.
- Files created:
  - static/static/karix-icons/apple-touch-icon.png (180), icon-192.png, icon-512.png, icon-512-maskable.png (wordmark at 72% inside the maskable safe zone). Rendered from the existing `karix-icons/light-rounded.svg` with headless Chromium; opaque RGB (iOS renders transparency black).
- Not changed: the upstream "OI" PNGs in `static/static` (unreferenced by the app shell); `backend/open_webui/static/*` is regenerated from `static/static` at startup (config.py), so its working-tree deletions are build output. The app has no service worker (upstream only unregisters old ones), so no cache/versioning impact.
- PWA checklist (static review): manifest has name/short_name Karix, `display: standalone`, `start_url`, SVG + PNG 192/512 + maskable icons, white background/theme colour; iOS gets PNG touch icon, `apple-mobile-web-app-title`, `apple-mobile-web-app-capable`; `theme-color` meta still synced by `applyThemeAccent`.
- Verified: `main.py` parses; svelte-check 6998 errors / 199 warnings (unchanged). Card layout rendered at 390 / 820 / 1280 px in headless Chromium from the component's real CSS + theme tokens: phone = 72% card with peek reaching the screen edge, iPad and desktop = 3 aligned columns. Not yet verified: real device install (Android / iOS), in-app browser check.

## [2026-10-05] Landing heading — reference model tile + title (owner request)
- Author: Claude / reviewer: <owner>
- Why: landing showed a centred brand-circle image + "Hello, admin"; the reference (`.lp-hero`) is a left-aligned heading: greeting eyebrow with green dot, 44px tone-tinted model tile, "karix <Model name>" title (32px, 25px on phones), model description below.
- Files modified: src/lib/components/chat/Placeholder.svelte (see Upstream touchpoints); src/lib/i18n/locales/en-US/translation.json — `Good morning/afternoon/evening, {{name}}` (custom-key group at top).
- Files created:
  - src/lib/components/chat/Placeholder/LandingHero.svelte — heading aligned with the input box (`@md:max-w-3xl`). Keeps every behaviour of the old block: multi-model stack with click-to-select (`bind:selectedModelIdx`), tag tooltip, sanitised markdown description + tooltip, "By <author>" line. Greeting uses the user's first name and local time; hidden when no model is selected (title already says "Hello, <name>"). Brand word in the title is `$WEBUI_NAME` lower-cased, in the accent colour.
  - src/lib/components/chat/Placeholder/ModelTile.svelte — model's own logo when it has one; otherwise a tinted tile with a sparkle in a stable per-model tone (`--theme-tone-*`, hashed from the model id), or the accent when no model is selected. "No logo" = the profile-image endpoint redirects to `/static/karix-icons/*` (one cached `fetch` per model/theme). Error fallback to `brandLogoCircle` kept (LICENSE comment preserved).
- Not included: the reference "Switch model" chip next to the title — it opens the Choose Model card (F3), which is not built yet.
- Config added: none. DB migration: none.
- Verified: svelte-check 6988 errors / 198 warnings (down from 6998 / 199; 0 in new files). Not yet verified in a browser.

## [2026-10-06] F3 Choose Model card + navbar button; profile menu skin; theme persistence fix (owner request)
- Author: Claude / reviewer: <owner>
- F3: `ModelPickerModal.svelte` (reference v3.1 compact `.mp`): title, subtitle (welcome copy on first login), pill search, card grid 3 cols / 2 cols (container ≤640px) / phone = bottom sheet with horizontal cards; each card = illustrated scene + tone badge (model logo when it has one) + name + "Default" pill + full description + first tag; radio semantics (arrows move, Space selects, Enter/double-click confirms); footer "Make X my default" (same save as the chat-input selector: `settings.models`) / "X is your default", Cancel, "Start with X" (landing) / "Use X" (chat). Models = `$models` minus hidden, Fuse search with the selector's keys/threshold. Chosen model → `selectedModels = [id]` in Chat.svelte; chat-input selector untouched.
- Navbar: "Choose model" pill (current model tile + label; icon only below md) immediately left of Temporary Chat.
- First login: opens once on the landing page when the user has >1 visible model and `settings.ui.hasSeenModelPicker` is not true; closing (or any manual open) sets the flag via `updateUserSettings` (backend, per user, survives devices).
- Scene art: `src/lib/utils/modelScenes.ts` — the 6 reference scenes + helpers ported verbatim (`@ts-nocheck`, static markup); scene chosen from `modelTone(model.id)` so each model keeps the same picture.
- Landing title: removed the "karix" prefix (owner) — model name only.
- Profile menu (owner: menu did not follow the theme): reference `.pop.pf` skin over the existing markup — token surface/border/radius/shadow, icon tiles, name + role header, new "Customize" item → Settings › Appearance. All items/permissions/pin behaviour unchanged. Row height kept at the original 27px; knobs `--pm-row-h`, `--pm-row-py`, `--pm-tile` in UserMenu.svelte `<style>`. Theme switcher row from the reference not added (General tab owns the light/dark/OLED/Karix logic).
- Backend fix: non-admin users without the "Interface settings" permission had every Interface key stripped on save, so their `appTheme` and `hasSeenModelPicker` never persisted. Those two keys are now exempt (personal appearance / onboarding, not admin-governed).
- i18n (en-US): Choose a model, Choose model, Customize, Make {{name}} my default, No model matches "{{query}}", Pick the right model for your task, Search models, Start with {{name}}, Theme, accent colour, pattern, Try a different name or tag., Use {{name}}, Welcome… , {{name}} is your default.
- Config added: none. DB migration: none.
- Verified: svelte-check 6991 errors (0 in new files; +3 vs 6988 are new `$i18n` lines in UserMenu, matching that file's existing untyped-i18n pattern); users.py parses; all 6 scenes generate valid SVG (node smoke test). Not yet verified in a browser.

## [2026-10-06] F1/F2 Token usage governance — department limits, reset requests, usage card, limit banner
- Author: Claude / reviewer: <owner>
- Model: department = Open WebUI group. Each user's allowance = department monthly limit (default 10,000,000, env `USAGE_DEFAULT_TOKEN_LIMIT`) or their per-user override, plus approved top-up/reset grants in the current period. Multi-group user → the group giving the highest limit; no group → "Default" department (10M, period anchored at account creation).
- Period: 30 days from the department's anchor, rolled forward lazily on read (no cron). Saving a different token limit restarts the department period today; grants made in a period expire with it ("Expires at" shown in the group Usage tab).
- Counting: new `usage_ledger` (one row per completion, provider `total_tokens`, else chars/4 estimate of prompt + reply), recorded at the single choke point every UI completion passes (`outlet_filter_handler`). Deleting chats does not refund usage; temporary chats are counted.
- Enforcement: server-side pre-check in `chat_completion` → HTTP 429 for non-admins whose usage ≥ allowance. Admins are tracked (card shows usage) but never blocked.
- Reset requests: user clicks "Request reset" in the limit banner → `usage_request` (pending). Rejected immediately when one is already pending or the department's resets per period (default 2, env `USAGE_DEFAULT_RESETS`) are used (pending + approved count; denied do not).
- Admin decisions (dropdown per row): Top-up (+N this period) · Reset (grant = used − earlier grants → full base allowance this period) · Raise limit (permanent per-user override = N) · Deny (block stays). Top-up/Raise need a token amount → "Update" icon; Reset/Deny → "Confirm" icon (tooltips).
- UI:
  - Admin Panel › Groups › edit group › **Usage** tab (`UsageTab.svelte`): monthly limit per user, reset requests per period, period started / expires at, Save (own save, independent of the group Save), this department's pending requests, members' used / allowance bars.
  - Navbar (admin only, chat page): queue badge with pending count, immediately left of "Choose model"; hidden at 0; opens `ResetRequestsModal` (all departments). Count polled every 60 s.
  - Profile menu: `UsageCard` — Monthly usage limit, used / allowance, "Resets in Xd Yh", "% remaining", bar (accent → amber ≤20% → red when blocked).
  - Chat input: `UsageLimitBanner` (Claude-style bar) when blocked — states: request reset (button) / pending / declined / no resets left; re-checks every 60 s and on window focus while blocked.
- Files created: backend/open_webui/models/usage.py, backend/open_webui/routers/usage.py, backend/open_webui/migrations/versions/a7f3c2e1b9d4_add_usage_tables.py, src/lib/apis/usage/index.ts, src/lib/stores/usage.ts, src/lib/components/chat/Usage/{UsageLimitBanner,ResetRequestsTable,ResetRequestsModal,UsageCard}.svelte, src/lib/components/admin/Users/Groups/UsageTab.svelte
- API (`/api/v1/usage`): GET /me (user), POST /requests (user), GET /requests/count, GET /requests[?group_id], POST /requests/{id}/decide, GET|POST /groups/{id} (admin).
- DB migration: a7f3c2e1b9d4 (revises d4c1a8e37b62) — tables usage_config, usage_ledger (+ index user_id, created_at), usage_request (+ index user_id). Downgrade drops all three. Usage config lives in its own table, not `group.data`, because the group edit Save rewrites `data` wholesale.
- i18n (en-US): 33 keys (usage card, banner, requests table, group tab).
- Known gaps: direct API-key calls that bypass the UI response handler (streaming API, or non-streaming with `ENABLE_API_OUTLET_FILTERS` off) are pre-checked but not yet counted; no 80% warning; no admin note on Deny; queue badge updates by 60 s poll, not push.
- Verified: end-to-end check on a temp SQLite DB through the real migration chain (period roll-over maths; default 10M; block at 100%; pending/duplicate rejection; top-up, reset, raise, deny; resets-per-period exhaustion; decided-twice guard; limit change restarts the period and drops old grants; same limit keeps the period; no-group default; members usage) — all passed. Backend files compile. svelte-check 6992 (0 in new usage files; +1 = new `$i18n` tab label in EditGroupModal, that file's existing untyped-i18n pattern). Not yet verified in a browser.

## [2026-10-06] Usage fixes — grant period, capped display, layout; group dialog mobile tabs (owner feedback)
- Author: Claude / reviewer: <owner>
- Bug (backend/open_webui/models/usage.py): a grant was stamped with the period the request was *made* in. If the admin changed the limit (which restarts the period) before deciding, the approved top-up/reset landed in the old period and never counted (owner saw 24.2K / 14.5K after "Request updated"). `decide()` now stamps the request with the department's current period at approval time.
- Display: used tokens are shown capped at the allowance (14.5K / 14.5K) in the profile-menu card and the group members list. The last reply may run past the allowance and is still answered; the raw total stays in the ledger so a Reset still restores a full allowance.
- Layout: requests table scroller is `w-0 min-w-full overflow-x-auto`, so its 46rem minimum no longer widens the Usage tab (inputs/Save were pushed outside the dialog when a request was queued). Usage card: title on its own line (no wrap), token count moved under the bar.
- Existing issue (mobile): Edit User Group tab buttons shrank until labels broke per letter; tab bar now keeps labels whole and scrolls sideways.
- Verified: backend check suite re-run incl. new regression (request → limit change → approve → grant counts) — all passed. svelte-check 6992 (unchanged; 0 in usage files). Not yet verified in a browser.

## [2026-10-06] Usage fix — count a reply only up to the allowance left (owner report)
- Author: Claude / reviewer: <owner>
- Symptom: user at 24.4K / 24.5K (100 left) sent a message whose reply used ~6K tokens; card showed the capped 24.5K / 24.5K, but after a Reset it showed 30.2K / 30.4K.
- Cause: the ledger stored the full reply (true total ~30.2K) while the UI showed it capped at the allowance; Reset grants "used beyond earlier grants", so it was computed from the hidden 30.2K. Arithmetic was consistent with the rule, but display and rule used different numbers.
- Fix (backend/open_webui/utils/middleware.py `record_usage_from_ctx`): the reply that crosses the limit is still answered, but recorded only up to the allowance remaining, so used ≤ allowance always and a Reset shows X / X + limit. Real per-message usage stays in `chat_message` (Analytics). Frontend `Math.min` display caps kept for ledger rows written before this fix.
- Note: users already over (e.g. the tester at 30.2K) keep their current figures until the next reset or period.
- Verified: backend suite + owner scenario via the real `record_usage_from_ctx` (limit 100: 6000-token reply → 100 / 100 blocked; further reply adds 0; Reset → 100 / 200; another big reply + Reset → 200 / 300) — all passed.

## [2026-10-06] Usage — estimate disclaimer (owner request)
- Author: Claude / reviewer: <owner>
- Files modified: src/lib/components/chat/Usage/UsageCard.svelte (under the token count), src/lib/components/admin/Users/Groups/UsageTab.svelte (under "Members this period"), en-US translation.json (1 key).
- Text: "Token counts are estimates and may not reflect actual API usage".
- Follow-up: removed from the profile-menu card; in the group Usage tab moved to the bottom-right under the members list (small muted text, Analytics style).

## [2026-10-06] F5 Chat space at a glance + theme picker moved to Appearance (owner request)
- Author: Claude / reviewer: <owner>
- F5: `src/lib/components/chat/Placeholder/ChatGlance.svelte` — reference `.qc` strip above the landing heading, horizontal snap row of `.qcc` cards (236px, 210px on phones), hover lift, tone icon tiles:
  - Token allowance (accent): % left + ring, "used / allowance · resets in X" (`/usage/me`).
  - Messages this week (blue): count + 7-day sparkline, "+N vs last week".
  - Active streak (green): current streak + 7-day activity bars, "N of 7 days active · best M".
  - Top model (violet): most-used model name, "N models used".
  Data only from existing endpoints (`GET /users/usage?days=14`, `/usage/me`); no new backend data code.
- Config added: `ENABLE_CHAT_GLANCE` (default **False**) → `ui.enable_chat_glance`; Admin Settings › General › "Chat space at a glance"; exposed as `features.enable_chat_glance`. No migration (falls back to DEFAULT_CONFIG).
- Theme: light/dark mode picker moved from Settings › General to Settings › Appearance as reference `.ap` preview cards (Auto/System split preview, Light, Dark, OLED Dark, Karix, + Her when easter eggs are on); radio semantics + arrow keys. `src/lib/utils/themeMode.ts` holds General's `applyTheme` verbatim + `setThemeMode` (store + localStorage + apply) — behaviour unchanged, incl. theme-color meta and OLED overrides.
- i18n: settings.admin.general.chatGlance.{label,description}, glance strings, Follows your device, Karix, Her.
- Verified: svelte-check 6992 (unchanged; 0 new); backend: flag defaults False, read via admin config, saved via `Config.upsert` — passed. Not yet verified in a browser.

## [2026-10-06] Settings window + theme card size (owner feedback)
- Author: Claude / reviewer: <owner>
- src/lib/components/chat/SettingsModal.svelte — `!max-w-[80rem] h-[min(max(54rem,80dvh),...)]` → `!max-w-[920px] h-[min(680px,calc(100dvh-4rem))]` (reference `.modal.set` 920×680).
- src/lib/components/chat/Settings/Appearance.svelte — theme cards use `.ap-grid` (auto-fill, each card 7.5rem–9.5rem wide via `--ap-min` / `--ap-max`; 16:10 height).

## [2026-10-06] Landing — greeting only (owner request)
- Author: Claude / reviewer: <owner>
- src/lib/components/chat/Placeholder/LandingHero.svelte — now only "Good morning/afternoon/evening, <first name>" (green dot eyebrow, as an h1). Removed model tile, model name, description tooltip, "By" author line, multi-model tile switcher.
- src/lib/components/chat/Placeholder.svelte — `<LandingHero />` (props dropped).
- Note: with several models selected, the landing no longer has the tile to pick whose prompt suggestions show; suggestions follow the first model (selectedModelIdx 0), as in the chat-input selector.
- Follow-up (owner: warmer, more visible): greeting is now a 28px (34px ≥sm) semibold heading, first name capitalised and tinted with the accent, plus a welcome line "It's good to see you. What shall we work on today?". Name split via a placeholder so translations keep their own word order.

## [2026-10-06] Mobile landing — two-up glance, suggestions as list, input at the bottom (owner request)
- Author: Claude / reviewer: <owner>
- src/lib/components/chat/Placeholder/ChatGlance.svelte — `.glance` is a size container; ≤559px wide: exactly two cards in view (`calc((100% - 10px)/2)`), rest swipe in; smaller padding/icon/value, mini charts hidden to fit.
- src/lib/components/chat/SuggestionCards.svelte — ≤559px container: plain text list (title, subtitle, chevron, dividers; no illustration, no dot), no horizontal scroll. Wide layout (3 cards) unchanged. New ChevronRight import + `.sc-chev`.
- src/lib/components/chat/Placeholder.svelte — phones only (`max-md:`): root becomes a full-height flex column (`min-h-full`, no translate, pt-6), the two inner wrappers become `display: contents`, and the input wrapper is `order-last mt-auto sticky bottom-0 z-10` with safe-area bottom padding → order: glance, greeting, suggestions, input docked at the bottom. ≥768px markup/behaviour unchanged.
- Verified: svelte-check 6992 (unchanged); 390×780 headless render of the same flex/contents/order/sticky structure → input bottom = 780 (screen bottom), suggestions above it. Not yet verified on a device.
- Follow-up: phones — top padding pt-6 → pt-14 so the glance strip clears the floating navbar; suggestion list shows the first 3 prompts only (`.sc:nth-child(n + 4) { display: none }`).
- Follow-up: glance wrapper `-translate-y-20` (owner tweak) → `md:-translate-y-20` so the lift applies only ≥768px; on phones it pushed the strip under the floating navbar and left an empty gap above the greeting.

## [2026-10-07] Capacitor Android — app drew under the status bar (owner report)
- Author: Claude / reviewer: <owner>
- Cause: targetSdk 36 forces edge-to-edge; Capacitor 8 SystemBars (`insetsHandling: 'css'` default) passes the insets to the page when the viewport has `viewport-fit=cover` (and WebView ≥ 140), expecting the page to pad itself via `env(safe-area-inset-*)` / `--safe-area-inset-*`. `src/app.html` has `viewport-fit=cover` (upstream, for the iOS PWA) and the app applies no insets → content under the status bar.
- Fix (src/app.html): tiny inline script right after the viewport meta — only when `window.Capacitor.isNativePlatform()` and platform is android, removes `viewport-fit=cover` before Capacitor checks the viewport (onPageCommitVisible) → SystemBars pads the WebView natively (status bar + navigation bar). Browsers / iOS PWA keep `cover`; no app CSS changes.
- Verified: logic checked against node_modules/@capacitor/android 8.5.2 `SystemBars.java` (padding path when `hasViewportCover` is false). Not yet verified on a device/emulator.

## [2026-10-07] Login page — brand wordmark instead of the round logo (owner request)
- Author: Claude / reviewer: <owner>
- src/routes/auth/+page.svelte: corner logo (default position) → `BrandWordmark` h-6; centred logo (`auth_logo_position: center`) → `BrandWordmark` h-12. Same component as the sidebar, so light/dark variants follow the `.dark` class (light, dark, OLED, Karix, system). `id="logo"` kept on the wrapper so app.html's "Her" theme rule still applies; accessible name = WEBUI_NAME.
- Verified: svelte-check 6992 (unchanged). Not yet verified in a browser.

## [2026-10-07] Mobile landing spacing (owner request)
- Author: Claude / reviewer: <owner>
- LandingHero.svelte root `max-md:mt-6` (more room above the greeting); Placeholder.svelte suggestions wrapper `max-md:mt-8` (was mt-2 on phones). Desktop unchanged.

## [2026-10-07] Favicon → K mark (owner request)
- Author: Claude / reviewer: <owner>
- Files created: static/static/karix-icons/{light,black,karix}-mark.svg — reference KX_MARK (navy square + white K for light; white square + navy K for dark / Karix), pink gradient dot.
- src/app.html: default favicon `light-mark.svg`; page-load script and OS light/dark listener use `getKarixBrandAsset(theme, 'mark')`. Bug fixed: that script also overwrote `<link rel="apple-touch-icon">` with an SVG, undoing the PNG iOS icon — removed.
- src/lib/utils/themeMode.ts: `setThemeMode` updates the favicon immediately when the theme is changed in Settings › Appearance.
- Not changed: PWA manifest icons / iOS PNG (wordmark), backend swagger favicon.
- Follow-up fix: favicon flipped back to the square wordmark after load — root `src/routes/+layout.svelte` reactively set `#app-favicon` (and apple-touch-icon) to `$brandLogoRounded`. Now uses new `brandLogoMark` store (`/static/karix-icons/{variant}-mark.svg`, stores/index.ts) and no longer touches apple-touch-icon. The extra favicon update in themeMode.ts removed (the layout block already reacts to theme changes).

## [2026-10-07] Theme Tokens v2 — Karix theme + suggestion thumbnails (owner request)
- Author: Claude / reviewer: <owner>
- Source: .claude/ref-html/MASS-GPT Theme Tokens v2.html (BASE.karix, KARIX_ACC, SQ_THUMB). Light/Dark tokens intentionally not changed (owner: "Karix theme alone").
- Karix theme:
  - src/tailwind.css `html.karix`: gray scale remapped to v2 roles (950 #040D2B sidebar, 900 #06133A page, 850 #0D1F55 surface, 800 #1D3373 line, 700 #2B4388 line-2, 600 #6676A6 … 100 #EEF1FB ink); blue scale = Karix accent #9DB0EE scale; input box → surface/line-2; send button → accent #9DB0EE on #081846 (was pink→blue gradient).
  - src/lib/styles/theme-tokens.css: `:root.karix` --theme-* tokens (bg, bg-2/3, surface, lines, inks, on-accent, accent #9DB0EE / #B4C3F3, side, side-hover, side-on, page).
  - Fixed accent: `(app)/+layout.svelte` passes no accent to `applyThemeAccent` under Karix (accent layer off); Chat.svelte background pattern uses `KARIX_ACCENT` under Karix (`themePatternImage` gained an optional colour override, utils/themes.ts); Appearance accent picker dimmed + note under Karix; Karix preview card uses v2 colours and accent.
  - theme-color meta for Karix #0f2966 → #06133a (utils/themeMode.ts, app.html).
- Suggestion thumbnails: src/lib/utils/suggestionThumbs.ts — the six v2 SQ_THUMB SVGs verbatim (generated by running the reference code). SuggestionCards.svelte renders them full-bleed in the 92px thumb (cycle of 6) and maps the reference classes to tokens (cd/sh/a/on/kon/ka/g1/kg1/g2/col; g1 = ink-4 70% over surface). Old hand-made chat/doc/bars thumbs and their CSS removed.
- Verified: svelte-check 6992 (unchanged); headless render of all 6 thumbnails with the token mapping in Karix and Light. Not yet verified in the app.

## [2026-10-07] Removed unused Open WebUI images (owner request)
- Author: Claude / reviewer: <owner>
- Files deleted (static/static/, upstream "OI" branding, no reference in src/, backend/open_webui/, app.html or config): apple-touch-icon.png, favicon.ico, favicon.svg, favicon-96x96.png, logo.png, splash-dark.png, web-app-manifest-192x192.png, web-app-manifest-512x512.png. App shell / manifest use static/static/karix-icons/* instead.
- Kept (still referenced, still the OI logo): static/static/favicon.png (chat-list fallback image; backend copies it at startup), static/favicon.png (root `/favicon.png`, backend image allow-list), static/static/splash.png ("Her" theme splash in app.html; backend copies it).
- Kept (not OI logos): map markers, user.png, image-placeholder.png; unused Karix files (karix-logo.png, karix-name.webp, karix-wordmark.png, site.webmanifest).
- Note: backend/open_webui/static/* is regenerated from static/static at startup — remove stale copies there if an old build left them.

## [2026-10-07] Android launcher icon → Karix wordmark (owner request)
- Author: Claude / reviewer: <owner>
- android/app/src/main/res/mipmap-{mdpi,hdpi,xhdpi,xxhdpi,xxxhdpi}/ic_launcher.png, ic_launcher_round.png, ic_launcher_foreground.png regenerated (15 files) from the Karix wordmark: adaptive foreground = wordmark at 48% of the 108dp layer (inside the 66dp safe zone) on the existing white background colour; legacy = white rounded square (72%) / white circle (64%).
- Files created: resources/android-icon/{wordmark.svg, wordmark.png, make_icons.py, preview.png} — `python resources/android-icon/make_icons.py` regenerates them (android/ is git-ignored, and `npx cap add android` would restore Capacitor defaults).
- Not changed: app label (`app_name` in strings.xml / capacitor.config `appName`).
- Verified: preview render (adaptive circle mask, legacy square, legacy round). Needs a reinstall on the device to show.

## [2026-10-07] "Her" theme splash → Karix wordmark (owner report)
- Author: Claude / reviewer: <owner>
- Cause: in the "Her" theme (easter eggs on), app.html hides the Karix splash logo and shows `#logo-her` = Open WebUI `static/splash.png` (OI), colour-inverted, on #983724.
- Fix: files created static/static/karix-icons/wordmark-white.svg (reference KX_LOGO dark variant: white letters, gradient dot, transparent). src/app.html `#logo-her` → that SVG (width min(20rem, 80vw)); `filter: invert(1)` removed. Progress bar unchanged.
- static/static/splash.png is no longer used by the app shell (backend config.py still copies it at startup; left in place).
- Verified: render of the white wordmark on #983724.

## [2026-10-08] F6 response header toggles (default off), Claude-style tool calls, Android K icon (owner request)
- Author: Claude / reviewer: <owner>
- F6: `ENABLE_RESPONSE_MODEL_NAME`, `ENABLE_RESPONSE_MODEL_LOGO` (both default **False**, owner override of the plan's "both ON") → `ui.enable_response_model_name|logo` → Admin Settings › General "Model name on responses" / "Model logo on responses" → `features.enable_response_model_name|logo`. ResponseMessage hides the logo column / name line when off; message data and actions untouched. Files: config.py, routers/auths.py, main.py, stores/index.ts, admin/Settings/General.svelte, ResponseMessage.svelte, en-US (4 keys).
- Tool calls (styling only, theme-tokens.css "tool-call UI" block): soft status chips (green ✓ / rose ✕ at 14% tint, 18px), rotating chevron (0.22s), 240ms slide; consecutive tool calls grouped in a rounded bordered box with a divider above the expanded list. Spinner, approve/deny buttons, iframe embeds, results unchanged.
- Android icon → K mark: resources/android-icon/make_icons.py rewritten (k-glyph.svg/png master; wordmark masters removed). Adaptive: navy #160E7A background (values/ic_launcher_background.xml) + white K foreground at 0.58 of the 108dp layer; legacy: navy rounded square (rx 14/64) / navy circle. 15 mipmap PNGs regenerated.
- Verified: backend compiles; svelte-check 6992 (unchanged); icon preview render. Not yet verified in a browser / on device.
- Follow-up (owner: group looked too heavy): `.tool-group` collapsed = no border/background, aligned with single tool-call lines (negative inline margin offsets its padding); expanded (`class:open`) = light 1px line border, radius 12px. Transitions on border/padding.

## [2026-10-08] Android launch screen → "karix" wordmark; launcher stays "K" (owner request)
- Author: Claude / reviewer: <owner>
- Cause: Android 12+ system splash shows the launcher icon when the launch theme sets no splash icon (now the K); older splash images were still Capacitor's default.
- android/app/src/main/res/values/styles.xml `AppTheme.NoActionBarLaunch`: + `windowSplashScreenBackground` #FFFFFF, `windowSplashScreenAnimatedIcon` @drawable/splash_icon, `postSplashScreenTheme` @style/AppTheme.NoActionBar.
- Files created/regenerated: drawable-{mdpi..xxxhdpi}/splash_icon.png (288dp canvas, wordmark 60% wide, inside the 192dp circle); all 11 drawable*/splash.png → white with centred wordmark (sizes kept). Launcher mipmaps unchanged (K).
- resources/android-icon/make_icons.py now also builds the launch screen (wordmark.svg/png master restored) and rewrites the launch style — one command regenerates icon + splash.
- Verified: generated splash preview. Needs reinstall on device.

## [2026-10-11] Merge upstream Open WebUI v0.12.0 (tag 15818d88f) into merge_new_version_v0.12.0
- Author: Claude / reviewer: <owner>
- Scope: 584 upstream commits since merge-base 8bd8b4fac; 49 files changed on both sides; 12 textual conflicts, all resolved keeping both sides:
  - Dockerfile — kept our `NODE_OPTIONS=--max-old-space-size=8192` and upstream `APP_BUILD_CHANNEL`.
  - backend/open_webui/routers/files.py — our RAGFlow streaming branch first (returns for RAGFlow-backed files), then upstream's `if not file.path: 404` guard for local files.
  - backend/open_webui/routers/models.py — kept our RAGFlow model-sync route and upstream's model-control helpers.
  - src/lib/components/chat/Chat.svelte — upstream's rewritten `handleOpenAIError` (getErrorMessage) + our USAGE_LIMIT_REACHED hook re-applied at its top.
  - ResponseMessage.svelte — our admin-flag gate + theme param, with upstream's `model?.id ?? message.model` fallback.
  - UserMessage.svelte — upstream's `authorId` + our Karix fallback avatar.
  - channel/Messages/Message.svelte, workspace/Models.svelte — both sides' imports kept.
  - SettingsModal.svelte — kept our 1020×680 Karix window (upstream switched to full height / no max width).
  - workspace/Models/ModelEditor.svelte — upstream's new header layout (background image controls) with our Karix default model image re-applied (5 refs, same as before).
  - package-lock.json — regenerated (`npm install --package-lock-only`) from merged package.json; static/pyodide/pyodide-lock.json — upstream's.
- package.json: `pyodide` realigned to upstream `^314.0.3` (our branch had `^0.27.3` from pre-existing local changes; mismatched upstream's 314 lockfile). Capacitor deps kept.
- DB: upstream added migrations from the same parent (d4c1a8e37b62 → … → b8f2c6d91a04, incl. MFA/session stamp). Added merge revision c3e9a1f7d2b5 (down_revision = a7f3c2e1b9d4, b8f2c6d91a04) instead of re-parenting ours, so DBs that already applied the usage tables still receive upstream's migrations. No-op upgrade/downgrade.
- New upstream Python deps (pyotp, qrcode; bumps aiohttp, pycrdt, hiredis, pillow, rapidocr) — requirements.txt/pyproject already upstream's; local .venv updated with `uv pip install`.
- Verified: no conflict markers left; every `CUSTOM` marker count identical before/after; backend compileall OK; full app import OK with usage routes, usage hook, chat pre-check, admin flags, RAGFlow sync route present; Alembic: existing-DB path (a7f3c2e1b9d4 → head) applies upstream's auth.mfa/session_stamp and lands on c3e9a1f7d2b5; fresh DB + full usage test suite pass; en-US JSON valid; svelte-check 6070 errors (was 6992; 0 in custom components). `vite build` (adapter-static) passes after `npm install` of the new upstream deps (e.g. three 0.186.1, pyodide 314.0.3).

## [2026-10-13] Group Access tab — models, tools, skills, prompts in one place (owner request)
- Author: Claude / reviewer: <owner>
- Why: access had to be set per resource in the workspace; easy to share a model with a group but forget the tools/skills it uses.
- Backend (files created: backend/open_webui/routers/group_access.py; main.py + import/include_router `/api/v1/group-access`):
  - GET /{group_id} (admin): every model (from app.state.MODELS, minus arena/direct), tool, skill, prompt with `granted` (this group has read) and `everyone` (shared with all users); models also return `tool_ids` / `skill_ids` from meta.
  - POST /{group_id} (admin): body = checked ids per type; adds/removes ONLY this group's `read` grants (write grants, other groups, users, public untouched). Provider models without a DB row get a minimal row first (same as /models/model/access/update). Fires MODEL_ACCESS_UPDATED / TOOL_ACCESS_UPDATED / SKILL_UPDATED / PROMPT_ACCESS_UPDATED per changed resource; bumps model updated_at.
- Frontend (files created: src/lib/apis/groupAccess/index.ts, src/lib/components/admin/Users/Groups/AccessTab.svelte; EditGroupModal: import + "Access" tab button + panel; GroupItem: 'access' in tabs):
  - Sub-tabs Models / Tools / Skills / Prompts with checked/total counts, search, Select all / Clear (filtered list), "Everyone" badge, own Save (dirty-tracked).
  - Ticking a model also ticks the tools and skills it uses; amber warning lists ticked models whose tools/skills are still unticked, with "Grant missing".
- i18n: 10 keys.
- Verified: backend test on temp DB (arena skipped; provider model registered on grant; model tool/skill deps listed; everyone / other-group / write grants preserved; unknown ids ignored; untick revokes; re-save no-op); app import shows the route; svelte-check 6031 (0 in new files). Not yet verified in a browser.
- Follow-up (owner): 
  - Knowledge bases added as a fifth type: backend `TYPES` + 'knowledge' (Knowledges.get_knowledge_bases, KNOWLEDGE_ACCESS_UPDATED), models return `knowledge_ids` (meta.knowledge entries of type 'collection'; attached files ignored). Frontend: "Knowledge" sub-tab; ticking a model also ticks its knowledge bases; gap warning covers tools, skills and knowledge.
  - Bug fix: rows could be ticked but not unticked. Each row was a `<label>` around the shared `Checkbox` (a `<button>`); once checked, the click landed on the tick SVG inside the button, the label re-clicked the button and it toggled twice. Rows are now a single `role="checkbox"` button with a drawn box (no nested controls) → one toggle per click, keyboard accessible.
  - Verified: backend test extended (KB listed, model KB dependency, grant + revoke) — passed; svelte-check 6031 (0 in AccessTab).
- Follow-up: Access tab tick boxes and selected sub-tab pill use `--theme-accent` / `--theme-on-accent` (boxes were near-black spans the global accent rule does not reach; now match the accent in every theme).
- Follow-up (owner: gap warning too demanding): the notice is computed once when the Access tab opens (from saved access), no longer live while ticking; new × dismiss, remembered per group in localStorage (`group-access-gaps-dismissed:<groupId>`, keyed by a signature of the gaps, so a different gap shows again). "Grant missing" kept; also hides the notice.
- Fix: gap notice never appeared. The once-on-open check ran inside load() and used a `$:` reactive lookup of existing tools/skills/KB that had not updated yet (reactive statements run after the function), so every dependency was filtered out. Lookup is now computed from `data` directly (`existing(kind)`).
- Follow-up (owner): gap notice now shows every time the Access tab opens; × hides it only until the tab is opened again (localStorage dismissal removed).
- Follow-up (owner: Grant missing covered only one model): gaps now consider every model the group can use (ticked OR shared with everyone, labelled "shared with everyone"), and a tool/skill/KB already shared with everyone is no longer reported as missing. Notice lists all affected models (scrolls, no 3-item cap) with a per-model "Grant" and "Grant all". Verified with a mock dataset (ticked model, public model, unavailable model, public tool).
- Follow-up (owner): removed auto-ticking — ticking a model no longer ticks its tools/skills/knowledge; every checkbox changes only its own item. "Uses: …" hint and the on-open gap notice (per-model Grant / Grant all) remain.
- Follow-up (owner): notice rolled back to the earlier version (ticked models only; title, up to 3 lines + "+N", single "Grant missing"), keeping: shown every time the tab opens + × dismiss. Per-model Grant / Grant all and the "shared with everyone" detection removed.

## [2026-11-16] Upstream merge — Open WebUI v0.13.3 into merge_new_version_v0.13.3
- Author: Claude (session ref) / reviewer: Pasupathi G
- Backup: branch `backup_merge_new_version_v0.12.4_before_v0.13.3` = previous head 0b00e0895 (unchanged)
- Merged: upstream tag `v0.13.3` (610 upstream commits) into our 26 custom commits; every custom change kept
- Conflicts resolved (ours kept, adapted to upstream's new structure):
  - backend/open_webui/main.py — kept `transactional_sync` lifespan wrapper; upstream's `publish_event(request, …)` signature inside it
  - backend/open_webui/routers/knowledge.py — kept RAGFlow sync endpoints; `pydantic` import now also `Field` (upstream)
  - src/lib/stores/index.ts — merged imports (`browser`, `readable` + upstream `get`, `CommentTarget`)
  - src/lib/components/chat/Chat.svelte — upstream dropped the `{#if !loading}` wrapper; theme-background layers moved into the new wrapper
  - src/lib/components/chat/Navbar.svelte — upstream moved Temporary Chat into the `renderChatActions` snippet; reset-requests and "Choose model" buttons placed right before it (still immediately left of Temporary Chat); modals kept; `!tabbed` guard adopted
  - src/lib/components/chat/Placeholder.svelte — our mobile layout kept; padding class renamed to upstream `md:@3xl:px-20`
  - src/lib/components/chat/Settings/General.svelte — ours kept (theme picker stays in Appearance); upstream's re-added picker dropped
  - src/lib/components/layout/Sidebar.svelte — BrandWordmark header kept
  - src/lib/components/layout/Sidebar/UserMenu.svelte — upstream sign-out ConfirmDialog + our profile-menu styles
  - src/routes/+layout.svelte — brand imports + upstream audio/comments imports; upstream `notify()` with `$brandLogoRounded` icon; our karix-aware theme message handler kept; favicon reactive + upstream notification-sound block
  - src/lib/components/chat/ModelSelector/ModelItem.svelte, admin/Settings/Models.svelte — both import sets
  - admin/Analytics/Dashboard.svelte, channel/Messages/Message.svelte, channel/MessageInput/MentionList.svelte, workspace/Models.svelte, workspace/Models/ModelEditor.svelte — upstream version taken (heavily refactored), brand logo changes re-applied (`&theme=$brandVariant`, `$brandLogoCircle` fallback, karix default model image)
  - .gitignore — both sides
- Files deleted: src/lib/components/app/AppSidebar.svelte (removed upstream; our change was only its logo); stock icons in static/static and backend/open_webui/static stay deleted (ours)
- Files created:
  - backend/open_webui/migrations/versions/a7d4e2c19b60_merge_custom_with_v0_13_3.py — Alembic merge of custom head e5b7d2c94f18 + upstream head 9f6c2a8d1b43 (no schema change)
- Files modified (beyond conflicts):
  - src/routes/auth/sessions/[id]/+page.svelte (new upstream page) — logo `<img>`s → `<BrandWordmark>` as on the sign-in page
- DB migration: a7d4e2c19b60 — merge revision only; upstream adds auth_session, chat_view_state, comment, comment_reaction, notification, tool.is_active; no clash with usage_* tables
- Verified: backend compiles and imports (v0.13.3, 648 routes incl. usage, group-access, RAGFlow sync); fresh DB migrates to a7d4e2c19b60 with all tables; line audit — all 153 custom-changed files keep their added lines (only the intentional edits above differ); frontend production build passes (npm needs NODE_OPTIONS=--use-system-ca behind the corporate proxy to fetch the 4 new packages)
- Risk / regression notes: run the §8 checklist in a browser (navbar buttons, themes, usage limit, PWA); upstream's ChatParticipants still falls back to stock favicon.png (as before the merge)

## [2026-11-17] F3 / F1 — Restore "Choose model" + reset-requests buttons in the v0.13 tab bar
- Author: Claude (session ref) / reviewer: owner
- Files modified:
  - src/lib/components/chat/Navbar.svelte — moved the "Choose model" button and the admin token-reset-requests button into a `renderCustomActions(compact)` snippet. It renders in the navbar row as before, and also in `renderTabBarActions`. Since v0.13 the tab workspace (`fullWidthTabs`) hides the navbar row and shows only the tab bar's actions, so both buttons were missing whenever tabs were open. The buttons stay immediately left of Temporary Chat in both places. The compact variant (h-7) matches the tab bar height, and its label hides below the lg breakpoint.
- Files created: none
- Files deleted: none
- Config added: none
- DB migration: none
- Risk / regression notes: markup change only. The modals are unchanged and still rendered once. The tab-bar copy has no element id, to avoid duplicate ids.
- Verified: vite build; manual check needed in tabbed and non-tabbed modes on desktop, tablet and mobile.

## [2026-11-17] F1 — Token reset requests shortcut in the sidebar
- Author: Claude (session ref) / reviewer: owner
- Files created:
  - src/lib/components/layout/Sidebar/ResetRequestsButton.svelte — admin-only button with a pending-count badge. It opens the existing ResetRequestsModal and shows only while requests are pending. It has two variants: `header` (expanded sidebar, left of the Notifications bell) and `rail` (collapsed sidebar, under the pinned items/Workspace). Because the sidebar is on every page and doesn't depend on which chat tab is active, a pending request is visible even when the navbar/tab-bar button is not (e.g. a side-chat tab is active).
- Files modified:
  - src/lib/components/layout/Sidebar.svelte — import plus two `<ResetRequestsButton>` placements (header and collapsed rail)
  - src/lib/stores/usage.ts — `watchPendingResetCount()`: one shared, ref-counted 60s poll instead of one interval per button
  - src/lib/components/chat/Navbar.svelte — uses `watchPendingResetCount()` instead of its own setInterval. The navbar and tab-bar buttons are unchanged.
- Config added: none
- DB migration: none
- Risk / regression notes: admin-only, hidden at 0 pending. The modal is mounted outside the count check, so it stays open after the last request is decided. Non-admins render nothing and don't poll.
- Verified: vite build; manual check needed (expanded and collapsed sidebar, mobile drawer, several tabs open)

## [2026-11-17] F1 — Reset-requests navbar button: mobile only
- Author: Claude (session ref) / reviewer: owner
- Files modified:
  - src/lib/components/chat/Navbar.svelte — the admin reset-requests button in the navbar/tab bar now renders only when `$mobile`. On desktop and tablet the sidebar button (next to Notifications / under Workspace) is always visible, so the top-bar copy was redundant. On mobile the sidebar is a hidden drawer, so the top-bar button stays. "Choose model" is unchanged.
- Risk / regression notes: display only.
- Verified: vite build; manual check needed at desktop and mobile widths

## [2026-11-17] UI — Chat Disclaimer above the chat input (admin text)
- Author: Claude (session ref) / reviewer: owner
- Files created:
  - src/lib/components/chat/ChatDisclaimer.svelte — one muted, centred line (at most two lines) above the chat input, like ChatGPT, read from `config.ui.chat_disclaimer`. Renders nothing when empty.
- Files modified:
  - backend/open_webui/config.py — `CHAT_DISCLAIMER` env var (default '') and the `ui.chat_disclaimer` config default
  - backend/open_webui/main.py — key loaded and exposed to signed-in users as `ui.chat_disclaimer`, next to `response_watermark`
  - backend/open_webui/routers/auths.py — `CHAT_DISCLAIMER` in ADMIN_CONFIG_KEYS and AdminConfig, so it is admin-only to change
  - src/lib/components/admin/Settings/General.svelte — "Chat Disclaimer" textarea under Response Watermark
  - src/lib/components/chat/Chat.svelte — `<ChatDisclaimer />` above the main chat input, only once the chat has messages (`history.currentId`). It is not shown on the new-chat/landing screen or in side-chat/embedded tabs.
  - src/lib/stores/index.ts — `chat_disclaimer` in the config `ui` type
  - src/lib/i18n/locales/en-US/translation.json — label, description and placeholder keys
- Config added: CHAT_DISCLAIMER ('') — text shown under the chat input; empty = hidden (current behaviour)
- DB migration: none (per-key config row is created on first save)
- Risk / regression notes: empty by default, so nothing changes until an admin sets it. It is separate from Response Watermark, which still only appends to copied text.
- Verified: backend import (key, admin form field, empty default); vite build

## [2026-11-19] Admin — connection names, model groups, ENABLE_OWRF_SYNC switch
- Author: Claude (session ref) / reviewer: owner
- Branch: feature/model-groups (from merge_new_version_v0.13.3)
- Files created:
  - backend/open_webui/routers/model_groups.py — admin-only CRUD at `/api/v1/model-groups` (`GET /`, `POST /create`, `POST /id/{id}/update`, `DELETE /id/{id}/delete`). Groups are stored as one list under the `models.groups` config key: `{id, name, description, color, model_ids}`. Names are unique (ignoring case) and colors must be `#rrggbb`. `GET` also returns each group's `connections` and `connection_model_ids`, i.e. the models served by connections whose config has `group_id` set to that group. These come from `app.state.MODELS` (`urlIdx` for OpenAI, `ollama.urls` for Ollama). Deleting a group also removes its `group_id` from the OpenAI/Ollama connection configs.
  - src/lib/apis/modelGroups/index.ts — API client, shared `modelGroups` store, `loadModelGroups()` (concurrent callers share one request), `groupMembers()`, `hasConnectionLabel()`, color palette
  - src/lib/components/admin/Settings/Connections/ConnectionLabelFields.svelte — Name input + Model Group dropdown for the connection modal
  - src/lib/components/admin/Settings/Connections/ConnectionLabel.svelte — one line like the Integrations tool server rows: the name in normal row text and the group name in muted `text-gray-500`. It replaces the URL on named or grouped connections. The URL is still shown in the row tooltip and in Edit. Connections with no name and no group still show the URL.
  - src/lib/components/admin/Settings/Models/ManageModelGroupsModal.svelte — list / create / edit / delete groups. Models are picked with search. Models that are in a group through their connection are shown checked and locked ("via connection").
  - src/lib/components/admin/Settings/Models/ModelGroupChips.svelte — group labels on a model row
- Files modified:
  - backend/open_webui/transactional_sync.py — new `ENABLE_OWRF_SYNC` env switch (default **off**). When it is off, startup drops the `owrf_*` capture triggers (and their PG functions), no relay task starts, and no webhook calls are made. The outbox table and any undelivered rows are kept and are relayed if the switch is turned back on. When it is on, both `OWRF_SYNC_EVENT_URL` and `OWRF_SYNC_EVENT_SECRET` must be set, or startup fails (as before).
  - Upstream files: see the Upstream touchpoints list (main.py, AddConnectionModal, OpenAI/OllamaConnection, admin Models.svelte, docker-compose.sso.yaml)
- Config added: `ENABLE_OWRF_SYNC` (env only, default `false`, no UI); config key `models.groups`; connection config keys `name` and `group_id`
- DB migration: none. Config rows are created on first save. Turning the sync off drops the owrf triggers only.
- Risk / regression notes: **behaviour change.** Deployments that relied on the OW→RAGFlow syncer webhook must now set `ENABLE_OWRF_SYNC=true`, or the syncer stops receiving events. Model groups and connection names are admin-only and have no effect on access control or the chat model picker. The Name/Group fields are hidden for users' own direct connections. Workspace (preset) models only join a group if they are added by hand.
- Verified: backend app import; scratchpad check script (router CRUD, name/color validation, connection-derived members for OpenAI + Ollama, delete clears connection `group_id`; on real SQLite: triggers installed 15 → removed 0, no outbox rows after disable, env value parsing); svelte-check (no new errors in touched files, none in new files); eslint + prettier on the changed frontend files. Manual UI check still needed.

## [2026-11-20] Docs — RAGFlow chat assistants as Open WebUI models
- Author: Claude (session ref) / reviewer: owner
- Files created:
  - docs/RAGFLOW_MODEL_SETUP.md — admin guide: RAGFlow chat assistant + API key, Open WebUI connection (URL, Prefix ID, Model IDs `model`), task model, model settings (Function Calling = Legacy, capabilities to disable, Workspace tools), test steps, troubleshooting and limits
- Files modified: none (besides this changelog)
- Config added: none
- DB migration: none
- Risk / regression notes: documentation only; no behaviour change
- Verified: settings checked against the code (`use_builtin_tools` is off in Legacy mode, `RAG_SYSTEM_CONTEXT` default, Function Calling button order Default → Native → Legacy) and against a working HR policies model with a date tool
## [2026-11-23] Upstream merge — Open WebUI v0.13.4 into merge_new_version_v0.13.4
- Author: Claude (session ref) / reviewer: Pasupathi G
- Backup: branch `backup_release_prod_before_v0.13.4` = previous head 0ddd351d9 (unchanged)
- Merged: upstream tag `v0.13.4` (330 upstream commits) into release_prod; every custom change kept
- Conflicts resolved (ours kept, adapted to upstream's new structure):
  - src/lib/components/chat/Chat.svelte — our imports (themes, usage, ChatDisclaimer) kept with upstream's (no `setContext`); `selectedModelId` / `onChooseModel` still passed to Navbar (upstream dropped `moveChatHandler` there)
  - src/lib/components/chat/Navbar.svelte — upstream imports (no more title-generation helpers) + our custom imports; `settings` store re-imported (upstream removed it, our model-picker trigger uses it); reset-requests / model-picker modals kept; upstream `$temporaryChat` adopted
  - src/lib/components/chat/Placeholder.svelte — upstream's new folder view (FolderPlaceholder + `composer` snippet) taken as is; home view rebuilt from upstream with our changes: ChatGlance + LandingHero instead of the model heading, phone layout classes on the root (home only) and on the composer wrapper (docked at the bottom), suggestion cards `max-w-3xl` + `--sc-bleed`; upstream `$temporary` adopted
  - src/lib/components/chat/Messages/ResponseMessage.svelte — upstream gets `audioQueue`/`models` from chat context; kept `brandVariant` + `functions as localizedFunctions` in the store import
  - src/lib/components/chat/MessageInput/CallOverlay.svelte, Commands/AtCommands.svelte, src/lib/components/workspace/Models.svelte — both import sets
  - src/routes/(app)/workspace/models/create/+page.svelte — upstream moved the page body into `workspace/Models/CreateModel.svelte`; upstream page taken
- Files modified (beyond conflicts):
  - src/lib/components/workspace/Models/CreateModel.svelte (new upstream file) — default model image → `karix-icons/light-circle.svg`, as on the old create page
  - src/lib/components/AddConnectionModal.svelte — upstream removed `export let direct` (Tether replaces Direct Connections). Our connection Name / Group code still read `direct`, so the edit dialog failed to open for every connection; the three `!direct` checks are removed (the modal only edits admin connections now)
- Files created: none
- DB migration: none (upstream v0.13.4 adds no migrations; single head stays a7d4e2c19b60)
- Dependencies: upstream adds npm `diff` and pins backend `qdrant-client==1.20.0` and `av==14.0.1`. Behind Zscaler, `npm install` needs `NPM_CONFIG_CAFILE` pointing at a bundle with the Zscaler root (`--use-system-ca` was not enough this time).
- Verified:
  - backend imports as v0.13.4 with 679 routes incl. usage, group-access, model-groups and both RAGFlow sync endpoints; fresh DB migrates to a7d4e2c19b60 with usage_config / usage_ledger / usage_request
  - line audit: all 166 custom-changed files keep their added lines, except the intentional moves above (old Placeholder layout, Navbar `tick` import, create-page logo now in CreateModel.svelte)
  - custom backend hooks present: usage pre-check in `chat_completion`, `record_usage_from_ctx` in the outlet handler, `transactional_sync` lifespan, UI config flags, manifest colours
  - frontend production build passes
  - svelte-check: no undefined names in custom files after the AddConnectionModal fix (the remaining ones, e.g. `token` in Chat.svelte and `appData` in +layout.svelte, are identical in upstream v0.13.4)
- Risk / regression notes:
  - Run the browser checklist: navbar "Choose model" and reset-requests buttons (navbar and tab bar), themes and pattern background, landing page (glance, hero, cards, phone layout), usage limit banner and 429, Chat Disclaimer, response logo/name toggles, group access, model groups, RAGFlow models, SSO login.
  - New upstream features (video generation, several image models, Tether, coding agents, queued messages) are not covered by our token limits; see the deferred usage-limit fix.

## [2026-11-23] PostgreSQL app database (SQLite → Postgres migration)
- Author: Claude (session ref) / reviewer: Pasupathi G
- Branch: `feature/postgres-app-db` (from release_UAT 9f5f13106)
- Files modified:
  - docker-compose.sso.yaml — `postgres:16-bookworm` service (bookworm keeps legacy timezone names such as Asia/Calcutta that Java clients like DBeaver send; Debian 13 rejects them) (healthcheck, `owui-postgres` volume, port on 127.0.0.1 only); `open-webui` waits for it and gets `DATABASE_URL=${DATABASE_URL:-sqlite:////app/backend/data/webui.db}`, `DATABASE_POOL_SIZE`, `DATABASE_POOL_MAX_OVERFLOW`; MinIO and Redis services, volumes and env lines added commented out
  - .env.example — Postgres variables (active), MinIO/S3 and Redis (commented)
  - backend/start_windows.bat — always passes `--loop asyncio:SelectorEventLoop`. With one worker and no `--reload`, uvicorn 0.54 creates a Proactor loop on Windows before the app loads, so db.py's own policy switch comes too late and psycopg async fails. The backend has no asyncio subprocess use, so the selector loop is safe for SQLite too.
- Files created:
  - backend/scripts/migrate_sqlite_to_postgres.py — one-time copy of webui.db into the Postgres schema, in one transaction: same Alembic revision required, refuses a Postgres that has users unless `--overwrite`, FK-ordered batched insert with original IDs, JSON/boolean conversion, NUL stripping, triggers off (`session_replication_role = replica`) so the OWRF sync doesn't queue an event per copied row, sequence reset, row-count check; `--dry-run`
  - backend/scripts/tests/test_migrate_sqlite_to_postgres.py — value conversion and table-plan tests
  - docs/POSTGRES_MIGRATION.md — runbook (local and server), checks, rollback, pg_dump backups
- Files deleted: none
- Config added: `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST_PORT`; existing upstream `DATABASE_URL`, `DATABASE_POOL_*` now passed through compose. `POSTGRES_PASSWORD` is required by compose (`:?`).
- DB migration: none (schema comes from the existing Alembic chain, head a7d4e2c19b60)
- Verified:
  - unit tests: 11 passed (`uvx --with sqlalchemy==2.0.50 --with psycopg2-binary pytest backend/scripts/tests`)
  - local: Postgres 16 in Docker, Alembic created 56 tables at a7d4e2c19b60; copied a snapshot of the local webui.db (55 tables, 1 448 rows incl. 88 chats, 520 messages, 415 config keys, 249 usage-ledger rows); row counts match and a value-by-value comparison of all 14 806 values found 0 differences
- Risk / regression notes:
  - `owrf_event_outbox` is created at startup only with `ENABLE_OWRF_SYNC=true`; start once with sync on before copying, or its rows are skipped (the script says so)
  - legacy tables Alembic no longer creates (`config_old`, `document`, `chatidtag`) are copied only if present in Postgres; they were empty locally
  - the server `.env` must set `POSTGRES_PASSWORD` before the next `docker compose up`, even before the switch
  - from source on Windows, `DATABASE_URL` must use `127.0.0.1`: psycopg async hangs resolving `localhost`
  - `DATABASE_URL` must never be empty (Open WebUI reads the empty value instead of falling back to SQLite)

## [2026-11-24] Rolled back: tool credentials export and open Postgres port
- Author: Pasupathi G
- Reverted: `574b286e1` (tool credentials export) and `c2d268cc1` (Postgres port on all interfaces). The code is back to `2d025916d`.
- Reason: the export kept a second, decryptable copy of every user's COSEC password, and Postgres was reachable from the network. Not needed now.
- To bring it back: `git cherry-pick 574b286e1` (and `c2d268cc1` only if another machine must connect). Both stay on branch `feature/tool-credentials-export`, with docs/TOOL_CREDENTIALS_EXPORT.md.
- DB: nothing to undo where the export was never turned on. Where it was, drop the copy: `DROP SCHEMA integration CASCADE;` and drop the reader role.

## [2026-11-25] Permissions — separate switches for editing user messages and model replies
- Author: Claude (session ref) / reviewer: Pasupathi G
- Branch: `feature/separate-response-edit` (from release_UAT 77b441fea)
- Requirement: allow users to edit their own messages but not the model's replies (or the other way round). Upstream's single `chat.edit` permission controlled both Edit buttons.
- Files modified:
  - backend/open_webui/config.py — `USER_PERMISSIONS_CHAT_EDIT_RESPONSE`; `edit_response` in the default chat permissions
  - backend/open_webui/routers/users.py — `ChatPermissions.edit_response`
  - src/lib/constants/permissions.ts — `edit_response` default
  - src/lib/components/admin/Users/Groups/Permissions.svelte — "Allow User Message Edit" (`chat.edit`) and new "Allow Response Edit" (`chat.edit_response`)
  - src/lib/components/chat/Messages/ResponseMessage.svelte — reply Edit button uses `chat.edit_response`
  - src/lib/i18n/locales/en-US/translation.json — two labels
- Files created / deleted: none
- Config added: `USER_PERMISSIONS_CHAT_EDIT_RESPONSE` (true/false). Unset, it takes the value of `USER_PERMISSIONS_CHAT_EDIT`, so a server that turned editing off by env keeps reply editing off too.
- DB migration: none. Saved permissions without the new key get it from the env default (backend) and `true` (admin panel form).
- Enforcement: UI only, the same as upstream `chat.edit` — the Edit button is hidden; the chat-save API does not check either permission.
- Verified: backend files compile; env fallback checked for all combinations; prettier check passes on changed frontend files; translation JSON parses.
- Risk / regression notes:
  - if "Allow Chat Edit" was already turned off in the Admin Panel (saved permissions), reply editing comes back after this deploy, because the saved permissions have no `edit_response` key and the env default is true. Turn off "Allow Response Edit" once after deploying.
  - admins always see both Edit buttons (unchanged).

## [2026-11-25] Row hover highlight in settings
- Author: Claude (session ref) / reviewer: Pasupathi G
- Branch: `feature/separate-response-edit`
- Requirement: long settings lists need a visual guide from a label to its switch.
- Files modified:
  - src/lib/components/admin/Users/Groups/Permissions.svelte — hover highlight on every permission row (scoped style)
  - src/lib/components/common/InterfaceSettings.svelte — hover highlight on interface setting rows (user Settings › Interface and Admin › Default Interface Settings)
- Config / DB: none
- Not changed: "iframe Sandbox Allow Same Origin" stays off by default. Turning it on lets HTML shown in those iframes (model output, tool output, files) run with the app's origin and read the logged-in user's token. If needed, an admin turns it on in Admin › Settings › General › Default Interface Settings.
- Verified: prettier passes on the changed Svelte files.

## [2026-11-27] MCP — per-connection switch for MCP App widgets
- Author: Claude (session ref) / reviewer: Pasupathi G
- Branch: `feature/mcp-apps-toggle` (from release_UAT 0354d642f)
- Requirement: the Atlassian Jira MCP widget renders as an empty dark box. It needs browser storage, which the `srcdoc` sandbox (no `allow-same-origin`) denies. Upstream closed this as a known limitation (open-webui#34179) with no setting to turn widgets off.
- Change: new switch "Show MCP App widgets" in Admin › Settings › External Tools › (MCP connection), saved as `config.enable_apps`, default on. Off: the tool returns only its text result, so no widget is shown; the model gets the same content as before. The app RPC endpoint refuses calls for that connection. The client still advertises `io.modelcontextprotocol/ui`, so the server's text result does not change.
- Files modified: see the touchpoints above (5 files)
- Config: no env var. Connections seeded by `TOOL_SERVER_CONNECTIONS` can set `"config": {"enable_apps": false}`. Saved in the database, applies on the next tool call without a restart.
- DB migration: none. Connections without the key keep widgets on.
- Not changed: no `allow-same-origin` on the app frame (it would expose `localStorage.token`).
- Verified: scratch check with the project venv — switch on returns `MCPAppResult`, off returns the identical text list; prettier passes on the Svelte and translation files; translation JSON parses.
- Upstream merge: drop this change if upstream adds its own toggle for MCP Apps.

## [2026-12-01] OAuth client name — "Karix One"
- Author: Claude (session ref) / reviewer: Pasupathi G
- Branch: `feature/oauth-client-name` (from release_UAT)
- Requirement: the OAuth 2.1 consent screen for MCP servers (e.g. Atlassian) showed "Open WebUI".
- Change: `client_name` sent during dynamic client registration is now "Karix One".
- License basis: LICENSE branding exception (i), at most 50 end users in any rolling 30 days. One UI has about 10 users. If usage goes above 50, restore 'Open WebUI' or get an enterprise license.
- Files modified: backend/open_webui/utils/oauth.py
- Config / DB: none. Already registered clients keep the old name until they are registered again: re-save the MCP connection with OAuth 2.1 (new registration), then sign in again.
- Upstream merge: keep the LICENSE comment; re-apply the name.

## [2026-11-24] Tool credentials export (COSEC username/password for another app)
- Author: Claude (session ref) / reviewer: Pasupathi G
- Branch: `feature/tool-credentials-export` (from release_UAT 50d55101e)
- Requirement: another application needs each user's COSEC username and password from the tool's user valves, read through a select-only DB user, without depending on One UI's tables. A plain DB trigger can't do it: with `ENABLE_VALVE_ENCRYPTION=true` the valves are a Fernet string keyed from `WEBUI_SECRET_KEY`, which must not be shared (it also signs logins).
- Files created:
  - backend/open_webui/tool_credentials_export.py — off unless `TOOL_CREDENTIALS_EXPORT` (+ key) is set; PostgreSQL only. Creates `integration.user_tool_credentials` at startup (outside Alembic); upserts username + Fernet-encrypted password (separate `TOOL_CREDENTIALS_EXPORT_KEY`) on valve save, deletes the row when either field is cleared or the user is deleted. Never fails the user's save; no secrets in logs. Startup refuses a missing or invalid key.
  - backend/scripts/export_tool_credentials.py — one-time backfill from valves saved before the export was on
  - backend/scripts/tests/test_tool_credentials_export.py — spec parsing, field extraction, off by default, key validation, encryption round trip
  - docs/TOOL_CREDENTIALS_EXPORT.md — settings, turning on, read-only role SQL, reading the password, turning off, upgrade check
- Files modified: backend/open_webui/models/tools.py, backend/open_webui/models/users.py, backend/open_webui/main.py, docker-compose.sso.yaml, .env.example (see touchpoints)
- Config added: `TOOL_CREDENTIALS_EXPORT`, `TOOL_CREDENTIALS_EXPORT_KEY` (both empty by default = off)
- DB migration: none in Alembic; the `integration` schema and table are created at startup only when the export is on
- Verified (local Postgres, export on only for the test processes):
  - unit tests: 20 passed (incl. the earlier migration-script tests)
  - backfill copied the one saved COSEC login; a real save through `Tools.update_user_valves_by_id_and_user_id` re-exported it; the password decrypts with the shared key and is not stored in plain text
  - clearing the password removes the row; a tool not listed is ignored; deleting the user removes the rows
  - select-only role: reads the table; `"user"` read, insert and creating tables in `public` all denied
  - backend starts with the export on and logs `Tool credentials export enabled for: cosec_attendance`; with the variable set but no key, startup stops with a clear error
  - test schema dropped afterwards
- Risk / regression notes:
  - off by default: with the variables empty nothing is created and both hooks return immediately
  - the backfill must use One UI's `WEBUI_SECRET_KEY`. Locally, `start_windows.bat` takes the key from `backend/.webui_secret_key`, not from `.env`, so run the backfill with that key (in Docker, run it in the container)
  - deleting a tool leaves its exported rows
  - upstream merge: if the valve save or user delete functions change, re-apply the two calls; save the COSEC valves once and check `updated_at`

## [2026-11-24] Postgres port published on all interfaces
- Author: Pasupathi G
- Files modified: docker-compose.sso.yaml — `postgres` port `127.0.0.1:${POSTGRES_HOST_PORT:-5432}:5432` → `${POSTGRES_HOST_PORT:-5432}:5432`, so the app reading `integration.user_tool_credentials` can connect from another machine; docs/POSTGRES_MIGRATION.md, docs/TOOL_CREDENTIALS_EXPORT.md updated (new "Network access to Postgres" section)
- Risk / regression notes: every Postgres login, including the owner, is reachable from the network. Docker-published ports bypass ufw/firewalld; restrict 5432 to the reading app's IP in the `DOCKER-USER` chain or a security group, and use strong passwords.

## [2026-12-01] Restored: tool credentials export and open Postgres port
- Author: Claude (session ref) / reviewer: Pasupathi G
- Branch: `feature/restore-tool-credentials-export` (from release_UAT afb0fc191)
- Requirement: the other app needs the COSEC logins after all (see the 2026-11-24 rollback above).
- Change: cherry-picked `574b286e1` (tool credentials export) and `c2d268cc1` (Postgres port on all interfaces) unchanged. Code, env variables, docs and tests are as described in the 2026-11-24 entries.
- Config: `TOOL_CREDENTIALS_EXPORT`, `TOOL_CREDENTIALS_EXPORT_KEY` in `.env` (export stays off while empty); Postgres published as `${POSTGRES_HOST_PORT:-5432}:5432` on all interfaces.
- Read-only user: `cosec_reader`, SELECT on `integration.user_tool_credentials` only (SQL in docs/TOOL_CREDENTIALS_EXPORT.md, step 3).
- Risk (accepted by owner): a second copy of every user's COSEC password, decryptable with the export key; Postgres logins can be tried from the network, so restrict port 5432 to the reading app's IP in the `DOCKER-USER` chain or a security group, and use strong passwords for the owner and `cosec_reader`.

## [2026-12-04] Admin › Users — bulk role change, bulk delete, user count, row hover
- Author: Claude (session ref) / reviewer: Pasupathi G
- Branch: `feature/admin-bulk-users` (from release_UAT)
- Requirement: change roles and delete several users at once, see the total user count, and a hover highlight on user rows.
- Files created: src/lib/components/admin/Users/UserList/BulkActions.svelte — selection bar: count, Clear, Change role (Admin / User / Pending), Delete, confirmations and a summary toast
- Files modified: see the touchpoints above (UserList.svelte, en-US translation.json)
- Behaviour:
  - a checkbox on each row and select-all for the current page; your own account cannot be selected; changing page or search clears the selection
  - each bulk action calls the existing single-user endpoint once per user, 4 at a time, so the backend's rules and audit events are unchanged (primary admin protected, no self-delete)
  - bulk delete skips admins, the same as the single Delete button; making users Admin asks for confirmation; users already in the chosen role are skipped
  - toolbar shows "N users", or "N of M users" while searching
- Not changed: the over-50-users notice ("Running Open WebUI for a team?") stays. It is LICENSE-covered branding and only appears above 50 users, where the branding exception no longer applies.
- Config / DB: none. No backend change.

## [2026-12-04] Upstream merge — Open WebUI v0.13.5 into merge_new_version_v0.13.5
- Author: Claude (session ref) / reviewer: Pasupathi G
- Backup: branch `backup_release_prod_before_v0.13.5` = release_prod b0aee27f9 (unchanged)
- Base: `feature/admin-bulk-users` (release_UAT + bulk user actions); merged upstream tag `v0.13.5` (358 upstream commits)
- LICENSE: unchanged between v0.13.4 and v0.13.5
- Conflicts resolved (39 files):
  - model profile images (16 files): upstream adds a `&v=<updated_at>` cache buster; our `&theme=<brandVariant>` kept in front of it
  - colour classes: upstream renamed `gray-*` to a new `base-*` palette; our extra classes re-added on upstream's lines (UserMenu `pm-head`, EditGroupModal tab classes, SettingsModal size, Sidebar wordmark link, ConsecutiveDetailsGroup `tool-chevron`); UserList, BulkActions and ConnectionLabel switched to `base-*`
  - backend/open_webui/config.py — upstream removed the Arena evaluation models (replaced by routers); our Arena logo change dropped with it, our three UI flags kept next to `router.models`
  - Settings/Evaluations/ArenaModelModal.svelte, Model.svelte — deleted as upstream (Arena removed)
  - routers/openai.py, utils/middleware.py, Navbar.svelte, AtCommands.svelte, Placeholder.svelte imports — both sides (Terminal → Machine renames taken from upstream)
  - Admin connections (Ollama/OpenAI) — upstream made the URL a button that opens the connection settings; our name + group label is shown inside the same kind of button
  - src/routes/+layout.svelte — upstream's new styled `Toaster` component taken; our Karix-theme toast override dropped (the Karix theme sets `dark`, which the new Toaster follows)
  - Settings/General.svelte — our theme picker stays in Appearance; upstream's new Theme colours row kept, keyed on `$theme`; themeMode.ts re-applies custom colours after a theme switch
  - src/app.html — upstream's theme-colour bootstrap added next to our Karix favicon and splash
  - Placeholder.svelte — Chat Glance, Landing hero and suggestion-card layout kept; upstream's Continue folders and Recent chats added inside our layout
  - workspace/Models.svelte, Models/ModelEditor.svelte — upstream files taken, our 3 + 5 lines re-applied (theme param, Karix fallback logo, Karix default model image)
  - apple-touch-icon.png (2) — stay deleted (we use karix-icons/apple-touch-icon.png)
- Also changed: Appearance.svelte drops OLED Dark (upstream removed it; app.html converts a saved OLED choice into Dark with a black custom colour)
- DB migration: 4 upstream revisions + our merge revision `f1c8e3a7b250` (single head)
  - `c4e1a7d93b20` access grants 'terminal' → 'machine'
  - `b7d4f1a2c960` new `resource_tag` table (chat/note tags move out of `meta.tags`), `note.folder_id`
  - `d2f86c0b41ae` new `folder_view_state` table
  - `5e7a2c9d4b13` chat history moves from the `chat.chat` JSON into `chat_message` rows (+ `chat_message.data`); batches of 100 chats; old and new versions cannot run side by side
  - Tested on a copy of the local Postgres DB: 100 chats, 577 messages, 184 tags moved, ended at f1c8e3a7b250 in about 52 s
- Dependencies: backend `asyncssh==2.24.1` (new), `redis` 8.0.1 → 8.2.0; no npm changes
- Verified:
  - backend imports as v0.13.5 with 706 routes incl. usage, model groups, group access, RAGFlow sync and MCP app RPC; fresh SQLite DB migrates to f1c8e3a7b250 with usage tables and the new upstream tables
  - line audit: all 169 custom files keep their added lines except the intentional rewrites listed above
  - our backend code does not read `chat['history']`, so the history move does not affect usage, Chat Glance or RAGFlow sync
- Risk / regression notes:
  - Back up the prod database before deploying; stop all One UI containers, then start the new version (the history migration runs once at start)
  - Visual check of themes: upstream's `base` palette replaced `gray`, and our themeMode.ts still sets the old `--color-gray-*` overrides (Dark, Karix)
  - Landing page: upstream shows Recent chats instead of the suggestion cards once a user has chats; we keep the cards (see the Placeholder.svelte touchpoint)
  - Upstream changes worth knowing: default RAG prompt now asks for source numbers per claim; Docling in One UI uses background jobs (RAGFlow's Docling is separate); new env `TOOL_OUTPUT_MAX_CHARS`, `RAG_FULL_TEXT_THRESHOLD`

## [2026-12-04] OAuth groups — ignore spaces around department names
- Problem: on the server, "Technical Support" appeared twice. Some people's Entra `department` value is "Technical Support " (trailing space), and group sync compares names exactly, so it created a second group and put those people in it.
- Change: `update_user_groups` trims spaces around each name from the group claim, drops blank names and repeats before matching, creating or removing groups.
- Effect on existing data:
  - nobody is added to a space-suffixed group any more; at each person's next SSO sign-in they join the trimmed group and leave the duplicate
  - the duplicate group stays (empty over time) with its own access grants; copy its model/knowledge/tool access to the main group, then delete it
  - a blank department now leaves the person's groups unchanged (before, it moved them into a group named " ")
- Files: backend/open_webui/utils/oauth.py (see Upstream touchpoints); backend/scripts/tests/test_oauth_group_names.py (new)
- Tests: `cd backend && uv run --with pytest python -m pytest scripts/tests/test_oauth_group_names.py -q`

## [2026-12-05] Email draft card — ```email blocks render like a mail draft
- Branch: `feature/email-draft-card` (from release_UAT)
- Requirement: when the assistant drafts an email, show it as a draft card (recipients, subject, body) with Copy and Open in mail app, like other chat apps do.
- Files created:
  - src/lib/utils/emailDraft.ts — `parseEmailDraft` (To/Cc/Bcc/Subject header lines, then the body), `buildMailto`, `bodyToPlainText`, `MAILTO_MAX_LENGTH`
  - src/lib/utils/emailDraft.test.ts — parser, streaming and mailto injection tests
  - src/lib/components/chat/Messages/EmailDraft.svelte — the card: subject, View source, Copy email body (rich text), Open in mail app; Recipients/Cc/Bcc/Subject rows; body through `Markdown` with `allowHtml`/`allowRemoteContent` off
- Files modified: CodeBlock.svelte, en-US translation.json (see Upstream touchpoints)
- Model side: `owui-workspace/skills/email-draft.md` (local) tells the model to write drafts as ```email blocks; attach it to the models that should use it.
- Security: the block is untrusted model output. Headers render as text with control characters removed; the body's HTML and images render as text; each mailto field is URL-encoded on its own, so a field cannot add recipients or headers; only `mailto:` links are built; nothing is sent, the mail app opens a draft for the user to review.
- Long emails: mailto links over 1800 characters open without the body, and the body is copied for pasting (some mail apps cut long links).
- Tests: `npx vitest run src/lib/utils/emailDraft.test.ts` (9 passed)

## [2026-12-05] Announcement ribbon — all admin banners in one rotating bar
- Branch: `feature/announcement-banners` (from feature/email-draft-card)
- Requirement: several banners took one row each and looked cluttered; show announcements so they stand out, even with four at once.
- Files created: src/lib/components/common/AnnouncementBar.svelte — one slim pill as wide as the landing content, lightly tinted with the current message's type colour (Error red, Warning amber, Success green, Info blue) and a thin coloured outline, centred text, a coloured dot (pulsing on errors and warnings) and the type in colour; most severe first; rotates every 6 s (paused on hover, focus or while the list is open); text too long for the bar scrolls once like a ticker (a lone message replays it); ‹ 2/4 › controls, a chevron that opens every announcement as a list, ✕ per message; "Learn More" uses the banner's own http(s) link; reduced-motion users get no animation
- Files modified: Navbar.svelte, Placeholder.svelte, stores/index.ts, en-US translation.json (see Upstream touchpoints)
- Spacing: only when both the ribbon and At a glance show, the glance cards move down so they don't touch the ribbon; with either one off the layout is unchanged
- Fixes on the way: upstream's Banner "Learn More" ignored the banner URL (always `/` or whitepaper.pdf); the ribbon uses the configured link
- Dismissal: unchanged — a dismissible banner stays hidden (localStorage `dismissedBannerIds`); a non-dismissible one hides until the page reloads
- Content: admin-written markdown, sanitised with DOMPurify before rendering; only http(s) links are offered

## [2026-12-07] Fix — "At a glance" cards missing after a page refresh

- `src/lib/components/chat/Placeholder/ChatGlance.svelte` — the most-used-model lookup read `$models.find(...)` while the models list was still `null` on a fresh load. The error stopped the cards from drawing until the next in-app New Chat. The lookup now falls back to an empty list until models load.

## [2026-12-08] Group Access tab — Grant all per model, per-category counts, Integration tools

- Why (owner): granting a group a model meant ticking its tools, skills and knowledge one by one, and tools from Settings › Integrations (e.g. the Jira MCP server) were missing from the tab, so models using them could not be fully granted here.
- `src/lib/components/admin/Users/Groups/AccessTab.svelte`
  - Each model row shows one summary pill of what the group can use per category (`Tools 1/2 · Skills 2/2 · Knowledge 0/1`; an item shared with everyone counts as usable), coloured by the model's real state: green = model ticked and everything granted, amber = model ticked but something missing, grey = model not ticked yet.
  - One fixed-width action: **Grant all** (ticks the model and everything it uses) until complete, then **Remove all** (unticks the model and its dependencies, keeping any another ticked model still uses). Models that use nothing show no pill or button (the checkbox does the same).
  - The chevron (or the counts) expands the row to tick/untick each dependency, grouped by category.
  - Tool rows from Integrations carry an "Integration · MCP/OpenAPI" badge.
- `backend/open_webui/routers/group_access.py`
  - GET lists ENABLED tool servers under `tool` with the ids models store in `toolIds` (`server:mcp:<id>`, `server:<id or index>`), marked `integration`. Disabled connections are not listed and never changed.
  - POST grants/revokes them in the connection's `config.access_grants` (same list the Integrations editor writes): only this group's `read` entry is added or removed; other groups, users, everyone and write entries are kept. One config save, then `CONFIG_TOOL_SERVERS_UPDATED`.
- `src/lib/apis/groupAccess/index.ts` — `integration` on tool items.
- `src/lib/i18n/locales/en-US/translation.json` — 8 keys.
- Tests: `backend/scripts/tests/test_group_access_integrations.py` (enabled only, ids, grant/revoke keep other entries, disabled untouched, tool servers off) — 5 passed. svelte-check: no errors in the changed files.

## [2026-12-09] Automations "Notify me" + remove items from the Inbox

- Why (owner): an automation's result was only visible by opening its chat; users want it in the bell (Inbox) like other activity. Inbox items could not be removed once read.
- Notify me (off by default) in the automation editor (Properties) and the create modal toolbar. When on, each SUCCESSFUL run adds an "Automation finished" item for the automation's OWNER only: title = automation name, preview = the reply as plain text, up to ~300 chars with one line per paragraph or bullet ("• ", thinking blocks and markdown stripped); the Inbox shows up to 4 lines of it and the whole preview on hover. Clicking it opens the run's chat (channel automations: the channel message). Failed runs keep upstream's "Automation failed" item; nothing is doubled.
- The Inbox item is written in the run record's transaction, inside a savepoint, so an Inbox failure never loses the run; the live bell update follows the commit. Needs notifications enabled (`ENABLE_NOTIFICATIONS`, default on) and the owner's Automations feature (as for any automation).
- Inbox: every READ item (any kind: comments, mentions, automation failed/finished, calendar, announcements) shows a × ("Remove from list") that deletes that item for the user (`DELETE /api/v1/notifications/inbox/{id}`, own items only, 404 otherwise); other open tabs refresh via the existing socket event.
- Files: see the touchpoints above; new test `backend/scripts/tests/test_automation_notify.py` (notify on/off, owner only, channel link, failed run unchanged, remove own item only, preview text) — 6 passed.
- svelte-check: no new errors except 3 of the pre-existing untyped-`i18n` kind in AutomationModal.svelte (one per new translated string).

## [2026-12-09] ask_user — "Island" ask dialog; chat input blocked until answered or closed

- Why (owner): redesign the ask_user card to the "Island" design (claude.ai artifact) and stop users from sending a new message while a question waits.
- Island dialog: centred over the dimmed, blurred chat pane (messages + composer; the sidebar stays usable), max 540px wide (phone: screen minus 32px), scrolls when tall. Header: model colour square + name, dot progress (current = wide accent pill, answered = light accent, pending = grey; hover/focus shows the answer, click jumps), × close. Body: optional header, question (18px), answers as pills with 1-9 key hints (hidden on touch) when all are short with no description, otherwise as a list of full-width rows (label over description); "Recommended" tag on the first option; no focus ring on the dialog itself; free-text textarea when a question has no options. Footer: "or type your own", ‹ Back, Skip, Next/Submit pill, red hint line.
- Behaviour: a pick auto-advances after 250 ms (not on the last question); Next needs an answer (hint otherwise); Skip moves on / submits; Submit needs at least one answer and sends only the answered questions. Keys: 1-9 pick, Enter next/submit, ← back, Esc close. Timeout still cancels. Only the dots animate; reduced motion respected.
- Colours use the theme tokens (accent, lines, ink, surface, shadows), so every theme and dark mode fit.
- Input blocking, three layers: composer inert + faded with the placeholder "Answer or close the question above to continue"; `submitHandler` refuses new messages (also keyboard shortcuts and embed cards posting prompts); the scrim covers the pane. Unblocks on submit, close/Esc or timeout.
- Same confirm/cancel payloads (skipped questions are left out of `answers`).
- Fix: closing the questions told the model "Error: tool call rejected by user.", so models (e.g. gpt-oss) asked the same questions again. Closing (or a timeout) now tells the model the user chose not to answer, not to call ask_user again for them, to continue with stated assumptions and to ask briefly in plain text only if essential. Other tools' rejections are unchanged.
- Option labels: the tool's instructions now say the label is the answer itself and never a generic word (gpt-oss used "Recommended"/"Alternative" as labels with the real answer in the description). As a safety net the dialog shows the description as the answer when the label is only a generic word; the answer sent back is unchanged.

## [2026-12-10] "One UI" in the server connection error; no sponsorship card in the Users list

- Why (owner): errors read "Open WebUI: Server Connection Error"; the product is One UI. The admin Users list showed an Open WebUI sponsorship / enterprise card above 50 accounts.
- Licence: both are Open WebUI branding (LICENSE clause 4). Allowed under clause 4(i): prod had 30 accounts, 30 active in the last 30 days (checked 2026-12-10). Re-check before the active users in any 30 days pass 50; above that, branding changes need written permission or an enterprise licence.
- All 9 "Open WebUI: Server Connection Error" messages (OpenAI-compatible connections, audio/TTS/STT) now say "One UI: Server Connection Error".
- The "Running Open WebUI for a team?" card (shown above 50 accounts without a licence) is removed from Admin > Users. Its translation keys stay unused, so upstream locale merges stay clean.
- The Account Activation Pending overlay, the server connection error page (`/error`) and the generic error page showed the OI logo in the top-left corner; they now show the Karix wordmark, as on the sign-in page (light/dark follows the theme).
- Chat participant avatars that fail to load fall back to the Karix circle logo instead of the OI favicon.
- Checks: backend files compile; svelte-check reports no new errors (UserList.svelte: 38 pre-existing before, 37 after; no errors in the three logo files).

## [2026-12-11] Embed cards can open a file in the Preview panel

- Why (owner): the onboarding tool's new "Review documents" card (verification success) should open each document at full size on the right, like a cited file.
- src/lib/components/chat/Chat.svelte: an embed iframe can post `{type: 'preview:open', fileId, title}` or `{type: 'preview:open', url, title}`. A One UI file id (UUID) opens like a cited file (image, PDF and Word viewers); an http(s) URL opens as an embedded page. Accepted only from our own embed iframes (`isEmbedWindow`) or same-origin, and only from the chat the card belongs to. The card's frame stays sandboxed (no `allow-same-origin`); the files API still checks the user's access to the file.
- Tool side (owui-workspace, not in git): onboarding tool v0.18.0 builds the card; valves `REVIEW_FILE_MODE` = `copy` (server copies the http MinIO files into One UI) or `direct` (browser uses https/S3 URLs as given).
- Checks: svelte-check reports no errors in Chat.svelte; the card was tested in a sandboxed frame (click posts the message) and against a local fake n8n/MinIO in both modes.

## [2026-12-12] Fix — table Copy / Export buttons covered the last column heading

- Why (owner): Jira assistant answers are now tables, and on hover the Copy and Export-to-CSV buttons sat on top of the last heading (e.g. "UPDATED").
- src/lib/components/chat/Messages/Markdown/MarkdownTokens.svelte: the last header cell gets extra right padding (`pr-14!`) so the buttons sit in empty space; the button group gets a rounded translucent background so headings scrolled under it on wide tables don't show through. Applies to every Markdown table in chat.
- Checks: Prettier clean. Not checked in a browser by Claude (extension offline); the owner asked to release after the local dev server picked it up.

## [2026-12-07] Router models — System One proxy for Kev

- Why: Kev (and other System One servers) only serve `POST /v1/systemone`, while router models call the OpenAI Decisions format at `{base}/decisions`. Laya on Verdict serves `/v1/decisions` and needs no proxy.
- New file `backend/open_webui/utils/systemone.py`: turns the router's Decisions request into System One (`input` → `state`, each predicate → a `noul` question keyed by its name), posts it to `{base}/systemone` (Bearer key if set, 15 s HTTP timeout, router's 5 s limit still applies) and turns `answers.<name>.noul` back into predicate probabilities. The existing `parse_decision_scores` still validates every answer, so a missing, extra, refused or out-of-range answer fails the call and the router falls back to its default routes.
- Switch: Admin › Router models › edit › Decisions API › "Use System One proxy", off by default. Off = unchanged `/decisions` call.
- Tests: `backend/scripts/tests/test_router_systemone.py` (translation both ways, bad answers, toggle on/off/missing; optional live check with `SYSTEMONE_TEST_URL`).
- Files modified: configs.py, router_models.py, RouterModelModal.svelte, en-US translation.json (see Upstream touchpoints)

## [2026-12-14] Router models — Patterns match the latest user message (switchable)

- Why (owner): upstream matches Patterns against every message in the chat, including the assistant's replies. Once the HR policy model answered with the word "policy", a policy Pattern caught every later question in that chat, even "what is my leave balance?". The Kev routing test (168 labelled HR messages) needs Patterns to settle leave-policy vs leave-data ties, so they must only look at the new question.
- New router model setting `meta.patterns_latest_message`, default **on**: Patterns check only the newest user message. Off = upstream behaviour (whole conversation). Router models saved before this change have no value and get the new default.
- Admin › Router models › edit › Patterns: "Match latest user message only" switch under the pattern list.
- Conditions (Decisions API) are unchanged: they still receive the whole conversation, and the default prompt judges the latest message.
- Tests: `backend/scripts/tests/test_router_patterns.py` (missing setting and on → earlier "policy" reply ignored; off → whole conversation; latest message still matches; latest user message found behind an assistant turn; schema default). Run with the System One tests: 24 passed, 1 live test skipped.
- Files modified: configs.py, router_models.py, RouterModelModal.svelte, en-US translation.json (see Upstream touchpoints)

## [2026-12-14] Router models — routed model brings its own tools and default filters

- Why (owner): an HR router sent "what time did I punch in?" to the attendance manager, but the attendance tools (`cosec_attendance`, `time_calculator`) were missing until the user switched them on under More. The chat screen picks default tools and toggle filters from the selected model, which is the router (none); the server then routed but only used what the screen sent. System prompt, params, knowledge and skills already followed the routed model.
- `add_routed_model_defaults` adds the routed model's `toolIds` and `defaultFilterIds` to the request (kept in order, no duplicates, the user's own selections kept). Tool-server ids (`server:...`) are skipped when tool servers are disabled. Only for chat-screen requests (`session_id`); API callers still choose their own tools. Access checks are unchanged (`get_tools`, `connect_mcp_server`, filter pipeline).
- Not covered: default features (web search, image generation, code interpreter) still come from the selected (router) model.
- Tests: `backend/scripts/tests/test_router_defaults.py`. With the other router tests: 29 passed, 1 live test skipped. Not yet checked in a running One UI.
- Files modified: router_models.py, middleware.py (see Upstream touchpoints)

## [2026-12-14] Chat — "Thinking..." row while waiting for the first reply text

- Why (owner): between sending a message and the first status or text (router decision, model start-up), the reply showed only a lone blinking bar, which looked stuck.
- New `src/lib/components/chat/Messages/ThinkingIndicator.svelte`: three bouncing dots and a shimmering "Thinking..." label, styled like the other status rows (`role="status"`, dots still under reduced motion).
- `ResponseMessage.svelte`: the blinking cursor stays while text streams; before any text or status the Thinking row shows instead. Once a status (e.g. "Checked the time") appears, the status row takes over as before.
- Reuses the existing "Thinking..." translation key. Prettier clean; compiled by the Vite dev server.

## [2026-12-17] Router models — Chat completions as the Decisions API (GPT-6 Luna on Spark)

- Why (owner): add a Jira route to the HR router and score conditions with `gpt-6-luna`. Spark (`https://spark.karix.ai/v1`) serves it only at `/chat/completions`; `/decisions` and `/systemone` answer 405, so the router fell back to its default route on every message.
- New file `backend/open_webui/utils/chat_decisions.py`: turns the router's Decisions request into one chat request (system prompt asking for a JSON object of probabilities; the rendered Decisions prompt and every condition, `route_N: Condition: ...`, in the user message; `max_completion_tokens` 400 for models that reason first; no `temperature`, which gpt-6-luna rejects). Posts to `{base}/chat/completions` (Bearer key, 15 s HTTP timeout, router's 5 s limit still applies). Reads the first `{...}` in the reply; a condition left out scores 0; anything else that is not a 0–1 number, no JSON, or a non-200 status is an error, so the router uses its default route.
- Settings: Admin › Router models › Decisions API › "API format" replaces the "Use System One proxy" switch: Decisions (default, `{base}/decisions`), System One (`{base}/systemone`, Kev), Chat completions (`{base}/chat/completions`). Routers saved with the switch on keep calling System One (read on load, on save and at routing time) and are saved with `api_format: 'systemone'` from then on.
- Evidence: 245 labelled messages (attendance, HR policy, Jira, general, Jira look-alikes), offline probe in owui-workspace/decisions-gateway: gpt-6-luna with conditions only scored 99.6% in 3 runs (Kev-4B best 95.9% with extra patterns), p50 ~1.3 s, max 4.1 s, ~450 input + ~85 output tokens per message.
- Checked in a running One UI (local General Router on gpt-6-luna, threshold 0.25, Jira and default routes pointed at test pipes): 30 of 31 mixed chat messages routed right; the miss was "is next Monday a holiday in Hyderabad?". The attendance condition now names the company holiday calendar, "is a given day or date a holiday" and our office cities, and excludes other countries' holidays and festivals: 24/24 on a holiday set twice, 99.6-100% on the 245 messages in 3 runs. The condition wording lives in the router settings, not in code.
- Tests: `backend/scripts/tests/test_router_chat_decisions.py` (request shape, replies with code fences or text around the JSON, missing condition, bad values and replies, client chosen per `api_format` incl. old switch, settings validation, HTTP through a local stub server incl. errors; optional live check with `CHAT_DECISIONS_TEST_URL` and a key file). With the System One tests: 45 passed (live gpt-6-luna included), 1 skipped (Kev live).
- Files modified: configs.py, router_models.py, RouterModelModal.svelte, en-US translation.json (see Upstream touchpoints)

## [2026-12-18] Upstream merge — Open WebUI v0.14.1 into merge_new_version_v0.14.1
- Author: Claude (session ref) / reviewer: Pasupathi G
- Backup: branch `backup_release_prod_before_v0.14.1` = release_prod 9bf388ae5 (pushed, unchanged)
- Base: `release_prod` 9bf388ae5; merged upstream tag `v0.14.1` (1003 upstream commits since v0.13.5)
- LICENSE: unchanged
- Conflicts resolved (58 files); decisions:
  - model profile images (11 files): upstream's new rounding classes kept with our `&theme=` param; fallbacks to the Karix logo guarded against reload loops
  - routers/configs.py, utils/router_models.py: upstream's new `engine: structured_outputs` kept beside our `api_format` (Decisions, System One, Chat completions); upstream's 5 s cap on the Decisions call dropped (each client keeps its 15 s timeout)
  - our `add_routed_model_defaults` removed: upstream now applies the routed model's tools and default filters itself (`routed_defaults` in middleware.py); `scripts/tests/test_router_defaults.py` deleted with it
  - utils/machines/managed.py: upstream's copy taken (upstream fixed the Windows `/tmp` problem)
  - automations: upstream's new `triggers` + `action` data taken; our `notify` field, run result preview and "Notify me" Inbox item re-applied; Notify row added to the new AutomationModal too
  - admin Settings/General.svelte: upstream moved feature switches to a new Features.svelte; our 4 settings (Chat space at a glance, response model name, response model logo, chat disclaimer) moved there
  - SettingsModal: upstream's full-screen layout taken; our windowed 1020 px size dropped; Appearance tab re-added as a lazy tab
  - chat Settings/General.svelte: upstream merged Interface into General; our theme picker stays in Appearance (upstream's Theme select not added)
  - Placeholder.svelte: our landing (Chat Glance, Landing hero, composer, suggestion cards) kept; upstream's new HomeWidgets home layout not used
  - src/app.html: upstream removed the Her theme; Her splash dropped, Karix splash kept, a saved 'her' theme becomes system. Appearance no longer offers Her, and `applyTheme` treats 'her' as system (found in the click-through: picking Her showed plain Light)
  - ToolCallDisplay, ConsecutiveDetailsGroup: our `tool-status` chips kept (upstream removed the status icons)
  - admin Users list: upstream's FilterMenu and user archiving taken; our bulk actions re-applied on the new table
  - admin Models list: upstream's FilterMenu taken; our model-group filter added as a FilterMenu section
  - Permissions.svelte: upstream's AdminSettingRow layout; our "Allow User Message Edit" label, "Allow Response Edit" row and hover style re-applied
  - AddConnectionModal and connection rows: our name + group label kept next to upstream's new profile image row
  - EditGroupModal: upstream's tab layout; our Access and Usage tabs re-added
  - routers/openai.py: "One UI: Server Connection Error" text kept on upstream's re-indented code
  - utils/oauth.py: our Microsoft Graph group claim kept; models/tools.py: tool credentials export re-added after upstream's raise-on-error rewrite
  - en-US translation.json: both sides merged; three duplicate keys removed (Customize, Apply, Everyone)
  - icons/QueueList.svelte: kept (upstream deleted it; our Navbar button uses it)
- DB migration: 14 upstream revisions + our merge revision `b3e9d71c4a58` (single head)
  - new tables: team, task, artifact, canvas, note history, resource_pin; automation `triggers`/`action` reshape; `automation.state`, `automation_run.output`; archived users; notification event renames
  - `3b7e1c9a5f20` hashes stored API keys — cannot be undone; existing keys keep working, but a rollback needs the DB backup
  - `68fed817af47` reshapes automation data; upstream dropped our `notify` flag, so the migration now carries it across (CUSTOM)
  - Tested on a copy of the local Postgres DB (`openwebui_v0141_test`): f1c8e3a7b250 → b3e9d71c4a58, 4 users and 175 chats intact, both automations converted, "Notify me" kept
- Dependencies: backend FastAPI 0.136 → 0.163; langchain, python-docx, unstructured, orjson, aiocache removed; frontend marked 9 → 18, svelte 5.59.2
- Verified:
  - `npm run build` passes; backend imports as v0.14.1; fresh SQLite migrates to b3e9d71c4a58
  - ruff: no new findings in the resolved backend files; prettier run on resolved frontend files
  - custom tests: 91 passed, 2 skipped (live Luna/Kev checks); router tests now pass `request` first (upstream signature)
  - local click-through on the DB copy: landing (Chat Glance, greeting, suggestion cards, announcement bar), profile menu usage card, Appearance (Karix theme), admin Features (our 4 settings), Users (bulk actions + upstream filter menu), group Access and Usage tabs, connection labels, Models group filter and Karix image fallback, General Router (holiday → attendance-manager; sprint tickets → Jira route through Luna Decisions), automation "Notify me" (the 9:00 run wrote its Inbox item)
- Risk / regression notes:
  - Back up the prod database before deploying (the API-key hashing migration is one-way)
  - Workspace tools and functions are now `async def` (upstream converts them); check custom tools after deploy
  - Settings window is full screen now; landing page differs from upstream's new home widgets on purpose

## [2026-12-22] Upstream merge — Open WebUI v0.14.3 into merge_new_version_v0.14.3
- Author: Claude (session ref) / reviewer: Pasupathi G
- Base: `merge_new_version_v0.14.1` 6fdb6ed7c; merged upstream tag `v0.14.3` (v0.14.2 + v0.14.3, 176 upstream commits). release_UAT has no commits this branch lacks.
- Task Model: not removed. Upstream renamed it **System Model** in v0.14.0 (Admin → Settings → System Model). Saved `task.model.*` settings are renamed to `system_model.*` on startup (`config.py`), and the `TASK_MODEL*` env vars still work.
- Conflicts resolved (17 files, all frontend); decisions:
  - 11 components + `src/routes/+layout.svelte`: upstream's new `$lib/stores/session` import added beside our brand-store imports
  - src/app.html: upstream moved the splash logo from `<head>` into the splash `<body>` script and moved the custom.css link; the moved script now loads the Karix splash (`getKarixBrandAsset`, Karix size and position); title stays Karix
  - Placeholder.svelte: upstream's `onDestroy`/`Snippet` imports taken; FolderPlaceholder is now lazy-loaded (upstream); HomeMenu/HomeWidgets not imported (our landing replaces them)
  - InboxPanel.svelte: our remove-from-list wrapper kept; upstream's `role="img"` on the "new" dot added
  - UserMenu.svelte: upstream's high-contrast classes kept with our `profile-menu` class
  - en-US translation.json: both sides merged by key; every upstream key and value kept (upstream now fills English values); 12 keys upstream deleted stay deleted (none used by custom code)
- DB migration: upstream `a8c3e5f2d917` (nonce table) + our merge revision `c4f1a8d2e6b7` (joins it with `b3e9d71c4a58`; single head)
- Dependencies: backend PyJWT 2.15.1, authlib 1.9.11, joserfc 1.7.7, sentence-transformers 5.7.0; frontend unchanged
- Verified:
  - CUSTOM marker counts unchanged in every file upstream touched (app.html +2, the re-applied splash)
  - custom tests: 91 passed, 2 skipped; fresh SQLite migrates to c4f1a8d2e6b7
- Risk / regression notes: same as the v0.14.1 entry (back up the prod DB first; API-key hashing is one-way)

## [2026-12-23] Fix — 401 on model groups, group Access and Usage after the v0.14.3 upgrade
- Author: Claude (session ref) / reviewer: Pasupathi G
- Problem: since v0.14.2 browser sign-in is a cookie and `localStorage.token` is empty. Our three custom API clients always sent `authorization: Bearer ${token}`, i.e. `Bearer undefined`; the backend reads the header before the cookie, so every call returned 401 (seen in prod and local: creating a model group as admin).
- Fix: send the header only when a token exists, like upstream's clients: `...(token && { authorization: `Bearer ${token}` })`
- Files:
  - src/lib/apis/modelGroups/index.ts — Admin › Settings › Models › model groups
  - src/lib/apis/groupAccess/index.ts — Admin › Groups › Access tab
  - src/lib/apis/usage/index.ts — token usage governance (profile usage card, reset requests, admin Usage)
- Upstream merge notes: any new custom API client must use the same conditional header (or `getAccessToken()`), never an unconditional Bearer header.

## [2026-12-24] Branding — Karix icon instead of the Open WebUI logo in 0.14 fallbacks
- Author: Claude (session ref) / reviewer: Pasupathi G
- Problem: after the v0.14.3 upgrade some places still showed the Open WebUI "OI" logo: connections and tools without their own image fell back to `/static/favicon.png`, and Settings › About showed a faint `/static/splash.png` watermark.
- Change: those fallbacks use the theme-aware Karix rounded icon (`brandLogoRounded`); the About watermark is removed (it was also the trigger for upstream's night-sky easter egg, which is now unreachable; its code is left in place to keep the upstream diff small).
- Files (all marked `CUSTOM`):
  - src/lib/components/chat/Settings/About.svelte — watermark removed
  - src/lib/components/admin/Settings/Connections/OpenAIConnection.svelte, OllamaConnection.svelte — connection row icon
  - src/lib/components/AddConnectionModal.svelte, AddToolServerModal.svelte — dialog preview icon
  - src/lib/components/workspace/Tools.svelte, workspace/Tools/ToolEditor.svelte — tool icon
  - src/lib/components/chat/Settings/UsageExportCard.svelte — logo on the exported usage card
- License note: the Open WebUI LICENSE allows replacing its branding only while One UI has ≤50 end users in any rolling 30 days (prod: 43 on 2026-12-23), or with an enterprise license.
- Upstream merge notes: after each upstream merge, `grep -rn "static/favicon.png\|static/splash.png" src` should find nothing outside app.html.
