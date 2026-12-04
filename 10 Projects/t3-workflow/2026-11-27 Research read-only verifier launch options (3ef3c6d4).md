---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A06f3fbf2-9eee-4c53-b361-2904dabc87f9%3Adelegate-task%3A3ef3c6d4-c4cf-4b1e-9174-3a351fc9e565"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-27T16:21:53.269Z"
provider: "pi"
created: "2026-11-27T16:04:46.045Z"
updated: "2026-12-04T16:22:53.021Z"
source: "t3"
generated: true
---

# Research: read-only verifier launch options

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-27 16:04 · user

Act as the research sub-agent for this task.

Read-only research task in the repository /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow (Python 3.12, standard library only; it drives T3 Code through the `t3` CLI).

QUESTION: a "verification" thread must be launched by this watcher with read-only tools (no file edits, no shell writes), on a chosen provider and model, and the parent must be able to read its final reply. The CLI (`t3 thread start`) has no `runtimeMode` flag. Investigate what is actually available on THIS machine, against primary sources only:

1. The `t3` CLI 0.1.9 (`~/.local/bin/t3`, binary at `~/.t3/runtime/versions/0.1.9/t3`): list every flag and every subcommand that can influence a thread's runtime mode, interaction mode, approval policy or tool permissions. Include `t3 thread start --help`, `t3 thread --help`, `t3 --help`, `t3 mcp --help` if it exists, and the CLI source embedded in the binary (`strings` around the command definitions). Say plainly if nothing exists.
2. The T3 MCP surface: does this machine expose an MCP server to external processes (not only to T3-spawned agents)? Look for a `t3 mcp` subcommand, `~/.t3/` configuration, a listening socket or port, and the MCP tool list. The evidence must be a command output or a config file, not a guess. Also report transport (stdio/http), the handshake needed, and whether it can create a thread in a chosen project with `runtimeMode: "read-only"` (or whatever the real enum is) — quote the tool schema.
3. The DB read-only path: in `~/.t3/userdata/statev2.sqlite`, what values does `runtime_mode` take across existing threads (`select runtime_mode, count(*) from orchestration_v2_projection_threads group by 1`), and is there any table/column that records the tools a thread was allowed to use? Quote schema lines.
4. The fallback if no read-only launch exists from stdlib: what can be enforced from OUTSIDE the thread (for example: verifier runs in a throwaway git worktree so it can only damage a copy; the watcher refuses a verdict if the project's git status changed during verification). Assess each fallback against the repo's invariants in `AGENTS.md` and the policy in `docs/independent-verification.md` §3.

WRITE the result to exactly one file: `docs/readonly-verifier.md`. Nothing else, no commits. Shape: "what was measured" (commands + output), "what exists and what does not", "recommended approach for a stdlib-only watcher" with a decision table, "sources" (file:line, command). Badge each claim [measured], [code], [schema] or [inference]; invent nothing. No network. Do not start a thread, do not write to T3's database, do not touch ~/.local/state/t3-workflow/reports/. Reply with a 10-line summary and the file path.

### 2026-11-27 16:05 · assistant

I'll start by confirming the environment and reading the primary sources.

### 2026-11-27 16:17 · assistant

All evidence is gathered. Writing the report.

### 2026-11-27 16:21 · assistant

Done. `docs/readonly-verifier.md` — 612 lines, the only change in the tree (`git status` → `?? docs/readonly-verifier.md`).

**10-line summary**

1. **No read-only launch exists.** `RuntimeMode$1 = ["approval-required","auto-accept-edits","auto","full-access"]`, default `full-access` (`strings` 1104017) — no read-only member anywhere in the runtime-mode literals.
2. **Nothing on the CLI touches it.** `thread start` flags are `--base-dir --title --provider --model --worktree --branch --wait --json`. The one `read-only` on the whole CLI is `t3 environment link --access` — access granted to agents arriving from *another* environment.
3. **`t3 mcp` does not exist** (`Unknown command "mcp"`). Two hidden commands do (`acp-mcp-bridge`, `acp-mcp-call`) but both refuse without `T3_ACP_MCP_ENDPOINT`/`_AUTHORIZATION`, injected only into spawned agents.
4. **An MCP endpoint is listening** at `http://127.0.0.1:3773/mcp` (HTTP POST/JSON-RPC/SSE, `mcp-protocol-version: 2025-06-18`). Unauthenticated `initialize` → `401`, `www-authenticate: Bearer resource_metadata="…/.well-known/oauth-protected-resource/mcp"`; that metadata advertises `orchestration:read|operate`.
5. **External MCP clients can authenticate but cannot launch threads** — tokens come from an in-memory `Map` bound to a spawned `threadId`+`providerSessionId`, and thread tools fail with `thread_credential_required` ("needs an agent running inside T3 Code").
6. **`read-only` is a credential, not a mode.** `mcpClientScopes("read-only") = ["orchestration:read"]`; `clientModeCeiling` maps read-only → `approval-required`. So read-only *excludes* thread creation — the two requirements are mutually exclusive in 0.1.9.
7. **DB:** `select runtime_mode, count(*) … group by 1` → `('full-access', 281)`; `provider_session_runtime` → 39 × full-access. Schema has `runtime_mode`/`interaction_mode` only; a census of every `tool|permission|sandbox|allow|policy` column returns just `mcp_app_model_context.tool`. No tool allowlist is persisted.
8. **Forcing a narrow mode would break the watcher, not secure it:** the injected pi extension turns every non-read tool into `ctx.ui.confirm(...)` under any non-`full-access` mode — a headless run lands in §3 row 8 (`waiting → blocked`), never a refusal. Claude/Codex have real read-only sandboxes but are `enabled: false` here, and `sandboxPolicy` is turn-level with no CLI surface.
9. **Recommended:** stop asking T3 for a read-only thread. Enforce evidence integrity outside it — G1 fingerprint at proof time, G2 commit-then-`--worktree <sha>` (verifier sees exactly `HEAD^{tree}`), G3 refuse the verdict if the project folder's fingerprint changed (measured happening live: commit `123afbc` landed mid-research), G4 assert `worktreePath`/`runCount`/profile/mode via `thread show --json`. Option 5 (throwaway clone as its own project) held; option 2 rejected.
10. **Document shape as requested:** commands + verbatim output, an exists/does-not-exist table, a 6-option decision table with an AGENTS.md-invariant + §3-row fit table, then sources by `file:line` and `strings` line number, every claim badged `[measured]`/`[code]`/`[schema]`/`[inference]`.

Skills used: none matched (research/documentation task, no code change); `documentation-and-adrs` conventions were followed via the repo's own `docs/` style.


## Links

- Back to [[t3-workflow Index]]
