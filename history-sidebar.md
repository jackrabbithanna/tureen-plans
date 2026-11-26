# Grouped history and autocomplete

Every sidebar category—Drafts, Pinned, Recent chats, Recent comparisons, and
Recent model conversations—starts with its five most recently updated entries.
Each category with additional entries has its own **Show more** row. Expansion
reveals the entire category, followed by **Show less** to return to five.
Pinned conversations appear exclusively in Pinned. Empty categories stay hidden.
Each category's entries and autocomplete suggestions use a distinct bundled
symbolic icon, including a repaired pin icon that renders at small sizes.

Search filters all five categories as text changes. It includes entries beyond
the collapsed limit, searches titles and user/assistant messages through the
existing full-text indexes, and searches full draft text. Matching uses literal
token prefixes; case and accents are ignored. A message match shows a passage
and opens the conversation at that message.

Up to eight distinct conversation-title suggestions appear below the search
field. Clicking a suggestion, or selecting with Up/Down and accepting with Enter
or Tab, fills the filter. Escape dismisses suggestions; keyboard handling leaves
input-method composition alone. Search expansions are independent from browsing
expansions, which return when the search is cleared.

The sidebar reads minimal metadata on background workers, limits each category
after filtering, and rejects stale results as soon as the query changes. A
150-millisecond debounce and at most two outstanding reads coalesce rapid
changes. Expanding a large category constructs native sidebar items in short
idle batches. There is no global 100-entry history cap, schema migration, or new
dependency. Pinning, renaming, deletion, draft actions, and message navigation
retain their existing behavior.

Validation includes 13 dedicated storage and GTK tests: independent limits,
121-entry expansion, filtering hidden records, full draft and message matches,
autocomplete, stale-result rejection, read coalescing, pin movement, context
menus, and bundled icons in both text directions. `tools/review_history.py`
captures the rendered sidebar with isolated fixture data in English and Arabic,
including a 360-pixel dark layout. Model discovery is mocked for these captures.

Verified on 2026-09-11:

- Full GNOME 50 aarch64 regression suite: **237 tests passed in 66.318 seconds**,
  with a required GTK display and no skipped tests.
- Clean aarch64 Flatpak build, resource packaging, and all 14 translation
  catalogs: passed.
- Python 3.11 syntax parsing, SVG/resource XML parsing, and `git diff --check`:
  passed. Python 3.11 runtime and x86_64 builds were not run locally.
- Rendered sidebar checks: passed in [English](validation/history-sidebar.json)
  and [Arabic](validation/history-sidebar-ar.json). Saved captures show
  [recent categories](../screenshots/gnollama-history.png),
  [expansion](../screenshots/gnollama-history-expanded.png),
  [autocomplete](../screenshots/gnollama-history-autocomplete.png), and the
  [narrow Arabic sidebar](../screenshots/gnollama-history-narrow-ar.png).
