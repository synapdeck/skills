# Synapdeck skills

Agent skills for [Synapdeck](https://synapdeck.com), the collaborative
spaced-repetition flashcard platform, plus a connection to Synapdeck's hosted
MCP server.

This repository is the source of truth for every distribution channel. It is
also a plugin marketplace for Claude, Codex, and ChatGPT workspaces. Each
plugin bundles the same skills and hosted MCP connector.

## Install

**Claude (claude.ai, Desktop, Cowork — paid plans)**
Customize → Plugins → Add from a repository → `synapdeck/skills`

**Claude Code**

```bash
/plugin marketplace add synapdeck/skills
/plugin install synapdeck@synapdeck
```

**Codex CLI**

```bash
codex plugin marketplace add synapdeck/skills
codex plugin add synapdeck@synapdeck
```

For a local checkout, pass its absolute path in the first command. Start a
new Codex session, connect your invited Synapdeck account when prompted, and
try “Show me how my decks are organized.”

**ChatGPT workspaces**

A workspace admin can open **Admin → Plugins → Add → Import marketplace**,
enter `https://github.com/synapdeck/skills`, and leave **Path** empty.
Select **Synapdeck** in the import results and enable access for the intended
members. Members install it from their workspace’s Plugins tab and connect
their own invited Synapdeck account. A workspace import can run before a
public directory release. Check the imported plugin for a **Desktop only**
label to see where members can use it.
[OpenAI’s GitHub import guide](https://learn.chatgpt.com/docs/enterprise/plugin-management)

**OpenCode, Cursor, and other `npx skills` clients (skills only)**

```bash
npx skills add https://synapdeck.com
```

**Any MCP client, skills aside**
Connect to `https://app.synapdeck.com/api/mcp` (Streamable HTTP, OAuth 2.1).
Authorization metadata is published at
`https://app.synapdeck.com/.well-known/oauth-protected-resource/api/mcp`.

## Layout

```
.claude-plugin/
  marketplace.json   # this repo as a Claude marketplace; the plugin source is "./"
  plugin.json        # the plugin itself: metadata + the Synapdeck MCP server
.agents/plugins/marketplace.json  # ChatGPT workspace and Codex marketplace
plugin.json          # portable plugin, directory listing, and public review cases
mcp.json             # hosted server for repo installs
assets/synapdeck.png # directory and composer icon
shared/
  <topic>.md         # reference material written once; copied into the skills that declare it
  server-instructions.md  # header of instructions.md
skills/
  <skill-name>/
    SKILL.md         # frontmatter name must equal the directory name
    references/<topic>.md  # GENERATED copy of shared/<topic>.md — do not edit
instructions.md      # GENERATED: the MCP server instructions /api/mcp sends on connect
scripts/
  generate.ts        # bun run generate
  validate-skills.ts # bun run validate
```

Because the marketplace entry and the plugin manifest both live at the
repository root, `skills/` is scanned directly — there is no per-plugin
subdirectory.

## Authoring a skill

Add `skills/<skill-name>/SKILL.md`. The directory name **is** the skill name:
1–64 characters, lowercase alphanumeric and hyphens, no leading, trailing, or
consecutive hyphens. Start the file with YAML frontmatter (`---` on line 1)
carrying `name` (equal to the directory name) and `description` (1–1024
characters, describing when an agent should load the skill).

Supporting files go in subdirectories beside `SKILL.md`; relative links in the
body must resolve to files that ship with the skill.

Every skill sets `metadata.synapdeck-kind`: `task` for a workflow the user asks
for ("design a deck"), `reference` for material an agent looks things up in
("how does cloze syntax work"). `instructions.md` lists every skill, task skills
first, so MCP clients learn about them on connect.

No host supports one skill depending on another, and some install skills one at
a time, so a skill can't link to another skill's files. Material more than one
skill needs lives once in `shared/<topic>.md`. A skill that needs it lists the
topic in `metadata.synapdeck-shared` (space-separated), links to
`references/<topic>.md`, and runs `bun run generate`, which writes the copy.
Commit the copies: the Claude plugin installs straight from this repository.
`bun run validate` fails when a copy or `instructions.md` is out of date.

A skill may name another skill in backticks as a hint ("for the full syntax,
see `synapdeck-card-syntax`"); validation checks the name exists.

Validate before pushing:

```bash
bun install
bun run generate
bun run validate
bun test
```

Neither Claude manifest sets a `version`. A pinned version would mean users only
receive updates when that string changes — leaving it unset is what makes
pushing to the default branch the release for Claude clients.

## Prepare the ChatGPT review ZIP

From this repository, run the following with a new output filename:

```bash
python3 scripts/package-chatgpt.py ../synapdeck-chatgpt.zip
```

The ZIP contains the portable manifests, skills, icon, and license. The
packager adds the public importer’s explicit OAuth endpoints to
`mcp.json`. Repo installs discover OAuth from the hosted server. Increment
`plugin.json`’s version when releasing changed OpenAI plugin contents.

The public review cases live in `plugin.json`. Before submission, refresh
the invite-only wording and membership requirement for launch. Reconcile
`publication.countries` with the monorepo’s `COUNTRY_CODES` minus
`restrictedJurisdictions.json` country entries. Subdivision restrictions
continue to apply on Synapdeck.

Use an invited test account with a **Review Botany** deck containing a
**Leaves** subdeck. Start without a **Review Field Notes** deck. Record
the installed plugin finding **Review Botany**, displaying **Leaves**,
previewing the proposed plant-name/habitat flashcards, and explaining the
calendar limitation. Show the actual results and keep sign-in details off
screen. Verify playback from a signed-out browser, then set
`review.demo_recording_url` under `extensions.com.openai` and rebuild.
Use the secure portal fields for reviewer access and run the five positive
and three negative cases on the connected draft. See the
[OpenAI submission guide](https://developers.openai.com/plugins/deploy/submission).

## License

[Apache-2.0](LICENSE). Section 6 reserves the Synapdeck trademarks: a fork may
modify these skills, but may not identify itself by the Synapdeck name.

## Consumers

Pushing here releases to Claude clients immediately. Codex and ChatGPT workspace
marketplaces receive updates when their sources refresh. The discovery feeds are
built by the Synapdeck monorepo from a pinned revision of this repository:
`https://synapdeck.com/.well-known/agent-skills/` (per the Cloudflare
agent-skills-discovery RFC) and the `npx skills` marketplace listing. A skill
change that depends on unreleased server behavior should stay on a pull
request until that server change has deployed.
