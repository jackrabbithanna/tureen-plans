# Baseline

The result of the test suite, `ruff` and `mypy` on the unchanged source, before any [package](README.md) is built. A later failure that is not on this page is a regression.

**Recorded on 2026-11-28** by WP-01, on branch `agentic-architecture` at commit `509bf72` (version 0.21.0), with a clean tree. Run by a test subagent; the figures below were checked against the raw output.

## Result

| Check | Result |
| --- | --- |
| Test suite | 852 tests ran in 246 s. **3 failed, 4 skipped, 0 errors.** |
| `ruff check .` (0.17.6) | Clean, exit 0. |
| `mypy` (2.4.1) | Clean, exit 0: "no issues found in 91 source files". One note, below. |
| `meson compile -C _build` | Exit 0. One warning: `ziamath not found. Display equations will be shown as TeX source.` |

## The three failing tests

All three fail the same way: `AssertionError: Timed out waiting for GTK/background work`, raised by `pump_until` (`tests/test_ui.py:30`) from `ResponseLayoutTests.resize` (`tests/test_response_layout.py:28`), which waits for the window to reach a new width. A Broadway display never resizes the window. They need a real or Xvfb display.

| Test | Fails at |
| --- | --- |
| `test_model_conversation.ConversationUITests.test_layout_resizes_and_long_settings_stay_scrollable` | `tests/test_model_conversation.py:446`, `resize(1050)` |
| `test_response_layout.ResponseLayoutTests.test_chat_code_and_api_details_use_available_width_and_resize` | `tests/test_response_layout.py:45`, `self.resize(window, 1100)` |
| `test_response_layout.ResponseLayoutTests.test_comparison_responses_fill_equal_columns_and_resize` | `tests/test_response_layout.py:84`, `self.resize(window, 1250)` |

## The four skipped tests

| Test | Reason given |
| --- | --- |
| `test_decision_providers.InferenceManagerTests.test_key_goes_with_the_request_and_is_kept_out_of_errors` | This type sends no key |
| `test_decision_providers.OllamaTests.test_key_goes_with_the_request_and_is_kept_out_of_errors` | This type sends no key |
| `test_markdown.MathWidgetTests.test_equation_is_drawn_at_its_own_size` | ziamath is not installed |
| `test_markdown.MathWidgetTests.test_inline_equations_are_drawn_inside_the_text` | ziamath is not installed |

The two `ziamath` tests have never run on this machine's build folder. A change to equation drawing is not covered here.

## Noise in a passing run

These lines appear in the log of a healthy run. They are not failures.

- **`CRITICAL: Migration to Version N failed: ...`** with "injected failure", "Injected migration failure", "Stored vectors must be finite and nonzero. Rebuild this index.", "table decision_runs already exists", "table image_runs already exists", "Stored vector data is damaged. Rebuild this index." and "no such table: nonexistent" (the list was completed on 2026-11-28 from the baseline log: seven kinds, nine lines). Tests that inject a failing migration print them, and those tests pass.
- **`Gdk-WARNING`**: "Duplicate call to gdk_frame_timings_submitted() with different values" and "gdk_frame_timings_submitted() called on submitted frame".
- Many "Applying database migration" and "Migration succeeded" lines.

## The one `mypy` note

```text
src/image_run.py:79: note: By default the bodies of untyped functions are not checked, consider using --check-untyped-defs  [annotation-unchecked]
```

## How it was run

As the [agent brief](agent-brief.md#running-the-tests) says, on Broadway display `:84`, with `TUREEN_TEST_PATTERN` unset.

| | Version |
| --- | --- |
| Machine | aarch64, Linux 7.0.0-1024-raspi |
| In the sandbox | Python 3.14.9, GTK 4.24.1, libadwaita 1.10.0, PyGObject 3.58.1, Meson 1.12.0 |
| `ruff` and `mypy` | A scratchpad virtual environment on the host's Python 3.14.4 |

Two things differ from what the plans said:

- **A full run takes about 250 seconds, not 100.** The suite itself reported 246 s. Why it is slower than the figure noted on 2026-11-23 was not looked into.
- **`mypy` did not run exactly as in CI.** CI installs `PyGObject==3.50.0` beside it. That does not build on this machine: the gobject-introspection development files are missing, and nothing is installed on the host. The environment was made with `--system-site-packages` instead, so `mypy` saw the host's PyGObject 3.56.2. `pyproject.toml` skips `gi` imports, so the result should be the same, but that was not proved against CI.

Both tools were given a cache folder in the scratchpad (`ruff check --no-cache .`, `mypy --cache-dir ...`) so that no cache is written into the repository.

## Changes since

Tests added by later packages, so the counts above are no longer the totals. The three failures stay the same.

| Date | Package | Tests | Skips | Note |
| --- | --- | --- | --- | --- |
| 2026-11-28 | WP-02 | 853 | 4 | |
| 2026-11-28 | WP-03 | 860 | 5 | New skip: `test_image_convert.ImageConvertTests.test_gdkpixbuf_converts_on_its_own`. GdkPixbuf's loaders cannot start inside `flatpak build` on this machine, so the GdkPixbuf path runs only on the host (it passed there) and in CI. The `Gdk.Texture` fallback is what runs in the sandbox. `mypy` now checks 92 files. |
| 2026-11-28 | WP-04 | 867 | 5 | Line numbers in `tests/test_model_conversation.py` moved: the first baseline failure is now at line 487. The `mypy` note is at `image_run.py:83`. |
| 2026-11-28 | WP-05 | 873 | 5 | New headless file `tests/test_comparison_run.py`, also in `tests/run_core.py` (191 tests, passing in the sandbox). |
| 2026-11-28 | WP-06 | 883 | 5 | New `tests/test_app_actions.py`. A real D-Bus `ActivateAction` to a service with no window was not tested; the tests drive the same path in process. |
| 2026-11-28 | WP-10 | 893 | 5 | Schema version 17. New `tests/test_run_schema.py`, also in the core list (201 tests). One more expected noise line: `CRITICAL: Migration to Version 17 failed: injected failure`. `mypy` checks 93 files. |
| 2026-11-28 | WP-11 | 904 | 5 | New `tests/test_run_store.py`, also in the core list (212 tests). One of its assertions is skipped without `~/repos/ag-ui/spec/1.0/schema.json`, until WP-20 vendors the schema. |
| 2026-11-28 | WP-12 | 922 | 5 | New `tests/test_artifact_store.py`, also in the core list (230 tests). `mypy` checks 94 files. |
| 2026-11-28 | WP-13 | 969 | 5 | Schema version 18. New `tests/test_settings_store.py`, also in the core list (277 tests). One more expected noise line: `CRITICAL: Migration to Version 18 failed: injected failure`. `mypy` checks 97 files. 47 new strings, in all 14 catalogues. |
| 2026-11-28 | WP-14 | 989 | 5 | New `tests/test_run_derived.py`, also in the core list (297 tests). `mypy` checks 98 files. |
| 2026-11-28 | WP-20 | 1025 | 5 | 276 s. New `tests/test_engine_records.py` and `tests/walkthroughs.py`; core list 333 tests. `mypy` checks 103 files. |
| 2026-11-28 | WP-21 | 1035 | 5 | New `tests/test_runtime.py`; core list 342 tests. `mypy` checks 104 files. |
| 2026-11-28 | WP-22 | 1115 | 5 | About 297 s. New `tests/test_engine.py` (80 tests, about 16 s; 24 s with all four cores loaded) and `tests/engine_kind.py`; core list 422 tests. `mypy` checks 108 files. One new string. The engine tests log expected failures of scripted kinds: 'A run of kind tool raised', 'A run could not end as its kind said', 'A run could not be cancelled', 'A run could not be closed; a restart closes it', 'A run could not be stopped', 'An interrupt of run … could not expire; it is tried again', 'The kind tool could not say what tools it offers', 'A reader of a run raised; it is closed', 'The storage is not taking writes…', 'Engine threads still running after stop: TureenEngineRun1', each with its traceback. One more Gdk line: 'Settings portal not found'. |
| 2026-11-28 | WP-23 | 1145 | 5 | About 302 s. New `tests/test_reader.py` (29 tests, about 6.5 s); engine tests 81; core list 452. `mypy` checks 109 files. The reader's large measurement runs only with `TUREEN_MEASURE=1` (it returns early otherwise, and is not a skip). The AG-UI conformance test reads `~/repos/ag-ui` when it is there and prints its count: 68 streams, 63 agree. One engine test failed once in eight loaded runs (walk 7's refused answer got the other valid refusal); the test now takes both. |
| 2026-11-28 | WP-24 | 1166 | 5 | About 357 s. New `tests/test_timeline.py` (21 tests, about 57 s, 65 s loaded; nearly all of it waiting on Broadway, which draws about a frame a second). Core list unchanged at 452. `mypy` checks 110 files. 13 new strings; 1061 messages a catalogue. Its tests log 'The timeline cannot follow run …' and 'Run broken: the reader stops: …'. |
| 2026-11-28 | WP-30 | 1187 | 5 | About 367 s. Decision tests rewritten for the engine (178, about 55 s); engine tests 93, reader 32, timeline 22, run store 16; core list 467. `mypy` 110 files. No new strings. One real decision was run against OpenRouter by the lead, outside the suite. |
| 2026-11-29 | WP-31 | 1208 | 5 | About 388 s. Image tests rewritten for the engine (130 with the known skip, about 31 s); engine 99, reader 33, run-derived 21; core list 475. Catalogues 1061 messages: "Load later runs" removed, "This image could not be read." added. `mypy` prints no note now (the one in `image_run.py` went with the code). One real image was made on OpenRouter by the lead, outside the suite ($0.007). |
| 2026-11-29 | WP-32 | 1248 | 5 | About 390 s. Comparison tests through the engine (`test_comparison_run.py`, new `test_comparison_view.py`: 36, about 7.5 s); engine 109, engine records 36; core list 504. Catalogues 1062 messages: "Every model failed." added. The three baseline failures are now at `test_response_layout.py` lines 64 and 101 (`resize` at 47). New expected noise: "A run of kind comparison raised" twice in the comparison tests (a full disk and a bad URL, both injected). One real comparison was run across LM Studio and OpenRouter by the lead, outside the suite (free). |
| 2026-11-29 | WP-33 | 1276 | 5 | About 400 s. Model-conversation tests through the engine (`test_model_conversation.py` for the view, new `test_model_conversation_run.py`: 47, about 16 s, one of them the baseline layout failure, now at line 493); engine 113, reader 34, timeline 24; core list 544. Catalogues 1062 messages: "Round {0} of {1}" and "Say something to both models" added, "Load earlier messages" and "The saved conversation has an incomplete turn history." removed. Two real conversations were run across LM Studio and OpenRouter by the lead, outside the suite (free). |
| 2026-11-29 | WP-34 | 1326 | 5 | About 415 s. The chat kind through the engine (new `test_chat_run.py`: 39, about 8 s, among them the parity test against the old controller); engine 122, reader 35, run store 17; core list 594. No string added or removed. `test_chat_run` logs "The panel's toolsText is too large to keep with the request" twice, from a test that means to. A real three-turn chat with a hand-answered tool call was run on LM Studio by the lead, outside the suite (free). |
| 2026-11-29 | WP-35 | 1382 | 5 | About 565 s. The chat and single-response tabs through the window (new `test_chat_view.py`: 68, about 130 s, 155 s under load; new `test_generate_run.py`: 8); `test_session.py` and `test_chat_controller.py` went with the old path, their cases moved; the parity test now compares against `tests/fixtures/chat_parity.json`. Core list 608. The baseline layout failures are at `test_response_layout.py` lines 85 and 122 (`resize` at 69) and `test_model_conversation.py` line 548. Catalogues: "Continue sends the results to {0}." added; "Chat", "Load Older Messages", "There are no pending tool calls." removed. `mypy` no notes. Three reviews and four build rounds; the whole suite run independently once on the final tree. A real three-turn chat with a tool call (LM Studio) and a single response (Ollama) were run by the lead, outside the suite, on the round-2 tree (free). |
| 2026-11-29 | WP-36 | 1387 | 5 | About 596 s. History on the run store (`test_history_sidebar.py`: 23; new `test_export_files.py` with `tests/fixtures/exports.json`, in the core list: 609). No string added or removed. One build round, the lead's review, the whole suite run independently once. |
| 2026-11-29 | WP-40 | 1374 | 5 | About 570 s. Database version 19. New `test_upgrade.py` (8, in the core list: 604) with `tests/fixtures/schema_0_21_0.json`; 23 tests of the removed stores and of old rows went with them. `mypy` 107 files. New expected noise: "Could not compact the database after the upgrade: database or disk is full" once (injected). No string added or removed. One build round, the lead's review, the whole suite run independently once. |
| 2026-11-29 | WP-41 | 1380 | 5 | About 580 s. New `test_upgrade_warning.py` (5, through the application's start); `test_upgrade.py` 9; core list 605. Catalogues: 2 strings added ("Earlier History Was Not Carried Over" and its body). One build round, the lead's review and one guard, the whole suite run independently once. |
| 2026-11-29 | WP-43 | 1385 | 5 | About 610 s. New `test_window_state.py` (5); core list 605; `mypy` 108 files; a Meson test validates the schema. New expected noise: "The settings schema … is not installed" once (a test of that). No string added. |
| 2026-11-29 | WP-42 | 1405 | 5 | About 690 s. New `test_preferences.py` (15), `test_validation_tools.py` (1, about 11 s); `test_settings_store.py` 46; core list 607; `mypy` 110 files. Catalogues: 7 strings added. New expected noise: "Trying to close AdwAlertDialog … that's not presented" once (the host manager's delete, seen before this package). GitHub CI passed on this commit (the user, 2026-11-29). The CI tool scripts write their output with paths the sandbox can see only under the repo: a local run of them needs an output folder inside `_build`. |
| 2026-11-29 | WP-44 | 1433 | 5 | About 610 s. New `test_checklist.py` (28, in the core list: 635); `mypy` 110 files. No product code changed. Step 1 ends here. |
| 2026-11-30 | WP-50 | 1486 | 5 | About 640 s. New `test_socket.py` (53, about 23 s, in the core list: 688); `mypy` 115 files. New expected output from the socket tests: "Socket threads still running after stop: TureenSocketCall…" (two tests hold calls on purpose) and "Connection N took nothing for X s and is closed". |
| 2026-11-30 | WP-51 | 1521 | 5 | About 700 s. New `test_daemon.py` (32, about 61 s, in the core list: 722, about 180 s); `test_runtime.py` 11; `test_architecture.py` 13; `mypy` 119 files. Catalogues: 4 strings added. No test daemon left 70 s after the run. |
| 2026-11-30 | WP-52 | 1820 | 12 | About 770 s. The engine's, the reader's and the six kinds' run tests run twice (`…OverSocket`); 7 engine tests are skipped over the socket (`test_engine.EXCLUDED`). New `test_client.py` (20). Core list 1021, 7 skipped, about 245 s; `mypy` 120 files. |
| 2026-11-30 | WP-53 | 1929 | 12 | About 830 s. New `test_own_calls.py`, `test_window_modes.py`, 47 `…NoDatabase` twins. Core list 1073, 7 skipped, about 255 s; `mypy` 124 files. The independent run found two more failures, fixed by the lead and rerun alone (`test_i18n` 5 OK, `test_client` 20 OK): two new modules with marked strings were not in `POTFILES.in`, and four waits in `test_client.py` read the last of an empty list. The four CI tool scripts ran with exit 0 (outputs under `_build`). New expected output: "Exception in thread TureenDraft" once, a test's own. |
| 2026-11-30 | WP-54 | 2019 | 12 | About 860 s. New `test_host_calls.py` (33, both forms), about 45 more `…NoDatabase` twins (`test_cloud`, `test_ui`, `test_preferences`). Core list 1106, 7 skipped, about 267 s; `mypy` 131 files. Catalogues: 3 strings added. The first independent run found 8 failures in four files the builder had not run (one a fault in the product: unloading keyed by host record, not server); fixed, and the whole suite run a second time: the 3 layout failures only. The four CI tools exit 0. |
| 2026-11-30 | WP-55 | 2091 | 12 | About 900 s. New `test_library_calls.py` (51, both forms), `web_fixture.py`, 11 `…NoDatabase` twins (about 5 s). Core list 1157, 7 skipped, about 288 s; `mypy` 133 files. Catalogues: 5 strings added, 3 unused removed. One whole-suite run, by the lead: the 3 layout failures only. `evaluate_retrieval.py` and `benchmark_workspace.py` exit 0 (builder, before the fix round). |
| 2026-11-30 | WP-56 | 2116 | 12 | About 950 s. New `test_window_daemon.py` (19, about 26 s, against a real daemon child), `test_window_imports.py` (3). Core list 1157, 7 skipped, about 290 s; `mypy` 140 files. Catalogues: about 27 strings added. One whole-suite run, by the lead: the 3 layout failures only; no process and no real folder left. The four CI tools exit 0 (builder). |
| 2026-11-30 | WP-57 | 2121 | 12 | About 970 s. `test_daemon.py` 37 (four take-over tests and the version rule, about 6 s); `test_window_daemon.py` 19, about 29 s. Core list 1162, 7 skipped, about 297 s. Catalogues: 5 strings added. Reviewed by the lead (M). One whole-suite run: the 3 layout failures only; no process and no real folder left. |
| 2026-11-30 | WP-58 | 2121 | 12 | No code changed: measurements only, in `experiments/wp58/`. The suite was not run again. |
| 2026-11-30 | WP-60 | 2141 | 12 | About 950 s. New `test_tool_registry.py` (16, under a second, in the core list) and `tests/tool_kit.py`; `mypy` 143 files. No string added. One build round, the lead's review, one whole-suite run: the 3 layout failures only. |
| 2026-11-30 | WP-61 | 2163 | 12 | About 965 s. Database version 20. New `test_rule_store.py` (18, in the core list, with the upgrade from 19); `test_own_calls.py` 56 (`RuleCallTests`, both forms); 15 test files' version pins moved to 20; `mypy` 145 files. One more expected noise line: `CRITICAL: Migration to Version 20 failed` (injected). No string added. One build round, the lead's review, one whole-suite run: the 3 layout failures only. |
| 2026-11-30 | WP-62 | 2169 | 12 | About 970 s. New `test_tool_policy.py` (6, one a table of about 120 rows, in the core list); `mypy` 146 files. No string added. The whole-suite run had a fourth failure, `test_own_calls.AccessTests.test_a_connection_s_uploads_are_dropped_when_it_closes` (WP-53's): it waited for the upload's entry and read its file, removed just after. The test now waits for both (`46ba136`); its file passed three times alone. The suite was not run whole again. |
| 2026-11-30 | WP-63 | 2232 | 12 | About 990 s. New `test_tool_executor.py` (63 with its socket twins, about 10 s, in the core list); `mypy` 147 files. No string added. New expected output from it: 'The tool … took no notice of its stop; its thread … is left to end by itself' once (a test of that). Two build rounds, the lead's review and a fresh reviewer's, one whole-suite run on the final tree: the 3 layout failures only. |
| 2026-12-01 | WP-64 | 2304 | 12 | About 1015 s. `test_tool_executor.py` 135 with its socket twins, about 25 s (walk-throughs 7 and 9 with the real executor, each answer, limits, expiry, restarts); `mypy` 147 files. Catalogues: 12 strings added (the questions and the options' names). Two build rounds, the lead's review and a fresh reviewer's, one whole-suite run on the final tree: the 3 layout failures only. |
| 2026-12-01 | WP-65 | 2351 | 12 | About 1020 s. `test_tool_run.py` 43 with its socket twins; `test_checklist.py` gains the `tool` walk; `mypy` 149 files. Catalogues: 2 strings added. One build round, the lead's review, one whole-suite run: the 3 layout failures only. |
| 2026-12-01 | WP-66 | 2391 | 12 | About 1025 s. `test_tool_handles.py` 40 with its socket twins; `mypy` 150 files. No schema change. One build round, the lead's review, one whole-suite run: the 3 layout failures only. |
| 2026-12-01 | WP-67 | 2424 | 12 | About 1050 s. `test_tureen_tools.py` 33 with its socket twins; `mypy` 151 files. Catalogues: 3 titles added. One build round, the lead's review, one whole-suite run: the 3 layout failures only. |
| 2026-12-01 | WP-68 | 2501 | 12 | About 1145 s. `test_model_tools.py` 71 with its socket twins; `mypy` 151 files. Catalogues: 3 titles added. A proposal first, two build rounds, the lead's review and a fresh reviewer's, one whole-suite run on the final tree: the 3 layout failures only. |
| 2026-12-01 | WP-69 | 2586 | 12 | About 1180 s. `test_fetch_tool.py` 85 with its socket twins, all against loopback servers and a stand-in resolver; `mypy` 152 files. Catalogues: 2 strings added. Two build rounds, the lead's review and a fresh security review, one whole-suite run on the final tree: the 3 layout failures only. |
| 2026-12-01 | WP-70 | 2693 | 12 | About 1215 s. `test_chat_run.py` 190 with its socket twins (84 before); `mypy` 152 files. Catalogues: 7 strings added. Two build rounds, the lead's review and a fresh reviewer's, one whole-suite run on the final tree: the 3 layout failures only. |
| 2026-12-01 | WP-71 | 2735 | 12 | About 1270 s. `test_chat_view.py` 117 (85 before), `test_timeline.py` 33, `test_tools.py` 10; the three ran under the delay aid at 120 ms (1856 handoffs delayed in the first). Catalogues: 11 strings added. Two build rounds, a fresh reviewer, one whole-suite run on the final tree: the 3 layout failures only. |
| 2026-12-01 | WP-72 | 2757 | 12 | About 1320 s. `test_preferences.py` 60 with its no-database twins (38 before), under the delay aid too (192 handoffs). Catalogues: 31 strings added, 2 replaced. One build round, the lead's review, one whole-suite run: the 3 layout failures only. |
| 2026-12-01 | WP-73 | 2758 | 12 | About 1290 s; `mypy` 153 files. One test added (`ClientImportTests`). Step 2's last run: the 3 layout failures only. |
| 2026-12-01 | WP-80 | 2781 | 12 | About 1290 s; `mypy` 161 files. New `test_cli.py` (23), in the core list. One build round, the lead's review, one whole-suite run: the 3 layout failures only. |
| 2026-12-01 | WP-81 | 2798 | 12 | About 1310 s. `test_daemon.py` 45, `test_cli.py` 33. One build round, the lead's review, one whole-suite run: the 3 layout failures only. |
| 2026-12-01 | WP-82 | 2839 | 12 | About 1340 s. Two build rounds, a fresh security reviewer, one whole-suite run: the 3 layout failures only. |
| 2026-12-01 | WP-83 | 2906 | 12 | About 1465 s; `mypy` 163 files. New `test_cli_run.py` (66), in the core list. Three build rounds, two fresh reviewers (the second on the rewritten runner alone). The whole-suite run showed the 3 layout failures and one test of the package's own, whose buffer was closed when its first wrapper was collected; fixed in the test and that file run twice more. |
| 2026-12-02 | WP-84 | 2943 | 12 | About 1546 s; `mypy` 164 files. New `test_cli_approval.py` (36), in the core list; `test_cli_run.py` 67. One fix round after a fresh reviewer; the 3 layout failures only. |
| 2026-12-02 | WP-85 | 2969 | 12 | About 1617 s; `mypy` 168 files. New `test_cli_commands.py` (26), in the core list. No fix round; the 3 layout failures only. |
| 2026-12-02 | WP-86 | 3004 | 12 | About 1610 s; `mypy` 171 files. New `test_cli_files.py` (25), in the core list. The whole-suite run showed the 3 layout failures and 15 errors of the new file, all one fault of the tests (it shares `test_cli_commands`'s module set-up, whose folder was already removed); fixed in one line and the two files run together, 51 OK. |
| 2026-12-02 | WP-87 | about 3040 | 12 | The suite now takes longer than the runner's 30 minute cap: the whole-suite run was cut in the last file, `test_workspace`, which was then run apart (19 OK); the caps are raised to 50 minutes. `mypy` 173 files. New `test_cli_chat.py` (40), in the core list. One fix round after a fresh reviewer; the 3 layout failures only. |
| 2026-12-02 | WP-88 | 3074 | 12 | About 1748 s; `mypy` 173 files. New `test_cli_activity.py` (28), in the core list. One fix round after a fresh reviewer. The whole-suite run showed the 3 layout failures and two tests that keep lists (`test_socket`'s engine methods that are no calls, `test_window_modes`'s count of `test_preferences`); both lists brought up to date and their files rerun. |
| 2026-12-02 | WP-89 | 3093 | 12 | About 1801 s; `mypy` 177 files. New `test_cli_history.py` (19), in the core list. No fix round; the 3 layout failures only. |
| 2026-12-02 | WP-90 | 3141 | 12 | About 2004 s; `mypy` 178 files. New `test_cli_collections.py` (48), in the core list. One fix round after a fresh reviewer; the 3 layout failures only. |
| 2026-12-02 | WP-91 | 3179 | 14 | About 2054 s; `mypy` 179 files. New `test_cli_complete.py` (32, two skipped: zsh and fish are not installed), in the core list. No reviewer's round; one item added by the lead (`models --kind embedding`). The 3 layout failures only. |
| 2026-12-02 | WP-92 | 3179 | 14 | No code changed: the tree is WP-91's, whose whole-suite run stands (about 2054 s; `ruff` and `mypy` clean, 179 files; the 3 layout failures only). Times in `experiments/wp92/results.md`. Real requests: `tools/real_cli.out`. |
| 2026-12-02 | WP-117 | 3181 | 14 | About 1985 s. `decide --criteria`, built ahead of step 4. The 3 layout failures, and once `test_cli_collections`' hangup test (1 cancelled job for 2), which passed twice run again. |
