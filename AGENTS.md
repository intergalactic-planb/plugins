# Repository instructions

The `quotalogic` plugin for Claude, Codex and ChatGPT: skills in `skills/`, the server connection in `.mcp.json`, install guides in `docs/connect/`. The server and the rules for writing skills live in the `hugin` repository (locally `../../../hugin`, see its `AGENTS.md`, section "Agent skills").

## Staging releases and manual promotion

Develop all shared skills and references in `intergalactic-planb/plugins` (local checkout `hugin-plugins/staging/plugins`), including changes required by Hugin. Additions, edits, renames and deletions under `skills/` go to staging first. Test them with Hugin there. Each staging version has its own release.

Run the `promote` script in `package.json` from the IDE or with `npm run promote` to use the latest published staging release. When the team chooses a specific published tag, pass it with `npm run promote -- <staging-tag>`. The script opens a release PR in each product repository with the tagged skills and references. Review and merge each PR to publish that product's release. Both product manifests use the selected published staging version. Products may stay on an older release until their promotion PRs merge. Brand settings, locales, MCP endpoints and packaging stay in their respective repositories.

The command needs npm, Python 3.9+, Git with a commit identity, and GitHub CLI signed in with read access to staging and branch/PR write access to both products. Install the product release workflows before the first promotion. A push to staging main releases the version in the manifests. For example, to promote the reviewed staging release:

```sh
npm run promote -- v0.5.79
```

The command uses temporary clones, records the staging tag and commit in each PR, and prints the PR URLs. Retry the same command after a partial run to resume it. If the release changes a product's MCP endpoint, include that product's `.mcp.json` and setup guide edits in its release PR before merging. Rebuild the Alice archives for a Quotcat endpoint change. If a product release job fails after merge, rerun it in that product's Actions.

Among the two product repositories, only `quotcatapp/plugins` ships Yandex and Alice content. Its release PR rebuilds its own archives. Keep integration-specific files outside the shared skills tree.

## Every change bumps the version

Any change to this repository, however small (a skill, a reference, `.mcp.json`, a manifest, the README, a guide in `docs/`), bumps the plugin version in the same change. Installed plugins update only when the version changes, so a change without a bump never reaches users.

1. Raise the patch number (`0.5.29` → `0.5.30`) unless the owner asks for another.
2. Set the same value in both manifests:
   - `.claude-plugin/plugin.json`
   - `.codex-plugin/plugin.json`
3. Check that the two match:

   ```bash
   grep -h '"version"' .claude-plugin/plugin.json .codex-plugin/plugin.json
   ```

   Both lines must be identical. Use only these manifests as version sources.

## Install guides in two languages

`docs/connect/` holds the guides for customers in English and Russian, in the `en` and `ru` folders, with the same files and the same sections in the same order. Guides are for customers: short steps, no reasoning, no notes about what was or was not tested. Customers install only from this GitHub repository; the guides offer no other way.

- A change to a guide in one language is made in the other in the same change: same steps, commands, warnings, tables and links. Never leave one language ahead of the others.
- A new guide is added in both folders, and listed in the table in `README.md` and in the language line at the top of each guide.
- Commands, file names, menu names of the apps and code blocks stay the same in all languages; only the prose is translated.
- Keep links between guides working: a link to a heading uses that heading's anchor in the same language.

## Alice archives

After bumping the version or changing a skill, run `python3 scripts/build-alice-archives.py` and commit the resulting changes to `yandex/` and the two Alice guides. The script creates the standalone skills ZIP and the Yandex Cloud plugin ZIP from `skills/` and updates the download links. The pull request workflow rebuilds both ZIPs and checks for differences.

## Naming

The product is called Quotalogic everywhere in this repository. Never mention Quotcat (as a name, a server name like `quotcat`, or a note that the two are the same) in customer-facing content. The promotion script uses the destination repository slug and validates shared skills. Where a guide needs the name of a connection the user added by hand, use a placeholder (`<name>`) and tell the user where to read it (`codex mcp list`). Check before you finish:

```bash
grep -rni quotcat --exclude-dir=.git --exclude=AGENTS.md --exclude=promote-skills.py .
```

The command must print nothing.

## Language

Everything outside `docs/connect/` is English only: skills, references, manifests, `.mcp.json`, README. Not one Russian word (examples, trigger phrases, sample replies). Before you finish, scan for Cyrillic outside `docs/connect/`:

```bash
git ls-files -co --exclude-standard | grep -v '^docs/connect/' | xargs perl -CSD -ne 'print "$ARGV:$.\n" if /\p{Cyrillic}/; close ARGV if eof'
```

The command must print nothing.

## Before you finish

1. Version bumped and identical in both manifests.
2. If a guide changed, make the same change in `en` and `ru`.
3. No Cyrillic outside `docs/connect/`.
4. Check product naming as described above.
5. `claude plugin validate .` passes (warnings about author and icon are known).
6. If `../../../hugin` is cloned: run `bun test` there; it checks that every tool named in the skills exists on the server.
