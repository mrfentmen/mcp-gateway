# Tool catalog

330 tools from 30 backends, all reachable through one endpoint. Every tool is named `<backend>__<tool>`.

Generated from `tools-cache.json` (the catalog the gateway serves without spawning anything). Regenerate with `.venv/bin/python gateway.py --refresh`, then rebuild this file from the cache.

## Backends

| Backend | Tools |
| --- | --- |
| `pharos` | 37 |
| `cratesio` | 29 |
| `lsp_server` | 29 |
| `git_full` | 28 |
| `github_pat` | 26 |
| `code_index` | 25 |
| `playwright` | 25 |
| `fs` | 14 |
| `mcp_terminal` | 13 |
| `screenplaywriter` | 12 |
| `rust_analyzer` | 11 |
| `memory` | 9 |
| `ast_grep_official` | 7 |
| `semgrep_local` | 7 |
| `analysis` | 6 |
| `sqlite` | 6 |
| `time` | 6 |
| `weavatrix_git` | 6 |
| `rebut` | 5 |
| `secstack` | 5 |
| `docs_rs` | 4 |
| `node_repl` | 4 |
| `pdf` | 3 |
| `research` | 3 |
| `websearch` | 3 |
| `context7` | 2 |
| `fetch` | 2 |
| `duckdb` | 1 |
| `grep` | 1 |
| `think` | 1 |
| **Total** | **330** |

## pharos (37)

- `pharos__apply_workspace_edit` — [pharos] Apply an LSP WorkspaceEdit to disk. `dry_run=true` (default) validates + reports per-file byte delta but writes nothing; `dry_run=false` commits via per-file atomic rename. A file that fails (overlapping edits,…
- `pharos__call_hierarchy_incoming_calls` — [pharos] LSP callHierarchy/incomingCalls. Takes a CallHierarchyItem from call_hierarchy_prepare. Returns who calls into it.
- `pharos__call_hierarchy_outgoing_calls` — [pharos] LSP callHierarchy/outgoingCalls. Takes a CallHierarchyItem from call_hierarchy_prepare. Returns who it calls.
- `pharos__call_hierarchy_prepare` — [pharos] LSP textDocument/prepareCallHierarchy. Returns CallHierarchyItem[]. Pass items back to call_hierarchy_incoming_calls / outgoing_calls. An unsupported error if the server doesn't advertise callHierarchyProvider.…
- `pharos__code_actions` — [pharos] LSP textDocument/codeAction. Range-scoped. Returns (Command \| CodeAction)[]. Pharos does not auto-execute commands or auto-apply edits. Positions/ranges are 0-based; character is UTF-16 code units.
- `pharos__containing_symbol` — [pharos] Map a `(uri, line)` — or `(uri, line, character)` for cursor-precise lookups — to the innermost named symbol whose range contains that position. Use for stack-trace-style lookups ("what function owns line 47 of…
- `pharos__document_symbols` — [pharos] LSP textDocument/documentSymbol. Returns hierarchical DocumentSymbol[] or flat SymbolInformation[] depending on server. For LLM-friendly outlines prefer get_symbols_overview.
- `pharos__echo` — [pharos] Echo the supplied message back as a text content block. Smoke-test tool used to verify MCP plumbing.
- `pharos__edit_at_symbol` — [pharos] Compose a WorkspaceEdit preview that targets the symbol identified by `symbol_handle` (returned from a prior find_symbol). Never writes — returns the proposed range + new_text + rendered diff. Apply via apply_w…
- `pharos__fetch_uri_contents` — [pharos] ADR-029. Read raw text from a custom-scheme URI (e.g. `jdt://contents/...` for a Java class inside a JAR) by dispatching the per-scheme LSP extension method declared in the language registry. Returns `{uri, con…
- `pharos__find_references` — [pharos] LSP textDocument/references. Returns Location[]. `include_declaration` (default true) includes the definition site. Positions are 0-based; character is UTF-16 code units.
- `pharos__find_referencing_symbols` — [pharos] Find symbols that reference the given handle. Wraps LSP textDocument/references then projects each call-site location back through documentSymbol to return the OWNER symbol (the function/class containing the re…
- `pharos__find_symbol` — [pharos] Locate symbols by name_path (slash-delimited, e.g. "User/authenticate"). Use when you know the name but not the file, or when grep would find multiple identifiers with the same name in unrelated scopes and you…
- `pharos__format_document` — [pharos] LSP textDocument/formatting, preview-only. Returns the formatter's proposed TextEdit[] summary. Options use LSP defaults (tabSize=4, insertSpaces=true).
- `pharos__get_diagnostics` — [pharos] LSP textDocument/publishDiagnostics drain. Returns diagnostics for the file. Some servers are pull-mode only and may return NoDiagnosticsObserved.
- `pharos__get_symbols_overview` — [pharos] LLM-friendly outline of a single source file. Reshapes LSP documentSymbol output to drop block-scope variable noise and surface only `(name, kind, line, character, end_line, end_character, detail, children)`. `…
- `pharos__goto_definition` — [pharos] LSP textDocument/definition. Returns Location, Location[], LocationLink[], or null. Positions are 0-based; character is UTF-16 code units.
- `pharos__goto_implementation` — [pharos] LSP textDocument/implementation. Returns up to `limit` (default 50) implementation sites for the trait or interface method at position. Trims excess. Positions are 0-based; character is UTF-16 code units.
- `pharos__goto_type_definition` — [pharos] LSP textDocument/typeDefinition. Returns the location of the *type* of the symbol at position. Same shape as goto_definition. Positions are 0-based; character is UTF-16 code units.
- `pharos__hover` — [pharos] LSP textDocument/hover. Returns Hover or null. Positions are 0-based; character is UTF-16 code units.
- `pharos__inlay_hints` — [pharos] LSP textDocument/inlayHint. Range-scoped. Returns InlayHint[] or null. An unsupported error if the server doesn't advertise inlayHintProvider. Positions/ranges are 0-based; character is UTF-16 code units.
- `pharos__memory_audit` — [pharos] Report dumping-ground signals across both memory layers: stale entries (last_accessed older than stale_threshold_days, default 30) and high-similarity duplicate candidates (Jaccard >= 0.5 on name-tokens or desc…
- `pharos__memory_get` — [pharos] Fetch a memory by name. Checks project layer first, falls back to user layer. Bumps last_accessed timestamp.
- `pharos__memory_list` — [pharos] List memories across both layers. Optional `type` filter and `query` substring match (name + description). Sorted by last_accessed descending — recent first.
- `pharos__memory_prune` — [pharos] Delete a memory by name. One-at-a-time on purpose — no batch deletes to discourage accidental wipes.
- `pharos__memory_save` — [pharos] Save a project-local memory entry. Cross-MCP-client store: any client (Claude Code, Cursor, ChatGPT, agents) reads the same content. `type` ∈ {user, project, feedback, reference}. `user` writes to ~/.pharos/mem…
- `pharos__rename_preview` — [pharos] LSP textDocument/rename, preview-only — never writes. Returns the proposed WorkspaceEdit summary. Apply via apply_workspace_edit. Positions are 0-based; character is UTF-16 code units.
- `pharos__runtime_effective_tool_config` — [pharos] Inspect the per-tool timeout configuration as resolved RIGHT NOW. Returns three sections: `session_overrides` (set this session via runtime_set_tool_timeout, lost on restart), `toml_overrides` (loaded from [too…
- `pharos__runtime_language_config` — [pharos] Print the bundled-default registry entry for one language as TOML. Output is paste-ready: copy into pharos.toml's `[languages.<id>]` and `[[languages.<id>.servers]]` blocks, edit one or more fields, save. Use w…
- `pharos__runtime_server_capabilities` — [pharos] Snapshot the LSP `ServerCapabilities` for every Ready session pharos is tracking. Per active `(language, workspace, server_id)`, returns the verbatim `capabilities` object the server advertised during `initiali…
- `pharos__runtime_set_tool_timeout` — [pharos] Set a session-scoped `default_timeout_ms` for one MCP tool, optionally narrowed to one language. Lasts until this session ends; takes precedence over `[tool_config.*]` in pharos.toml. Use when an LSP timeout su…
- `pharos__semantic_tokens` — [pharos] LSP textDocument/semanticTokens/{full,range}. Whole doc if all range ints are 0, else range-scoped. Returns SemanticTokens — `data` is the 5-int-per-token LSP-spec integer encoding. Legend lives in the server's…
- `pharos__signature_help` — [pharos] LSP textDocument/signatureHelp. Position inside the call parens. Returns SignatureHelp or null. Positions are 0-based; character is UTF-16 code units.
- `pharos__type_hierarchy_prepare` — [pharos] LSP textDocument/prepareTypeHierarchy. Returns TypeHierarchyItem[]. Pass items to type_hierarchy_supertypes / subtypes. Server support sparse — many answer unsupported. Positions are 0-based; character is UTF-1…
- `pharos__type_hierarchy_subtypes` — [pharos] LSP typeHierarchy/subtypes. Takes a TypeHierarchyItem from type_hierarchy_prepare.
- `pharos__type_hierarchy_supertypes` — [pharos] LSP typeHierarchy/supertypes. Takes a TypeHierarchyItem from type_hierarchy_prepare.
- `pharos__workspace_symbols` — [pharos] LSP workspace/symbol search by name. Returns an envelope `{matches, truncated_by, near_misses, retried_with?}` where `matches` is the SymbolInformation[] / WorkspaceSymbol[] array (LSP-spec shape) capped at `li…

## cratesio (29)

- `cratesio__audit_dependencies` — [cratesio] Check a crate's dependencies against the OSV.dev vulnerability database (RustSec + GHSA + NVD). Returns known vulnerabilities for each dependency.
- `cratesio__compare_crates` — [cratesio] Compare two or more crates side by side. Returns a structured comparison of downloads, versions, dependencies, reverse dependencies, and freshness.
- `cratesio__get_alternatives` — [cratesio] Find and compare alternative crates for a given crate. Uses the crate's keywords to search for related crates, then returns a comparison table showing downloads, recent activity, and descriptions.
- `cratesio__get_categories` — [cratesio] List crates.io categories with the number of crates in each. Useful for discovering crates by domain (e.g., web-programming, cryptography, database-implementations).
- `cratesio__get_category` — [cratesio] Get details about a specific crates.io category by slug, including its description and crate count.
- `cratesio__get_crate_authors` — [cratesio] Get the authors of a specific crate version. Authors are the people listed in the Cargo.toml [package].authors field.
- `cratesio__get_crate_changelog` — [cratesio] Fetch changelog content for a crate from its GitHub repository. Tries common filenames (CHANGELOG.md, CHANGES.md, HISTORY.md, RELEASES.md). If a version is provided, returns only that version's section. Only…
- `cratesio__get_crate_docs` — [cratesio] Browse a crate's documentation structure from docs.rs. Lists modules, structs, traits, functions, and other items in a module with brief descriptions. Use module_path to navigate into sub-modules.
- `cratesio__get_crate_features` — [cratesio] Get feature flags for a crate version. Shows all Cargo features and their sub-feature/dependency activations. Useful for understanding what optional functionality a crate provides.
- `cratesio__get_crate_health` — [cratesio] Comprehensive health check for a crate. Combines multiple API calls into a single report covering maturity, adoption, maintenance, security, compatibility, and dependency weight. Answers: "should I use this c…
- `cratesio__get_crate_info` — [cratesio] Get detailed information about a specific crate including description, links, download stats, keywords, and categories.
- `cratesio__get_crate_readme` — [cratesio] Get the README content for a crate version. Returns the rendered README from the crate's published package. Defaults to the latest version.
- `cratesio__get_crate_version` — [cratesio] Get detailed metadata for a specific crate version including license, MSRV, download count, and yanked status.
- `cratesio__get_crate_versions` — [cratesio] Get version history for a crate including version numbers, release dates, download counts, and yanked status.
- `cratesio__get_dependencies` — [cratesio] Get dependencies for a crate version. Shows required and optional deps, version requirements, and whether they're build or dev dependencies.
- `cratesio__get_dependency_tree` — [cratesio] Get the full transitive dependency tree for a crate, recursively resolving dependencies to a configurable depth. Shows the complete dependency footprint with version requirements and deduplication markers.
- `cratesio__get_doc_item` — [cratesio] Get full documentation for a specific item (function, struct, trait, etc.) from docs.rs. Includes the item's signature, doc comments, and for structs, the list of public methods.
- `cratesio__get_downloads` — [cratesio] Get download statistics for a crate including total downloads and recent download trends.
- `cratesio__get_keyword` — [cratesio] Get details about a specific crates.io keyword, including the number of crates using it.
- `cratesio__get_keywords` — [cratesio] List crates.io keywords with the number of crates using each. Useful for discovering crates by tag (e.g., async, cli, parser, serialization).
- `cratesio__get_owners` — [cratesio] Get the owners/maintainers of a crate. Shows GitHub usernames and team memberships.
- `cratesio__get_release_timeline` — [cratesio] Show a version-over-version registry-metadata diff for a crate: feature flag changes, MSRV bumps, license changes, yanked status, and release cadence. Uses a single crates.io API call on the happy path.
- `cratesio__get_reverse_dependencies` — [cratesio] Get crates that depend on the specified crate (reverse dependencies). Useful for understanding a crate's ecosystem impact.
- `cratesio__get_summary` — [cratesio] Get crates.io summary statistics including total crates, downloads, new crates, most downloaded, and recently updated crates.
- `cratesio__get_user` — [cratesio] Get a crates.io user's profile information by their GitHub username.
- `cratesio__get_user_stats` — [cratesio] Get download statistics for a crates.io user. Shows total downloads across all of the user's crates.
- `cratesio__get_version_downloads` — [cratesio] Get daily download statistics for a specific crate version. Shows the download trend over the last 90 days for that version.
- `cratesio__search_crates` — [cratesio] Search for Rust crates on crates.io. Returns crate names, descriptions, download counts, and repository links.
- `cratesio__search_docs` — [cratesio] Search for items by name within a crate's documentation on docs.rs. Returns matching functions, structs, traits, etc. with their paths and brief descriptions. Case-insensitive substring match.

## lsp_server (29)

- `lsp_server__lsp_call_hierarchy` — [lsp_server] Trace function calls: who calls this function (incoming) and what it calls (outgoing). Essential for understanding code flow and assessing impact before modifying a function.
- `lsp_server__lsp_code_actions` — [lsp_server] Get quick fixes and refactoring suggestions at a position. Use to auto-fix errors, organize imports, extract functions, or apply other automated transformations. Set apply=true to execute an action.
- `lsp_server__lsp_completions` — [lsp_server] Get intelligent code completion suggestions at a position. Returns available methods, properties, variables, and types that are valid in that context. More accurate than text-based completion.
- `lsp_server__lsp_diagnostics` — [lsp_server] Get compiler errors, warnings, and hints for a file. Use after making changes to check for type errors, missing imports, or other issues. Diagnostics come from the language server, published or, for servers…
- `lsp_server__lsp_document_highlights` — [lsp_server] Find all occurrences of the symbol at a position within the same file, classified as text/read/write. Faster and more local than lsp_find_references when you only care about one file (e.g., quick local rena…
- `lsp_server__lsp_document_symbols` — [lsp_server] Get a structured outline of a file: all functions, classes, interfaces, and variables with their types and relationships. Faster and more accurate than reading and parsing the file yourself.
- `lsp_server__lsp_file_exports` — [lsp_server] Get the public API surface of a file: top-level functions, classes, interfaces, and variables with their type signatures. Use to understand what a module exposes without reading the entire file.
- `lsp_server__lsp_file_imports` — [lsp_server] Get all imports/dependencies of a file. Shows what modules this file depends on, including ES modules, CommonJS require(), and dynamic imports. Use to understand file dependencies.
- `lsp_server__lsp_find_implementations` — [lsp_server] Find all concrete implementations of an interface, abstract class, or abstract method. Use to understand how an abstraction is actually used in practice.
- `lsp_server__lsp_find_references` — [lsp_server] Find every usage of a symbol across the codebase. Use before renaming or deleting to understand impact. More complete than grep—finds semantic matches, not just text.
- `lsp_server__lsp_find_symbol` — [lsp_server] Find a symbol by name alone—no file path or position needed. Returns the definition location plus full context (type info, references, call hierarchy). Use when you know a symbol name but not where it is de…
- `lsp_server__lsp_folding_ranges` — [lsp_server] Get the foldable regions of a file (functions, classes, blocks, imports, comments). Use as a quick structural overview before reading specific sections.
- `lsp_server__lsp_format_document` — [lsp_server] Format a file according to project style settings (prettier, eslint, etc.). Use after making edits to ensure consistent formatting. Set apply=true to write changes.
- `lsp_server__lsp_goto_definition` — [lsp_server] Find where a function, class, or variable is defined. More accurate than grep—handles aliases, re-exports, and overloads correctly. Returns file path, line, and column of the definition.
- `lsp_server__lsp_goto_type_definition` — [lsp_server] Find the type that defines a variable, parameter, or return value. Use when you have a variable and want to see its interface/class definition, not where the variable itself is declared.
- `lsp_server__lsp_hover` — [lsp_server] Get the type signature and documentation for any symbol. Use to understand what a function accepts/returns or what type a variable has, without reading its implementation.
- `lsp_server__lsp_index_files` — [lsp_server] Open a batch of files so language servers begin publishing diagnostics for them. Required warm-up before lsp_workspace_diagnostics (which only sees opened files) and before lsp_related_files imported_by. Us…
- `lsp_server__lsp_inlay_hints` — [lsp_server] Get inferred type annotations and parameter-name hints for a range of code. Reveals variable types, return types, and named-parameter mappings without one hover per identifier. Ideal for understanding heavi…
- `lsp_server__lsp_related_files` — [lsp_server] Find files connected to a given file: what it imports and what imports it. Use to understand a file's dependencies and dependents before refactoring.
- `lsp_server__lsp_rename` — [lsp_server] Rename a symbol across the entire codebase safely. Handles all references, imports, and re-exports. Use dry_run=true (default) to preview changes before applying. More reliable than find-and-replace.
- `lsp_server__lsp_selection_range` — [lsp_server] Get the chain of semantic ranges enclosing a position — the expression, then its statement, then its block, up to the file. Use to pick the right range for lsp_code_actions (e.g., "extract this expression v…
- `lsp_server__lsp_server_status` — [lsp_server] Check which language servers are running and their state. Use to verify LSP is available before analysis or to debug connection issues.
- `lsp_server__lsp_signature_help` — [lsp_server] Get parameter hints for a function call. Use when you need to know what arguments a function expects and their types, especially for overloaded functions.
- `lsp_server__lsp_smart_search` — [lsp_server] Get comprehensive information about a symbol in one call: type signature, definition location, all references, implementations, and call hierarchy. Use when you need full context about something instead of…
- `lsp_server__lsp_start_server` — [lsp_server] Start a language server manually for a workspace. Usually not needed—servers auto-start when you use other LSP tools. Use only when you need explicit control over server lifecycle.
- `lsp_server__lsp_stop_server` — [lsp_server] Stop a running language server to free resources. Servers auto-stop after idle timeout, so manual stop is rarely needed.
- `lsp_server__lsp_type_hierarchy` — [lsp_server] Explore inheritance: find parent classes/interfaces (supertypes) and child classes/implementations (subtypes). Use to understand class relationships before modifying a base class or interface.
- `lsp_server__lsp_workspace_diagnostics` — [lsp_server] Get all errors and warnings across the entire project—no file path needed. Use during initial analysis to find problems or after changes to check overall project health. Only includes files opened in this s…
- `lsp_server__lsp_workspace_symbols` — [lsp_server] Find any function, class, interface, or type by name—no file path needed. Start here when exploring a codebase or locating where something is defined. Supports fuzzy matching.

## git_full (28)

- `git_full__git_add` — [git_full] Stage files for commit. Add file contents to the staging area (index) to prepare for the next commit.
- `git_full__git_blame` — [git_full] Show line-by-line authorship information for a file, displaying who last modified each line and when. For large files, use startLine/endLine to limit output.
- `git_full__git_branch` — [git_full] Manage branches: list all branches, show current branch, create a new branch, delete a branch, or rename a branch.
- `git_full__git_changelog_analyze` — [git_full] Gather git history context (commits, tags) and structured review instructions to support LLM-driven changelog analysis. Changelog file should be read separately; this tool provides the supporting git data and…
- `git_full__git_checkout` — [git_full] Switch branches or restore working tree files. Can checkout an existing branch, create a new branch, or restore specific files.
- `git_full__git_cherry_pick` — [git_full] Cherry-pick commits from other branches. Apply specific commits to the current branch without merging entire branches.
- `git_full__git_clean` — [git_full] Remove untracked files from the working directory. Requires force flag for safety. Use dry-run to preview files that would be removed.
- `git_full__git_clear_working_dir` — [git_full] Clear the session working directory setting. This resets the context without restarting the server. Subsequent git operations will require an explicit path parameter unless git_set_working_dir is called again.
- `git_full__git_clone` — [git_full] Clone a repository from a remote URL or local path. Accepts HTTP(S), SSH, git://, file://, and bare filesystem paths, with optional shallow cloning.
- `git_full__git_commit` — [git_full] Create a new commit with staged changes in the repository. Records a snapshot of the staging area with a commit message. **Commit Message Format:** Pass commit messages as JSON string parameters. Multi-line m…
- `git_full__git_diff` — [git_full] View differences between commits, branches, or working tree. Shows changes in unified diff format.
- `git_full__git_fetch` — [git_full] Fetch updates from a remote repository. Downloads objects and refs without merging them.
- `git_full__git_init` — [git_full] Initialize a new Git repository at the specified path. Creates a .git directory and sets up the initial branch.
- `git_full__git_log` — [git_full] View commit history with optional filtering by author, date range, file path, or commit message pattern.
- `git_full__git_merge` — [git_full] Merge branches together. Integrates changes from another branch into the current branch with optional merge strategies.
- `git_full__git_pull` — [git_full] Pull changes from a remote repository. Fetches and integrates changes into the current branch.
- `git_full__git_push` — [git_full] Push changes to a remote repository. Uploads local commits to the remote branch.
- `git_full__git_rebase` — [git_full] Rebase commits onto another branch. Reapplies commits on top of another base tip for a cleaner history.
- `git_full__git_reflog` — [git_full] View the reference logs (reflog) to track when branch tips and other references were updated. Useful for recovering lost commits.
- `git_full__git_remote` — [git_full] Manage remote repositories: list remotes, add new remotes, remove remotes, rename remotes, or get/set remote URLs.
- `git_full__git_reset` — [git_full] Reset current HEAD to specified state. Can be used to unstage files (soft), discard commits (mixed), or discard all changes (hard).
- `git_full__git_set_working_dir` — [git_full] Set the session working directory for all git operations so subsequent calls can omit the path parameter. Always returns a repository snapshot (status, recent commits, recent tags, remotes) to orient the call…
- `git_full__git_show` — [git_full] Show details of a git object (commit, tree, blob, or tag). Displays commit information and the diff of changes introduced.
- `git_full__git_stash` — [git_full] Manage stashes: list stashes, save current changes (push), restore changes (pop/apply), or remove stashes (drop/clear).
- `git_full__git_status` — [git_full] Show the working tree status including staged, unstaged, and untracked files.
- `git_full__git_tag` — [git_full] Manage tags: list all tags, create a new tag, delete a tag, or verify a signed tag. Tags are used to mark specific points in history (releases, milestones). Verify runs `git tag -v` and returns a structured r…
- `git_full__git_worktree` — [git_full] Manage multiple working trees: list worktrees, add new worktrees for parallel work, remove worktrees, or move worktrees to new locations.
- `git_full__git_wrapup_instructions` — [git_full] Returns a Git wrap-up protocol: an acceptance-criteria checklist the agent must satisfy before the session is considered shipped. Uses the operator's custom instructions if configured, otherwise emits a gener…

## github_pat (26)

- `github_pat__add_issue_comment` — [github_pat] Add a comment to an existing issue
- `github_pat__create_branch` — [github_pat] Create a new branch in a GitHub repository
- `github_pat__create_issue` — [github_pat] Create a new issue in a GitHub repository
- `github_pat__create_or_update_file` — [github_pat] Create or update a single file in a GitHub repository
- `github_pat__create_pull_request` — [github_pat] Create a new pull request in a GitHub repository
- `github_pat__create_pull_request_review` — [github_pat] Create a review on a pull request
- `github_pat__create_repository` — [github_pat] Create a new GitHub repository in your account
- `github_pat__fork_repository` — [github_pat] Fork a GitHub repository to your account or specified organization
- `github_pat__get_file_contents` — [github_pat] Get the contents of a file or directory from a GitHub repository
- `github_pat__get_issue` — [github_pat] Get details of a specific issue in a GitHub repository.
- `github_pat__get_pull_request` — [github_pat] Get details of a specific pull request
- `github_pat__get_pull_request_comments` — [github_pat] Get the review comments on a pull request
- `github_pat__get_pull_request_files` — [github_pat] Get the list of files changed in a pull request
- `github_pat__get_pull_request_reviews` — [github_pat] Get the reviews on a pull request
- `github_pat__get_pull_request_status` — [github_pat] Get the combined status of all status checks for a pull request
- `github_pat__list_commits` — [github_pat] Get list of commits of a branch in a GitHub repository
- `github_pat__list_issues` — [github_pat] List issues in a GitHub repository with filtering options
- `github_pat__list_pull_requests` — [github_pat] List and filter repository pull requests
- `github_pat__merge_pull_request` — [github_pat] Merge a pull request
- `github_pat__push_files` — [github_pat] Push multiple files to a GitHub repository in a single commit
- `github_pat__search_code` — [github_pat] Search for code across GitHub repositories
- `github_pat__search_issues` — [github_pat] Search for issues and pull requests across GitHub repositories
- `github_pat__search_repositories` — [github_pat] Search for GitHub repositories
- `github_pat__search_users` — [github_pat] Search for users on GitHub
- `github_pat__update_issue` — [github_pat] Update an existing issue in a GitHub repository
- `github_pat__update_pull_request_branch` — [github_pat] Update a pull request branch with the latest changes from the base branch

## code_index (25)

- `code_index__find_path` — [code_index] Цепочка вызовов между двумя функциями за ОДИН вызов. Бери его на вопросы вида «есть ли путь от A до B», «как из A попадают в B», «через что A вызывает B»: кратчайший путь по графу ищет сервер. НЕ восстанавл…
- `code_index__find_symbol` — [code_index] Навигация: ГДЕ определён символ по ТОЧНОМУ имени — локации функций/классов/переменных/импортов БЕЗ тел (как search_*). Тело конкретного — get_function/get_class. Возвращает {functions, classes, variables, i…
- `code_index__get_call_tree` — [code_index] Дерево вызовов на НЕСКОЛЬКО уровней за ОДИН вызов. Бери его на вопросы вида «кто вызывает того, кто вызывает X», «цепочка вызовов вверх/вниз», «дерево вызовов на N уровней»: обход по уровням делает сервер.…
- `code_index__get_callees` — [code_index] Что вызывает данная функция (callees) — весь список за ОДИН вызов. В каждой записи уже есть caller, callee, line, path файла с вызовом, а для однозначных имён ещё и callee_path/callee_line — место, где вызы…
- `code_index__get_callers` — [code_index] Найти вызывателей функции (callers) в указанном репо. limit — cap (default 200); на «горячих» функциях ответ обрезается с {truncated,total,limit}. Возвращает JSON-массив CallRecord. Для 1С к вызовам из кода…
- `code_index__get_class` — [code_index] Тело класса/структуры по ТОЧНОМУ имени (с исходником). НЕуникальное имя (совпадений > порога) → тела опускаются, локации + hint, уточните path_glob. Навигация без тел — find_symbol; поиск по словам — search…
- `code_index__get_file_summary` — [code_index] Карта/оглавление файла БЕЗ тел функций/классов (безопасно на больших модулях): имена, сигнатуры (args/return_type), диапазоны строк, обрезанные docstring, импорты, переменные + functions_total/classes_total…
- `code_index__get_function` — [code_index] Тело функции по ТОЧНОМУ имени (с исходником). Уникальное имя → одно тело. НЕуникальное (совпадений > порога) → тела опускаются, возвращаются локации + hint: уточните path_glob к нужному файлу. Навигация «гд…
- `code_index__get_imports` — [code_index] Импорты файла (file_id) или модуля (module) в указанном репо. limit — cap (default 200); при обрезке {truncated,total,limit}. Возвращает JSON-массив ImportRecord.
- `code_index__get_stats` — [code_index] Статистика индекса. Если repo указан — для одного репо, иначе — массив по всем подключённым репо.
- `code_index__git_changed_files` — [code_index] Изменённые git-файлы между двумя снимками (from/to — ревизия или локальная дата; to по умолчанию HEAD, без from диапазон пуст; tz — смещение для дат, по умолчанию локальный пояс). path_glob — glob по индекс…
- `code_index__git_changes_by_object` — [code_index] Изменения git, сгруппированные по объектам метаданных 1С. from/to — ревизия или локальная дата (to по умолчанию HEAD), limit — максимум объектов (default 100), include_files — отдавать пути внутри объектов…
- `code_index__git_diff` — [code_index] Unified diff одного файла между двумя снимками. ОБЯЗАТЕЛЕН буквальный path от корня индекса (from/to — ревизия или локальная дата, to по умолчанию HEAD; tz — смещение для дат, по умолчанию локальный пояс).…
- `code_index__git_log` — [code_index] История git-коммитов репозитория. ОБЯЗАТЕЛЕН repo (git-слой включается git = true в daemon.toml). rev — хеш/ветка/тег/локальная дата (YYYY-MM-DD, YYYY-MM-DD HH:MM, YYYY-MM-DDTHH:MM), по умолчанию HEAD; tz —…
- `code_index__git_show_file` — [code_index] Историческое содержимое файла из git (show <rev>:<path>). ОБЯЗАТЕЛЕН буквальный path от корня индекса; rev — хеш/ветка/тег/локальная дата (по умолчанию HEAD); tz — смещение для дат, по умолчанию локальный п…
- `code_index__grep_body` — [code_index] Поиск ТОЛЬКО в телах функций и классов (module-level код — объявления Перем, таблицы инициализации/маршрутизации, константы и строковые литералы ВНЕ процедур — НЕ виден; для поиска по всему файлу бери grep_…
- `code_index__grep_code` — [code_index] Regex-поиск по ПОЛНОМУ тексту code-файлов (Phase 2, v0.8.0; параметр regex=, синоним query=; pattern= — буквальная подстрока без учёта регистра, как в grep_body); приоритет непустых критериев regex → query…
- `code_index__grep_text` — [code_index] Regex-поиск по содержимому text-файлов (параметр regex=, синоним query=; pattern= — буквальная подстрока без учёта регистра, как в grep_body); приоритет непустых критериев regex → query → pattern, конфликт…
- `code_index__health` — [code_index] Проверка живости MCP-сервера и демона индексации. brief=true возвращает компактную сводку, по умолчанию — подробности по всем репо.
- `code_index__list_files` — [code_index] Список файлов в индексе с фильтрами. pattern — glob по пути (`**/*.py`; альтернативы `{a,b}`: `**/*.{rs,toml}`), path_prefix — префикс (`src/auth/`), language — язык. Возвращает JSON-массив строк "<path> \|…
- `code_index__read_file` — [code_index] Прочитать содержимое файла из индекса. ОБЯЗАТЕЛЬНЫ оба параметра: repo (алиас репозитория, список — get_stats) и path. Отдаёт реальный content и для text-файлов (yaml/md/json/toml/xml/sh и др.), и для code-…
- `code_index__search_class` — [code_index] Нечёткий FTS-поиск классов/структур по СЛОВАМ (bm25): имя важнее docstring. Выдача БЕЗ тел — только локации (имя/путь/строки/bases). Тело конкретного класса — get_class; локации по ТОЧНОМУ имени — find_symb…
- `code_index__search_function` — [code_index] Нечёткий FTS-поиск функций по СЛОВАМ (bm25, OR между словами, префиксные термы): имя важнее qualified_name/docstring. Принимает и точное имя, и описание из слов ('расчёт цены продажи реализация'). Выдача БЕ…
- `code_index__search_text` — [code_index] FTS поиск по текстовым файлам (md, txt, yaml, toml) в указанном репо. path_glob — опциональный фильтр по пути. Возвращает JSON-массив [{path, snippet}].
- `code_index__stat_file` — [code_index] Метаданные файла из индекса: existence, размер, mtime, lines_total, language, category. Чистая выборка из таблицы files (быстро). ОБЯЗАТЕЛЬНЫ оба параметра: repo (алиас репозитория, список — get_stats) и pa…

## playwright (25)

- `playwright__browser_click` — [playwright] Perform click on a web page
- `playwright__browser_close` — [playwright] Close the page
- `playwright__browser_console_messages` — [playwright] Returns all console messages
- `playwright__browser_drag` — [playwright] Perform drag and drop between two elements
- `playwright__browser_drop` — [playwright] Drop files or MIME-typed data onto an element, as if dragged from outside the page. At least one of "paths" or "data" must be provided.
- `playwright__browser_emulate_media` — [playwright] Emulate CSS media features for the page, for example switch between the light and dark color scheme. Omitted parameters are left unchanged; null clears an override.
- `playwright__browser_evaluate` — [playwright] Evaluate JavaScript expression on page or element
- `playwright__browser_file_upload` — [playwright] Upload one or multiple files
- `playwright__browser_fill_form` — [playwright] Fill multiple form fields
- `playwright__browser_find` — [playwright] Search the accessibility snapshot of the current page for text or a regular expression. Returns matching snapshot nodes with a few lines of surrounding context (like search snippets), each shown under its p…
- `playwright__browser_handle_dialog` — [playwright] Handle a dialog
- `playwright__browser_hover` — [playwright] Hover over element on page
- `playwright__browser_navigate` — [playwright] Navigate to a URL
- `playwright__browser_navigate_back` — [playwright] Go back to the previous page in the history
- `playwright__browser_network_request` — [playwright] Returns full details (headers and body) of a single network request, or a single part if `part` is set. Use the number from browser_network_requests.
- `playwright__browser_network_requests` — [playwright] Returns a numbered list of network requests since loading the page. Use browser_network_request with the number to get full details.
- `playwright__browser_press_key` — [playwright] Press a key on the keyboard
- `playwright__browser_resize` — [playwright] Resize the browser window
- `playwright__browser_run_code_unsafe` — [playwright] Run a Playwright code snippet. Unsafe: executes arbitrary JavaScript in the Playwright server process and is RCE-equivalent.
- `playwright__browser_select_option` — [playwright] Select an option in a dropdown
- `playwright__browser_snapshot` — [playwright] Capture accessibility snapshot of the current page, this is better than screenshot
- `playwright__browser_tabs` — [playwright] List, create, close, or select a browser tab.
- `playwright__browser_take_screenshot` — [playwright] Take a screenshot of the current page. You can't perform actions based on the screenshot, use browser_snapshot for actions.
- `playwright__browser_type` — [playwright] Type text into editable element
- `playwright__browser_wait_for` — [playwright] Wait for text to appear or disappear or a specified time to pass

## fs (14)

- `fs__create_directory` — [fs] Create a new directory or ensure a directory exists. Can create multiple nested directories in one operation. If the directory already exists, this operation will succeed silently. Perfect for setting up directory…
- `fs__directory_tree` — [fs] Get a recursive tree view of files and directories as a JSON structure. Each entry includes 'name', 'type' (file/directory), and 'children' for directories. Files have no children array, while directories always ha…
- `fs__edit_file` — [fs] Make line-based edits to a text file. Each edit replaces exact line sequences with new content. Returns a git-style diff showing the changes made. Only works within allowed directories.
- `fs__get_file_info` — [fs] Retrieve detailed metadata about a file or directory. Returns comprehensive information including size, creation time, last modified time, permissions, and type. This tool is perfect for understanding file characte…
- `fs__list_allowed_directories` — [fs] Returns the list of directories that this server is allowed to access. Subdirectories within these allowed directories are also accessible. Use this to understand which directories and their nested paths are availa…
- `fs__list_directory` — [fs] Get a detailed listing of all files and directories in a specified path. Results clearly distinguish between files and directories with [FILE] and [DIR] prefixes. This tool is essential for understanding directory…
- `fs__list_directory_with_sizes` — [fs] Get a detailed listing of all files and directories in a specified path, including sizes. Results clearly distinguish between files and directories with [FILE] and [DIR] prefixes. This tool is useful for understand…
- `fs__move_file` — [fs] Move or rename files and directories. Can move files between directories and rename them in a single operation. If the destination exists, the operation will fail. Works across different directories and can be used…
- `fs__read_file` — [fs] Read the complete contents of a file as text. DEPRECATED: Use read_text_file instead.
- `fs__read_media_file` — [fs] Read a file and return it as a base64-encoded content block with its MIME type. Image and audio files are returned as image/audio content; any other file type is returned as an embedded resource. Only works within…
- `fs__read_multiple_files` — [fs] Read the contents of multiple files simultaneously. This is more efficient than reading files one by one when you need to analyze or compare multiple files. Each file's content is returned with its path as a refere…
- `fs__read_text_file` — [fs] Read the complete contents of a file from the file system as text. Handles various text encodings and provides detailed error messages if the file cannot be read. Use this tool when you need to examine the contents…
- `fs__search_files` — [fs] Recursively search for files and directories matching a pattern. The patterns should be glob-style patterns that match paths relative to the working directory. Use pattern like '*.ext' to match files in current dir…
- `fs__write_file` — [fs] Create a new file or completely overwrite an existing file with new content. Use with caution as it will overwrite existing files without warning. Handles text content with proper encoding. Only works within allowe…

## mcp_terminal (13)

- `mcp_terminal__command_history_query` — [mcp_terminal] Universal command history query tool with pagination, search, individual reference, and analytics capabilities. Supports: entry references via execution_id (avoiding duplication with process_get_execution…
- `mcp_terminal__delete_execution_outputs` — [mcp_terminal] Delete one or more output files by their output_ids. Requires explicit confirmation flag to prevent accidental deletion. Useful for cleanup after processing results.
- `mcp_terminal__get_cleanup_suggestions` — [mcp_terminal] Get automatic cleanup suggestions for output file management. Analyzes current directory size and file age to recommend cleanup candidates. Helps manage disk usage by identifying old or large files.
- `mcp_terminal__list_execution_outputs` — [mcp_terminal] List all output files generated by command executions, including stdout, stderr, and log files. Supports filtering by execution ID, output type, or filename pattern.
- `mcp_terminal__perform_auto_cleanup` — [mcp_terminal] Perform automatic cleanup of old output files based on age and retention policies. Supports dry-run preview and preserves a configurable number of recent files.
- `mcp_terminal__process_get_execution` — [mcp_terminal] Retrieve detailed information about a specific command execution, including status, output, execution time, and any errors. Use the execution_id returned from shell_execute.
- `mcp_terminal__read_execution_output` — [mcp_terminal] Read retained output from a command execution. The output_id does not bypass max_output_size; output_truncated=true means additional data was discarded to protect server memory.
- `mcp_terminal__shell_execute` — [mcp_terminal] Execute shell commands with bounded output retention. When output_id is present, read_execution_output returns the retained output; output_truncated=true means data beyond max_output_size was not retained…
- `mcp_terminal__shell_set_default_workdir` — [mcp_terminal] Set the default working directory for command execution
- `mcp_terminal__terminal_close` — [mcp_terminal] Close terminal session
- `mcp_terminal__terminal_get_info` — [mcp_terminal] Get terminal detailed information
- `mcp_terminal__terminal_list` — [mcp_terminal] List active terminal sessions
- `mcp_terminal__terminal_operate` — [mcp_terminal] Unified host-terminal operations: create sessions, send input, and get output with automatic position tracking. Creation and input are unavailable in restrictive sandbox mode.

## screenplaywriter (12)

- `screenplaywriter__add_scene` — [screenplaywriter] Add a new scene to a stored screenplay. Writes the modified screenplay to disk.
- `screenplaywriter__character_report` — [screenplaywriter] Get detailed stats for all characters in a stored screenplay.
- `screenplaywriter__edit_scene` — [screenplaywriter] Replace a scene in a stored screenplay. Writes the modified screenplay to disk.
- `screenplaywriter__export_fountain` — [screenplaywriter] Export a stored screenplay back to Fountain format and save to disk.
- `screenplaywriter__get_scene` — [screenplaywriter] Get a specific scene from a stored screenplay by number.
- `screenplaywriter__list_screenplays` — [screenplaywriter] List all currently loaded screenplays in memory.
- `screenplaywriter__load_screenplay_file` — [screenplaywriter] Load a Fountain screenplay from a file path on disk and parse it.
- `screenplaywriter__parse_screenplay` — [screenplaywriter] Parse a Fountain screenplay from text or file into a structured AST. This is the first step before any analysis or editing.
- `screenplaywriter__remove_scene` — [screenplaywriter] Remove a scene from a stored screenplay.
- `screenplaywriter__runtime_estimate` — [screenplaywriter] Estimate the runtime of a stored screenplay based on page count (1 page ≈ 1 minute).
- `screenplaywriter__scene_breakdown` — [screenplaywriter] Get a production breakdown of all scenes: characters, action/dialogue lines, estimated pages.
- `screenplaywriter__write_screenplay` — [screenplaywriter] Write a new screenplay in Fountain format. The LLM should provide proper Fountain syntax. Saves to disk.

## rust_analyzer (11)

- `rust_analyzer__rust_analyzer_code_actions` — [rust_analyzer] Get available code actions for a range in a Rust file
- `rust_analyzer__rust_analyzer_completion` — [rust_analyzer] Get code completion suggestions at a specific position
- `rust_analyzer__rust_analyzer_definition` — [rust_analyzer] Go to definition of a symbol at a specific position
- `rust_analyzer__rust_analyzer_diagnostics` — [rust_analyzer] Get compiler diagnostics (errors, warnings, hints) for a Rust file
- `rust_analyzer__rust_analyzer_format` — [rust_analyzer] Format a Rust file using rust-analyzer
- `rust_analyzer__rust_analyzer_hover` — [rust_analyzer] Get hover information for a symbol at a specific position in a Rust file
- `rust_analyzer__rust_analyzer_references` — [rust_analyzer] Find all references to a symbol at a specific position
- `rust_analyzer__rust_analyzer_rename` — [rust_analyzer] Rename the Rust symbol at a position and return the edits that carry the rename out across the whole workspace. Changes no files: apply the returned edits yourself. Renaming a module also renames its fil…
- `rust_analyzer__rust_analyzer_set_workspace` — [rust_analyzer] Set the workspace root directory for rust-analyzer
- `rust_analyzer__rust_analyzer_symbols` — [rust_analyzer] Get document symbols (functions, structs, etc.) for a Rust file
- `rust_analyzer__rust_analyzer_workspace_diagnostics` — [rust_analyzer] Get all compiler diagnostics across the entire workspace

## memory (9)

- `memory__add_observations` — [memory] Add new observations to existing entities in the knowledge graph
- `memory__create_entities` — [memory] Create multiple new entities in the knowledge graph. An entity whose name already exists, or repeats an earlier entity in the same call, is skipped and its observations are not added; the result lists the skipp…
- `memory__create_relations` — [memory] Create multiple new relations between entities in the knowledge graph. Relations should be in active voice
- `memory__delete_entities` — [memory] Delete multiple entities and their associated relations from the knowledge graph
- `memory__delete_observations` — [memory] Delete specific observations from entities in the knowledge graph
- `memory__delete_relations` — [memory] Delete multiple relations from the knowledge graph
- `memory__open_nodes` — [memory] Open specific nodes in the knowledge graph by their names
- `memory__read_graph` — [memory] Read the entire knowledge graph
- `memory__search_nodes` — [memory] Search for nodes in the knowledge graph based on a query

## ast_grep_official (7)

- `ast_grep_official__analyze-imports` — [ast_grep_official] Analyze import statements and dependencies in your codebase. Choose "usage" to see which imports are actually used (great for refactoring), or "discovery" to explore all imports and identifiers in th…
- `ast_grep_official__dump_syntax_tree` — [ast_grep_official] Dump code's syntax structure or dump a query's pattern structure. This is useful to discover correct syntax kind and syntax tree structure. Call it when debugging a rule. The tool requires three argu…
- `ast_grep_official__find_code` — [ast_grep_official] Find code in a project folder that matches the given ast-grep pattern. Pattern is good for simple and single-AST node result. For more complex usage, please use YAML by `find_code_by_rule`.
- `ast_grep_official__find_code_by_rule` — [ast_grep_official] Find code using ast-grep's YAML rule in a project folder. YAML rule is more powerful than simple pattern and can perform complex search like find AST inside/having another AST. It is a more advanced…
- `ast_grep_official__rewrite_code` — [ast_grep_official] Transform and refactor code using AST-based find-and-replace patterns. Use metavariables ($VAR, $$$VARS) in both pattern and replacement. Example: Find `console.log($ARG)` and replace with `logger.in…
- `ast_grep_official__scan-code` — [ast_grep_official] Analyze TypeScript code for common bugs, performance issues and best practices. Detects problems like: type safety violations, loose object types, incorrect async patterns (await in Promise.all) and…
- `ast_grep_official__test_match_code_rule` — [ast_grep_official] Test a code against an ast-grep YAML rule. This is useful to test a rule before using it in a project.

## semgrep_local (7)

- `semgrep_local__analyze_results` — [semgrep_local] Analyzes scan results
- `semgrep_local__compare_results` — [semgrep_local] Compares two scan results
- `semgrep_local__create_rule` — [semgrep_local] Creates a new Semgrep rule
- `semgrep_local__export_results` — [semgrep_local] Exports scan results in various formats
- `semgrep_local__filter_results` — [semgrep_local] Filters scan results by various criteria
- `semgrep_local__list_rules` — [semgrep_local] Lists available Semgrep rules
- `semgrep_local__scan_directory` — [semgrep_local] Performs a Semgrep scan on a directory

## analysis (6)

- `analysis__corpus_search` — [analysis] Search local OWASP cheat sheets, the Web Security Testing Guide and the payload library. Returns narrow passages with file:line. Use this instead of loading whole documents.
- `analysis__corpus_topics` — [analysis] List what is in the local reference corpus.
- `analysis__diff_responses` — [analysis] Diff two HTTP responses. The core IDOR evidence artifact - the only difference should be the object you had no right to read.
- `analysis__extract_endpoints` — [analysis] Mine a JS/TS bundle for API paths, external services, object identifiers and hardcoded secrets.
- `analysis__jwt_decode` — [analysis] Decode a JWT and triage algorithm, expiry and claim contents. Decoding does NOT prove validity.
- `analysis__parse_burp` — [analysis] Extract hosts, methods and notable requests from a Burp XML project export.

## sqlite (6)

- `sqlite__append_insight` — [sqlite] Add a business insight to the memo
- `sqlite__create_table` — [sqlite] Create a new table in the SQLite database
- `sqlite__describe_table` — [sqlite] Get the schema information for a specific table
- `sqlite__list_tables` — [sqlite] List all tables in the SQLite database
- `sqlite__read_query` — [sqlite] Execute a SELECT query on the SQLite database
- `sqlite__write_query` — [sqlite] Execute an INSERT, UPDATE, or DELETE query on the SQLite database

## time (6)

- `time__convert_time` — [time] Convert time between timezones.
- `time__current_time` — [time] Get the current date and time.
- `time__days_in_month` — [time] Get the number of days in a month. If no date is provided, get the number of days in the current month.
- `time__get_timestamp` — [time] Get the timestamp for the time.
- `time__get_week_year` — [time] Get the week and isoWeek of the year.
- `time__relative_time` — [time] Get the relative time from now.

## weavatrix_git (6)

- `weavatrix_git__git_diff` — [weavatrix_git] Compare two commits and return bounded, byte-evidenced tree changes.
- `weavatrix_git__git_head` — [weavatrix_git] Resolve HEAD and report repository identity without launching Git.
- `weavatrix_git__git_history` — [weavatrix_git] Read bounded commit history with exact object IDs and pagination.
- `weavatrix_git__git_snapshot` — [weavatrix_git] Read a canonical immutable manifest for one revision with pagination.
- `weavatrix_git__git_status` — [weavatrix_git] Read tracked index/worktree status; untracked files are intentionally excluded.
- `weavatrix_git__git_worktree_safety` — [weavatrix_git] Read-only worktree safety: clean, ignored-only, untracked, or dirty tracked. Never mutates.

## rebut (5)

- `rebut__review` — [rebut] Explicit opt-in provider review. Local per-device ledger; budgets are not shared with another machine or Worker. Keep the original request_id and backend after uncertainty; never replay another backend's uncerta…
- `rebut__review_many` — [rebut] Run two or three paid reviews in parallel only after explicit user approval of the selected profiles. The backend admits the entire group against shared budget and concurrency limits. Keep every original request…
- `rebut__review_pair` — [rebut] Use only when the user explicitly opts in to two paid reviews with distinct profiles. Dispatches through the active backend in parallel and shares its budget and concurrency limits. Keep both request IDs. After…
- `rebut__review_status` — [rebut] Read local metadata only; no paid execution and no review-body replay.
- `rebut__review_verify` — [rebut] Check selected prior hypotheses against a fresh frozen snapshot with OpenAI or Anthropic. This is a new paid review. Prior claims are caller-provided and unverified. Citation checks confirm submitted line ranges…

## secstack (5)

- `secstack__analyze_headers` — [secstack] Assess a raw HTTP response header block.
- `secstack__fetch_raw` — [secstack] Fetch one URL and return the RAW response (status, headers, body). Scope-enforced. Feed the output to diff_responses for IDOR proofs.
- `secstack__run_ffuf` — [secstack] Content discovery with fuzzing. Target must contain FUZZ.
- `secstack__run_httpx` — [secstack] Probe hosts for liveness, title, status code, technology.
- `secstack__run_nuclei` — [secstack] Run Nuclei templates against an in-scope target. Scope-enforced. Returns parsed findings, not raw JSON.

## docs_rs (4)

- `docs_rs__docs_rs_get_item` — [docs_rs] Get documentation content of a specific item (module, struct, trait, enum, function, etc.) within a crate
- `docs_rs__docs_rs_readme` — [docs_rs] Get README/overview content of the specified crate
- `docs_rs__docs_rs_search_crates` — [docs_rs] Search for Rust crates by keywords on crates.io.
- `docs_rs__docs_rs_search_in_crate` — [docs_rs] Search for traits, structs, methods, etc. from the crate's all.html page. To get a module, use docs_rs_get_item instead.

## node_repl (4)

- `node_repl__js` — [node_repl] Execute JavaScript in a persistent `node_repl` with top-level await. Top-level bindings persist until `js_reset` and can be redeclared. Use `const` for stable values and `let` for changing values. Use dynami…
- `node_repl__js_add_node_module_dir` — [node_repl] Add an absolute `node_modules` directory for package imports. The directory remains available after `js_reset`.
- `node_repl__js_reset` — [node_repl] Reset the JavaScript kernel and clear all bindings.
- `node_repl__turn_ended` — [node_repl] Notify trusted libraries that a Codex turn ended. Repeated notifications for the same session and turn are ignored.

## pdf (3)

- `pdf__extract_text` — [pdf] Extract laid-out text from a PDF. Returns page-delimited text and truncates to max_chars.
- `pdf__pdf_info` — [pdf] Return pdfinfo metadata for a PDF, including page count.
- `pdf__search` — [pdf] Case-insensitive text search in a PDF. Returns page number and matching lines.

## research (3)

- `research__market_check` — [research] Organic niche snapshot for a product keyword: DDG suggest breadth (demand space) + approximate Etsy saturation (competition proxy).
- `research__suggest` — [research] DuckDuckGo autocomplete query-space for a keyword.
- `research__trend` — [research] 12-month Google Trends trajectory for a keyword.

## websearch (3)

- `websearch__expand_link` — [websearch] Expand a shortened ref://<id> link token from search results back into the full URL. Search results replace very long URLs with short ref:// tokens to save space. fetch_content accepts those tokens directly,…
- `websearch__fetch_content` — [websearch] Fetch and extract the main text content from a webpage. Strips out navigation, headers, footers, scripts, and styles to return clean readable text. Use this after searching to read the full content of a spec…
- `websearch__search` — [websearch] Search the web using DuckDuckGo. Returns a list of results with titles, URLs, and snippets. Use this to find current information, research topics, or locate specific websites. For best results, use specific…

## context7 (2)

- `context7__query-docs` — [context7] Retrieves and queries up-to-date documentation and code examples from Context7 for any programming library or framework. You must call 'Resolve Context7 Library ID' tool first to obtain the exact Context7-com…
- `context7__resolve-library-id` — [context7] Resolves a package/product name to a Context7-compatible library ID and returns matching libraries. You MUST call this function before 'Query Documentation' tool to obtain a valid Context7-compatible library…

## fetch (2)

- `fetch__fetch_url` — [fetch] Fetch a URL, support HTML, text, and image
- `fetch__fetch_youtube_transcript` — [fetch] Fetch transcript for a Youtube video URL

## duckdb (1)

- `duckdb__query` — [duckdb] Execute a query on the DuckDB database

## grep (1)

- `grep__searchGitHub` — [grep] Find real-world code examples from over a million public GitHub repositories to help answer programming questions. **IMPORTANT: This tool searches for literal code patterns (like grep), not keywords. Search for a…

## think (1)

- `think__sequentialthinking` — [think] A detailed tool for dynamic and reflective problem-solving through thoughts. This tool helps analyze problems through a flexible thinking process that can adapt and evolve. Each thought can build on, question, o…
