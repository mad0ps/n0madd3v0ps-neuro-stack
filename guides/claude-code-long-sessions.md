# Claude Code for long-running sessions: what to set up

**English** · [Русский](claude-code-long-sessions.ru.md)

A summary and checklist based on **[Rethinking Claude Code best practices](https://claude.dev/blog/rethinking-claude-code-best-practices/)** (Lydia Hallie, Claude Code blog, December 16, 2026, ~38 min read).
The original as markdown (handy to feed to Claude): https://claude.dev/blog/rethinking-claude-code-best-practices.md

> The flags `--cloud`, `--permission-mode`, `--settings` and the subcommands `claude auto-mode config | critique | defaults | reset` were checked against Claude Code **2.1.352** (December 18, 2026). Everything else comes from the article. Claude Code changes fast, so check against `claude --help` and the [docs](https://code.claude.com/docs) before you apply anything.

## The idea in three lines

Best practices used to be about the prompt. Now they are about the setup. The model works on its own for hours, so a person no longer watches every step. Everything a person used to do by hand (steer, approve, say no, check, start sessions) now has to be done by the model, by Claude Code itself, or by the environment it runs in.

## How to use this file

1. **Quick path.** Open Claude Code at the root of your repo and paste the [installer prompt](#installer-prompt) from the end of this file. Claude looks at what you already have, asks you questions and proposes changes one at a time.
2. **By hand.** Go through the checklist below. Every item links to the matching section of the original.
3. You don't have to do everything at once. As the author puts it, a small setup you understand beats a complete one.

---

## Part 1. Steering: clean up your instructions

Original: [Remove unnecessary instructions](https://claude.dev/blog/rethinking-claude-code-best-practices/#remove-unnecessary-instructions)

### 1. Run `/doctor prompt-audit`

It checks your CLAUDE.md files and skills against the model you run it on and shows what that model no longer needs. It changes nothing until you say so. Run it again every time you switch models. `/context` shows how much space your CLAUDE.md files take.

### 2. Remove what CLAUDE.md doesn't need

| # | What to remove | Why (per the article) |
|---|---|---|
| 1 | Descriptions of your code, folder structure | Claude reads the code anyway, and the description goes stale |
| 2 | "Think hard", "be thorough" | That is what the effort level is for now |
| 3 | IMPORTANT / MUST in all caps | Claude applies those too widely. Keep the rule, write it as a normal sentence |
| 4 | Step-by-step instructions | Given the goal, Claude picks the steps. A real procedure (a release, say) fits better in a skill |
| 5 | Fixes for a mistake from months ago | Most likely a different model made it. Check whether it still happens |
| 6 | Anything a tool can check (formatting) | A linter or a hook does it every time |

**What to keep:** what Claude can't see from the code, such as the exact command to run your tests, or a service that still uses a legacy source without the code referencing it. Give every rule a reason: "use the auth helper in API routes, **because** it refreshes expired tokens". The reason also tells Claude where the helper is *not* needed.

### 3. Turn hard rules into mechanisms

A "never" or "always" in CLAUDE.md is still up to the model. If a rule must never be broken, make it a deny rule, a hook or a CI check. A prompt to start with (condensed from the article):

```text
Go through my CLAUDE.md files, rules, skills and subagents and list every hard rule:
lines with never, always, must, don't.
For each one, tell me whether it could be a deny rule, a hook or a CI check, or whether it
needs judgment and should stay as text. If a rule only applies to one skill or subagent,
say so, because a deny rule applies all the time. Keep one plain sentence per rule in
CLAUDE.md anyway, since auto mode and Project threads read it.
Just give me the list for now, don't change anything.
```

---

## Part 2. Approving: auto mode, deny rules, sandbox, cloud

### 4. Use auto mode and clean out old allow rules

Original: [Let auto mode approve commands](https://claude.dev/blog/rethinking-claude-code-best-practices/#let-auto-mode-approve-commands), [Remove your old allow rules](https://claude.dev/blog/rethinking-claude-code-best-practices/#remove-your-old-allow-rules)

- Auto mode became the default permission mode in August 2026. A separate classifier (a second model) checks everything except reading and editing files in your project. It lets safe things through (running tests, installing dependencies that are already in your lock file) and blocks a force push or `git reset --hard` you didn't ask for. After 3 blocks in a row, or 20 in total, it asks you.
- The current mode is shown under the prompt; Shift+Tab switches it. With `claude -p` you have to pass `--permission-mode auto` yourself.
- Your old "Yes, and don't ask again" answers were saved as allow rules. Check them with `/permissions` and in `.claude/settings.local.json`. Auto mode ignores broad ones like `Bash(*)`, but specific ones still skip the classifier: `Bash(git push *)` also matches `git push --force`.
- If you don't want to go through your allow rules, set `autoMode.classifyAllShell: true` in your own settings file, and every shell command goes to the classifier.
- Auto mode can push to your default branch. To keep that in your hands, add `Bash(git push *)` to `permissions.ask` in **your own** settings file. Not in the repo's file, or your cloud sessions will sit waiting for you.

### 5. Tell auto mode what you trust

Original: [Tell auto mode what you trust](https://claude.dev/blog/rethinking-claude-code-best-practices/#tell-auto-mode-what-you-trust), [Know the limits of auto mode](https://claude.dev/blog/rethinking-claude-code-best-practices/#know-the-limits-of-auto-mode)

This block goes in `~/.claude/settings.json` and applies to every project. Replace `acme` with your own:

```json
{
  "autoMode": {
    "environment": [
      "$defaults",
      "Source control: the acme org on GitHub and every repo under it"
    ],
    "allow": [
      "$defaults",
      "Deploying acme/web to staging is fine, it resets nightly"
    ],
    "soft_deny": [
      "$defaults",
      "Deploying acme/web to production needs an explicit request"
    ],
    "hard_deny": [
      "$defaults",
      "Never send our code to third-party review services"
    ]
  }
}
```

- `environment` lists the repos, buckets and domains you trust. `allow` is what's fine to do. `soft_deny` is blocked unless you explicitly ask. `hard_deny` is blocked even if you ask.
- **Keep `"$defaults"` in every list**, or your list replaces Anthropic's defaults.
- Helpers:
  - `/auto-mode-setup` writes a first draft (read it before you accept it);
  - `claude auto-mode critique` finds ambiguous and redundant rules;
  - `claude auto-mode defaults` prints the built-in rules;
  - `claude auto-mode config` prints the rules in effect right now.
- If something you consider safe got blocked: `/permissions` → Recently blocked → retry.
- **Limits.** In Anthropic's study (1,053 paid testers, one clearly dangerous command planted per session) people caught about 14% of the planted commands, auto mode blocked 89%. The risk is lower, not zero. Look at production infrastructure changes yourself. Auto mode doesn't make an untrusted repo or package any safer: it only judges what Claude wants to do.

### 6. Deny rules for what you can't undo

Original: [Set deny rules for what you can't undo](https://claude.dev/blog/rethinking-claude-code-best-practices/#set-deny-rules-for-what-you-cant-undo), [Decide what needs a rule](https://claude.dev/blog/rethinking-claude-code-best-practices/#decide-what-needs-a-rule)

The test for whether something needs a rule: **"if Claude gets this wrong once, can you take it back?"** Wrong code can be reverted. Discarded uncommitted changes, or a key that ended up in the transcript, can't. Deny rules are checked before the classifier: a call that matches one never reaches it.

The rules go in `.claude/settings.json` at the root of your repo, so your whole team gets them:

```json
{
  "permissions": {
    "deny": [
      "Read(/.env)",
      "Read(/.env.local)",
      "Bash(git * --hard*)",
      "Bash(git checkout -- *)",
      "Bash(git stash drop *)",
      "Bash(git clean *)",
      "Bash(git restore *)",
      "Bash(gh pr merge *)",
      "Bash(gh api *merge*)"
    ]
  }
}
```

Steps:
1. Find the files git ignores (that's where secrets usually live): `git ls-files --others --ignored --exclude-standard --directory`. Add a `Read(...)` rule for every one that holds a secret.
2. Add Bash rules for the irreversible commands in your project: publishing (`Bash(npm publish *)`), deploys, deleting data. Claude can help find them: ask it to go through your scripts, CI config and README, list those commands, propose a deny rule for each, and say which other ways of running them wouldn't match. Without running any of them, and without opening `.env`.
3. In **your own** `~/.claude/settings.json`, add `Read(~/.ssh/**)` and `Read(~/.aws/**)` so they apply in every project.
4. Check: start a new session and see the rules in `/permissions` before you commit the file.

Where deny rules don't help:
- A Bash rule only matches the text of the command. `Bash(git checkout -- *)` won't catch `git checkout .` or `sh -c '…'`.
- A Read rule covers `cat`, `head` and `sed` only when they name the file. `grep -r`, a script, `cat .env*` and `source .env` get past it.
- `Read(/.env)` only covers the file at the root. For every folder you need `Read(.env)`, and `.env.production` and the like need their own lines.
- Claude Code reads this file only from the folder you start it in. Start it from the repo root.
- `/rewind` undoes Claude's own edits, but not files changed by a shell command.
- An installed mod can approve calls too, and in some setups it even wins over a deny rule.

### 7. Sandbox

Original: [Run commands in a sandbox](https://claude.dev/blog/rethinking-claude-code-best-practices/#run-commands-in-a-sandbox), [Limit what a command can reach](https://claude.dev/blog/rethinking-claude-code-best-practices/#limit-what-a-command-can-reach)

Deny rules only see the command text. `npm test` looks harmless, but it runs your dependencies' code, which could read `.env` and send it somewhere. The sandbox handles this at the OS level: its limits apply to everything the command starts. Turn it on with `/sandbox`.

| # | A dependency tries to… | Without the sandbox | With the sandbox |
|---|---|---|---|
| 1 | open your `.env` | works | blocked by your deny rule |
| 2 | write outside your project | works | blocked (except a temp folder) |
| 3 | send data to a server | works | blocked unless the host is allowed |
| 4 | read your SSH keys | works | blocked by default |
| 5 | read tokens exported in your shell | works | still works until you add a rule |

Settings for `~/.claude/settings.json`:

```json
{
  "sandbox": {
    "enabled": true,
    "autoAllowBashIfSandboxed": false,
    "allowUnsandboxedCommands": false,
    "failIfUnavailable": true,
    "credentials": {
      "envVars": [{ "name": "YOUR_TOKEN_NAME", "mode": "deny" }]
    }
  }
}
```

- `autoAllowBashIfSandboxed: false` — commands still go through your rules and the classifier.
- `allowUnsandboxedCommands: false` — strict mode: Claude can't retry a command outside the sandbox.
- `failIfUnavailable: true` — Claude Code doesn't start if the sandbox can't.
- `credentials.envVars` — the variables listed are removed before a command runs.

**Try it for one session:** `claude --settings '{"sandbox": {"enabled": true, "allowUnsandboxedCommands": false}}'`, then ask Claude to run `touch ../hello.txt`. It should fail.

Before you turn it on:
1. On Linux and WSL2, install `bubblewrap` and `socat` first. Native Windows has no sandbox; skip this there.
2. Git over SSH stops working inside, because SSH keys are blocked. Push yourself, or use a token scoped to that one repo.
3. Add a `credentials.envVars` line for every token in your shell, and a Read rule for the file you export them from.
4. Run your tests and your build in a new session. If something fails because it can't read a secret anymore, ask Claude to set up fake values.

Caveats:
- The sandbox catches mistakes, but it **is not a security boundary**: malicious code can find a way around it. By default, commands inside can still read most of your machine.
- A cloned repo can ship its own `.claude/settings.json` that loosens or turns off the sandbox. Look at that file before you start Claude in a repo you cloned.
- Never put your test runner, or something broad like `"docker *"`, in `sandbox.excludedCommands`.
- Hosts you always need go in `sandbox.network.allowedDomains`. Set `sandbox.network.strictAllowlist: true` if you don't want the classifier to allow any others.
- Databases are awkward inside the sandbox; those tests are easier to run in the cloud.

### 8. Run long sessions in the cloud

Original: [Run long sessions in the cloud](https://claude.dev/blog/rethinking-claude-code-best-practices/#run-long-sessions-in-the-cloud), [Set up your environment](https://claude.dev/blog/rethinking-claude-code-best-practices/#set-up-your-environment), [Start a session](https://claude.dev/blog/rethinking-claude-code-best-practices/#start-a-session), [Limit what can leave the machine](https://claude.dev/blog/rethinking-claude-code-best-practices/#limit-what-can-leave-the-machine)

The sandbox only covers shell commands. Claude's file tools, MCP servers and hooks run outside it, on your machine. A cloud session runs on its own machine with a fresh copy of your repo and keeps going when you close your laptop. Your `.env`, SSH keys and GitHub token aren't there.

| # | Environment setting | What goes in it |
|---|---|---|
| 1 | Network access | None, Limited (default) or Full. Limited allows a built-in list of hosts when Allow package managers is checked, plus your Allowed domains |
| 2 | Setup script | Tools that aren't on the machine yet. Runs before Claude starts; the result is cached (if it finishes in about 5 minutes) |
| 3 | Environment variables | Config and test values. Claude can read them, so no real secrets |
| 4 | Network secrets | API keys. The key is added after the request leaves the machine, so Claude never sees it |

Steps:
1. At [claude.ai/code](https://claude.ai/code), connect GitHub and install the Claude GitHub App on your repo.
2. Use the first session only to set up the environment: have Claude install dependencies and run the tests as they are (no mocking, no skipping), then propose hosts, a setup script, test variables and network secrets.
3. Read what you approve, especially the hosts.
4. Re-run the tests in new sessions until the results match your laptop. Turn off connectors you don't need.

From the terminal: run `/remote-env` once, then `claude --cloud "Fix the failing test in src/auth/auth.test.ts"`. The session clones your current branch from GitHub, so push first.

What to limit:
- Give keys the smallest scope you can: Claude can use a key for anything it allows.
- Protect your default branch before the first real task. To GitHub, it's still you pushing.
- For private code, uncheck Allow package managers and list only the domains you need (your package registry included): anyone can upload to some hosts on the default list.

Caveats:
- Needs a Pro, Max, Ultra, Team or Enterprise plan. Doesn't work with an API key, through a cloud provider, with Zero Data Retention or with customer-managed encryption keys.
- Without the GitHub App, `claude --cloud` uploads your local repo instead, uncommitted changes to tracked files included.
- `~/.claude/settings.json` stays on your laptop, so a cloud session doesn't know what you told auto mode to trust. If Claude needs something outside the repo, say so in the prompt, e.g. "push this to acme/deploy".
- Deny rules and hooks come along only when the session has one repo, and they don't cover the built-in GitHub tools. Only branch rules really stop a merge.

---

## Part 3. Checking

### 9. Acceptance tests first

Original: [Add checks Claude has to pass](https://claude.dev/blog/rethinking-claude-code-best-practices/#add-checks-claude-has-to-pass), [Write the tests first](https://claude.dev/blog/rethinking-claude-code-best-practices/#write-the-tests-first)

The same prompt produces different solutions, and each one looks reasonable. In the article's example, one run moves auth to a new API but leaves the old one in, another moves only new logins, a third logs everyone out. So you need checks that pass or fail.

Before **any code changes**, have Claude write down what "done" means as acceptance tests. You review them: that's much shorter than the whole diff at the end. Do this locally, so you can review right away. Unit tests can all pass while the feature is broken, so prefer kinds that are harder to fool:

| # | Kind | What it does |
|---|---|---|
| 1 | End-to-end | Walks through a real user flow |
| 2 | Property | Generates lots of inputs to break something that must always hold |
| 3 | Differential | Sends the same input to the old and the new code and compares the output. Great for migrations |

In the prompt, say what could look fine and still be wrong, ask for a small set, ask which tests fail today and why, and have Claude stop for your review. Once you've committed the tests, add a deny rule `Edit(/tests/acceptance/**)` so Claude can't edit the tests to make them pass. There's no sandbox in the cloud, so `git diff` that folder against your commit before you merge anyway.

### 10. A `verify` skill: let Claude run your app

Original: [Let Claude run your app](https://claude.dev/blog/rethinking-claude-code-best-practices/#let-claude-run-your-app)

`/verify` works without any setup and creates the skill if there isn't one yet. You can also ask Claude to write `.claude/skills/verify/SKILL.md`. What it should contain:
- the exact commands to install, start and load test data;
- working from a fresh clone, without a screen and with test data only (so it works in the cloud too);
- for every change: go through the changed part, try something that should fail, show the output or a screenshot.

Have Claude follow the skill in a fresh clone and fix the steps that don't work. Keep in mind it's still an instruction, so Claude can skip it.

### 11. A Stop hook: checks that can't be skipped

Original: [Run your checks in a hook](https://claude.dev/blog/rethinking-claude-code-best-practices/#run-your-checks-in-a-hook)

A prompt guarantees nothing, and in a long session instructions can get lost after a compaction. A hook is a script Claude Code itself runs at a certain point. A `Stop` hook runs every time Claude wants to finish. Register it in the repo's `.claude/settings.json`:

```json
{
  "hooks": {
    "Stop": [{
      "hooks": [{
        "type": "command",
        "command": "bash",
        "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/on-stop.sh"]
      }]
    }]
  }
}
```

| # | Exit code | What happens |
|---|---|---|
| 1 | `0` | Checks passed, Claude may stop |
| 2 | `2` | Checks failed. Claude reads stderr and keeps working |
| 3 | `1` or anything else | Claude Code assumes the hook itself broke: you get an error notice and Claude just finishes |

Failing tests usually exit with `1`, so you have to **turn that into `exit 2` yourself**. The script from the end of the article runs checks only in a cloud session (hooks run outside the sandbox) and lets Claude stop after three failed tries:

```bash
#!/bin/bash
# .claude/hooks/on-stop.sh

# Only do this in a cloud session
[ "$CLAUDE_CODE_REMOTE" = "true" ] || exit 0
cd "$CLAUDE_PROJECT_DIR" || exit 2

# Your checks pass, so Claude can stop
if bash scripts/check.sh > /tmp/check.log 2>&1 < /dev/null; then
  rm -f /tmp/check.tries; exit 0
fi

# Still failing after three tries, so let Claude stop
echo try >> /tmp/check.tries
if [ "$(wc -l < /tmp/check.tries)" -gt 3 ]; then
  rm -f /tmp/check.tries
  echo '{"systemMessage": "scripts/check.sh is still failing after three tries"}'
  exit 0
fi

# Show Claude what failed, and send it back
echo "scripts/check.sh failed:" >&2
tail -n 80 /tmp/check.log | tail -c 8000 >&2
echo "If a check is wrong or you can't reach something, don't work around it. Say what's blocking you." >&2
echo "Checks failed"
exit 2
```

Steps:
1. Have Claude write `scripts/check.sh`: every check that must pass before a PR, including the acceptance tests. It must work on Ubuntu from a fresh clone, install dependencies and start services only when needed, end with a short list of what failed, and exit with an error if anything did. It runs at the end of every Claude turn, so keep it **fast**: move anything over a couple of minutes to CI.
2. Copy the hook and `on-stop.sh` into your repo and protect them with deny rules: `Edit(/.claude/hooks/**)`, `Edit(/.claude/settings*.json)`, `Edit(/scripts/check.sh)`.
3. Write the task in `prompt.txt`: what and why, what's out of scope, "done when `scripts/check.sh` passes", make small decisions yourself, commit as you go, if blocked push what you have and say what's blocking, open a PR with how it was tested, the risk and how to revert, leave the merge to a human.
4. Commit, push to a new branch, run `claude --cloud "$(cat prompt.txt)"`. Break a test on purpose the first time, to see the hook send Claude back.

Good to know:
- `/hooks` shows whether the hook was picked up. If it misbehaves, run `claude --debug` and read the log.
- Keep that last `echo`. If stdout is empty and stderr says "no such file" (your tests can print that too), Claude Code thinks the script itself is missing.
- A hook is cancelled after ten minutes, and then Claude can just stop. For slow checks, add a `timeout` in seconds next to `args`, or move them to CI.
- The hook lets Claude go after three failed tries, so failing code can still get through. Run your checks once more before you merge.
- A softer option without a hook is `/goal`: after every turn, a model checks whether the goal was reached.

### 12. The same CI on every PR, and protecting your checks

Original: [Run the same CI on every PR](https://claude.dev/blog/rethinking-claude-code-best-practices/#run-the-same-ci-on-every-pr), [Protect your checks](https://claude.dev/blog/rethinking-claude-code-best-practices/#protect-your-checks)

CI checks every PR the same way, no matter how the session that opened it was set up. According to the article, this is the most important part of the whole setup. Claude can edit tests too, so protect the files that decide what passes with CODEOWNERS:

```text
# .github/CODEOWNERS
/.github/            @your-org/your-team
/.claude/            @your-org/your-team
/scripts/check.sh    @your-org/your-team
/tests/acceptance/   @your-org/your-team
/package.json        @your-org/your-team
/tsconfig.json       @your-org/your-team
```

Steps:
1. Have Claude write a GitHub Actions workflow that runs `scripts/check.sh` plus the slow checks on every PR. No condition on the job, no deploy secrets. Then `.github/CODEOWNERS`, and the name of the job you should require.
2. Protect your default branch: require a PR, the CI job by name and a code owner review, **admins included**, since Claude pushes as you. If you work alone you can't approve your own PR; then skip the review, as long as a merge doesn't deploy by itself.
3. Check: open a PR with a failing test and make sure you really can't merge it.
4. Turn on auto-fix (⋯ menu in the Changes card, or `/autofix-pr` on the branch): Claude fixes failing checks and answers review comments itself. Don't use it in repos where a comment can start a deploy.

Good to know:
- CODEOWNERS only blocks a merge when your branch rules require code owner review.
- A skipped job counts as passed. Anyone with write access can set a status, so require the job by name and pin it to GitHub Actions.
- Also require an up-to-date branch, dismiss approvals on new commits and take yourself off the bypass list. Same for every other branch that deploys.
- Keep deploy keys in a GitHub environment only the default branch can use: CI runs as soon as Claude pushes and can see repo secrets.
- For private repos, branch rules, code owners and environments need a paid GitHub plan.

### 13. Claude reviews every PR first

Original: [Let Claude review every PR first](https://claude.dev/blog/rethinking-claude-code-best-practices/#let-claude-review-every-pr-first), [Tell the reviewer what matters](https://claude.dev/blog/rethinking-claude-code-best-practices/#tell-the-reviewer-what-matters), [Decide what you review](https://claude.dev/blog/rethinking-claude-code-best-practices/#decide-what-you-review), [Handle what comes back after the PR opens](https://claude.dev/blog/rethinking-claude-code-best-practices/#handle-what-comes-back-after-the-pr-opens)

CI only catches what you wrote a check for. The rest goes to a reviewer, and that should be a different Claude session, with fresh context.

| # | When | What happens | How to set it up |
|---|---|---|---|
| 1 | Before the PR | Claude runs the checks and the app, the diff gets a fresh review | `scripts/check.sh`, `verify`, `/code-review` |
| 2 | On the PR | Claude looks for bugs and comments on the lines | Code Review or the GitHub Action |
| 3 | Security | A separate review just for security | `/security-review` or the Action |
| 4 | Findings | Fixed, or closed with a reason | Auto-fix or `/ship`, plus a branch rule |
| 5 | Approval | Nobody, one person or two | Branch rules and code owners |

**`REVIEW.md`** is written by whoever owns the code, and it should be short. Example (template from the article):

```markdown
# Review instructions

Failure in this repo means [the worst thing a bug can cause here,
like "someone sees another user's data"]. That's always Important.

- A claim about behavior needs a file and a line as evidence.
- If a bug is part of a pattern, say so, so every case gets fixed.
- When [this part] changes, check [what broke there last time].
- Skip lockfiles, generated code, and anything CI already checks.
- Style and naming are a Nit. Report five of those at most.
```

Keep the last line. You'd ignore a nit; Claude goes and fixes it: another commit, another review, and around again. One of the authors' PRs went through more than fifty rounds of review and fixes overnight.

How many people review depends on the risk:

| # | Change | People who review it |
|---|---|---|
| 1 | Small: docs, copy | Nobody, once the automated review and security checks are green |
| 2 | Ordinary product change | One (can be whoever prompted it) |
| 3 | The riskiest | Two |

The author shouldn't pick the category, so list your risky paths in CODEOWNERS too. Treat a PR as three jobs: **a fresh agent finds** the problems, **the PR's agent fixes** them, **your branch rules decide** the merge. The agent that wrote the code shouldn't review or approve its own work.

Steps:
1. Start with a reviewer on one repo: `/install-github-app` → the review workflow. Your token is saved as a repo secret. On Team or Enterprise an Owner can turn on Code Review instead, billed to usage credits, so set a spend limit first.
2. Merge your `REVIEW.md` and add it to CODEOWNERS. A Claude review doesn't block a merge by itself, so also require every conversation to be resolved.
3. For a bigger change, get a review before the PR even opens: a subagent reviews the diff against `REVIEW.md`, a second one checks those findings against the code, the ones that hold up get fixed, the rest are listed in the PR. One round is enough. This uses more of your plan; not worth it for small changes.
4. Every few weeks (locally, since `gh pr` doesn't work in the cloud), have Claude go through the review comments and reverts on your last 50 merged PRs and turn repeat bugs into tests, lint rules or `REVIEW.md` lines.

Good to know:
- Locally, `/ship` opens the PR, runs `/code-review` and works on whatever comes back: failing checks, conflicts, comments. It runs in your session, so your laptop has to stay awake and you on that branch. If the PR is already open, `/steward` does just the watching. `/ship` also commits pending changes (except in a public repo) and runs tests as you, so check `git status` first.
- For a whole team there's Claude Ship (Team and Enterprise): Code Review plus PR Steward (beta, designed not to approve or merge) plus Claude Approvals (beta). Billed on tokens, so set a spend limit. Start Approvals in observe mode, put its policy file in CODEOWNERS, and have a rule in it that names Code Review.
- Only Code Review and `/code-review` read `REVIEW.md` on their own, and they read the merged version, so a PR can't change its own rules. The GitHub Action doesn't read it.
- Claude can resolve conversations as you. Read the ones closed without a fix.

---

## Part 4. Orchestrating

### 14. One session starts the others

Original: [Let one session start the others](https://claude.dev/blog/rethinking-claude-code-best-practices/#let-one-session-start-the-others), [Check what a thread gets from your repo](https://claude.dev/blog/rethinking-claude-code-best-practices/#check-what-a-thread-gets-from-your-repo), [Start a session from a schedule or an event](https://claude.dev/blog/rethinking-claude-code-best-practices/#start-a-session-from-a-schedule-or-an-event)

A main coordinator session ([Claude Code Projects](https://code.claude.com/docs/en/claude-projects), beta) splits the work and starts a thread per task. By default threads run in the cloud, each on its own machine; they report back and keep watching their own PRs. You talk to one session instead of eight, and you no longer think about compacting or clearing context. Without Projects, run `claude --cloud` once per task.

You write down how work gets done once, in the project instructions. After that a prompt is just what needs to happen and what Claude can't know from the code.

**What a thread gets from your repo:**

| # | | Your machine | Cloud session, one repo | Project thread in the cloud |
|---|---|---|---|---|
| 1 | CLAUDE.md at the root | yes | yes | yes |
| 2 | Auto mode | by default | usually, check the dropdown | by default |
| 3 | Deny rules and hooks in your repo | yes | yes | **no** |
| 4 | Skills in your repo | yes | yes | usually |
| 5 | CI on the PR | yes | yes | yes |

**Project threads don't read the repo's `.claude/settings.json`**, so deny rules and hooks don't apply there. CI and review have to catch the rest. Every thread gets the project instructions, but those are still a prompt, not enforcement.

Steps:
1. Threads start from your default branch, so merge `scripts/check.sh` and the `verify` skill first.
2. Pick the cloud environment in Project settings. Deny rules don't count here, so only give it the secrets and hosts every thread can use. Auto-fix is already on, so skip repos where a comment can start a deploy.
3. Project instructions (General): what the project covers; "done when `scripts/check.sh` passes and you've followed `verify`, include the output"; which tests and files are off limits; when blocked, stop and say so instead of working around it; ask before anything that leaves the repo (deploys, messages); open a PR when done.
4. To stay in control, have Claude propose the threads and wait for your go-ahead. At most three at a time, never two touching the same files. Send back any thread that reports without the output of its check.

Good to know:
- By default threads run on Opus and can burn through your plan quickly. The main session and the threads can use different models.
- The three-thread limit is just a request in the prompt; there's no setting for it.
- Cloud threads can use every connector on your account.
- To have your own rules and hooks apply, run a thread on your own computer.
- `/schedule` starts sessions from a schedule or an event (research preview). From Slack, there's Claude Tag (Team and Enterprise).

---

## The bottom line: who does what now

Original: [Give Claude a bigger task](https://claude.dev/blog/rethinking-claude-code-best-practices/#give-claude-a-bigger-task)

| # | What we used to do | What does it now |
|---|---|---|
| 1 | Steering | The model |
| 2 | Approving | Auto mode |
| 3 | Saying no | Deny rules and the environment |
| 4 | Checking | Tests, hooks, CI and a fresh reviewer |
| 5 | Starting sessions | You, or a main session |

The author's advice: give Claude big tasks and let it run. Set up checks and CI so nothing merges until they pass, and the environment so Claude can only reach what the task needs. Then watch where sessions still get stuck or need you: that's the next thing to hand over.

---

## Installer prompt

A condensed version of the "Set up this repo for long-running sessions" prompt from the end of the article. The full original is in [the article's last section](https://claude.dev/blog/rethinking-claude-code-best-practices/#give-claude-a-bigger-task). Run it **locally, from the root of your repo**, and stick around: Claude will ask you questions.

```text
Help me set up this repo for long-running autonomous Claude Code sessions: I want to hand a big
task to a cloud session, leave it running, and trust the PR that comes back.
Sources: the checklist at
https://raw.githubusercontent.com/mad0ps/n0madd3v0ps-neuro-stack/main/guides/claude-code-long-sessions.md
and the article https://claude.dev/blog/rethinking-claude-code-best-practices.md
Claude Code changes fast: check every setting against my version and the Claude Code docs.
If they disagree with the checklist, go with the docs and tell me.

How to work:
1. Look first, change nothing: my Claude Code version, CLAUDE.md files, rules, skills, hooks,
   .claude/settings.json, how tests and CI run, CODEOWNERS, the rules on my default branch
   (gh, read-only). Leave ~/.claude.json and my .env files closed. For ~/.claude/settings.json
   and .claude/settings.local.json, only list the keys and count the rules with jq.
2. Give me one short table for checklist items 1-14: what I have, what's missing, what doesn't
   apply. Name the three riskiest gaps and why.
3. Ask what you can't find, one question at a time, with your best guess: which plan I'm on,
   what can't be undone here, which paths are risky, who reviews, whether a merge or a comment
   can start a deploy, which task I want to hand over first and what done means for it.
4. Propose what to fix and what to skip. A small setup I understand beats a complete one.
5. Fix things on a new branch, riskiest first, after checking I have no uncommitted changes.
   For each change: two sentences on what it protects me from, the diff, and a commit only
   after I say yes. Add the deny rules last, in one edit: they apply right away and will
   block your own edits.
6. Don't push, and don't touch GitHub settings or my personal settings files: give me the
   snippet or the steps. If something is blocked, tell me what to do; don't work around it.
7. Show me it works in a fresh clone in a temp folder: run on-stop.sh with
   CLAUDE_CODE_REMOTE=true and CLAUDE_PROJECT_DIR set to that clone, once as is and once with
   a test you broke on purpose. Show the output and exit codes (I expect 0, then 2), then
   remove /tmp/check.tries. Fake secrets only; nothing that publishes, pushes or deploys.
   If I'm not on Ubuntu, give me a prompt to test this in a cloud session instead.
8. End with: the commands I should run myself (/doctor prompt-audit, /permissions,
   /auto-mode-setup, /install-github-app), what to set in GitHub and on claude.ai, values for
   my cloud environment, a prompt.txt for my first task, and what you couldn't check.
```

---

## Links

1. The article: https://claude.dev/blog/rethinking-claude-code-best-practices/ (markdown: https://claude.dev/blog/rethinking-claude-code-best-practices.md)
2. The author's talk on the same topic: https://youtu.be/vlfCjWuv4es
3. Best practices in the docs: https://code.claude.com/docs/en/best-practices
4. Auto mode configuration: https://code.claude.com/docs/en/auto-mode-config
5. How the auto mode classifier works: https://www.anthropic.com/engineering/claude-code-auto-mode
6. Permissions and rule syntax: https://code.claude.com/docs/en/permissions
7. Sandbox: https://code.claude.com/docs/en/sandboxing, setup: https://code.claude.com/docs/en/sandbox-setup
8. Cloud environments: https://code.claude.com/docs/en/cloud-environments
9. Hooks: https://code.claude.com/docs/en/hooks, guide: https://code.claude.com/docs/en/hooks-guide
10. `/goal`: https://code.claude.com/docs/en/goal
11. The verify skill: https://code.claude.com/docs/en/skills#run-and-verify-your-app
12. Code Review: https://code.claude.com/docs/en/code-review, customizing: https://code.claude.com/docs/en/code-review-customize
13. Claude Ship: https://code.claude.com/docs/en/claude-ship
14. Projects: https://code.claude.com/docs/en/claude-projects
15. How the Claude Code team thinks about verification: https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/
