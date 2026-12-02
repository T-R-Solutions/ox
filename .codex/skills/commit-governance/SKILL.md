---
name: commit-governance
description: Classify and organize explicitly authorized Git commits, distinguish issue labels from version tags, and verify the scope, validation and publication of Git operations.
---

# Commit Governance

Apply this method to an explicitly requested Git operation. Read the applicable
repository policy for authorization, commit conventions, validation gates, tag
naming and publication requirements. A request to implement, test or document a
change does not itself authorize a commit or publication.

## Establish the operation and scope

1. Establish the actual Git root with `git rev-parse --show-toplevel`; identify
   nested repositories and submodules rather than assuming a directory is a root.
2. Determine whether the request concerns commit classification, commit creation,
   issue/PR labels, a local version tag, or publication. A commit type, a hosting
   label and a Git tag have different purposes. Resolve ambiguous “tags” from
   context before requesting a release version.
3. Identify the authorized paths and revisions, including access exclusions, and
   inspect only that permitted scope. Use explicit pathspecs for status and diffs;
   do not enumerate a forbidden area to filter it afterward. Preserve unrelated
   staged, unstaged and untracked work.
4. Classify candidate changes as authorized, unrelated, generated, sensitive,
   conflicting or uncertain. Already-staged content is not automatically within
   the request. Stop the dependent operation for unresolved conflicts, secrets,
   unsafe artifacts or an uncertain scope.

## Classify and group commits

Follow the repository's convention. When Conventional Commits is selected, use
`<type>(<optional-scope>): <description>` with a concise description of the
change. Common types are `fix`, `feat`, `docs`, `style`, `refactor`, `test`,
`perf`, `build`, `ci`, `chore` and `revert`; their permitted vocabulary and
subject language come from project policy. Use a breaking-change marker or
footer when required, with the incompatibility and migration explained.

Group changes by coherent purpose and review dependencies. One atomic feature
may span interface, core, tests and documentation; separate unrelated concerns.
Do not invent a scope merely to fill an optional field.

Hosting labels classify issues and pull requests. Inspect the target's actual
labels before an authorized remote change; a semantic correspondence such as
`fix` to `bug` does not prove that a label exists. Do not change hosting settings
as a side effect of local commit work.

## Prepare, validate and commit

1. Resolve the project's required pre-commit validation choice and gates before
   staging. Reuse an explicit answer that still applies to this request. Missing
   consent is not inferred from a timeout, default or untrusted file.
2. Execute only authorized checks and record commands, scope, exit codes and gaps.
   Read the maintained recipe rather than copying it into this skill. A skipped
   or interrupted check is not a successful check.
3. Determine what was actually validated: working-tree bytes, index bytes or the
   proposed committed tree. A successful working-tree run does not establish
   validity of a partial commit whose staged bytes or dependencies differ. Use
   an isolated proposed tree only when needed and authorized, otherwise state the
   remaining verification gap. Preserve acceptance states and existing evidence.
4. Stage explicit authorized paths with `git add -- <paths>` and inspect the
   resulting staged diff within the permitted scope. Preserve unrelated staged
   content; do not silently include it in the commit.
5. Establish which index entries the chosen commit operation will include.
   `git commit` without path selection includes the whole index; a scoped diff
   does not prove that index contains only authorized changes. With unrelated
   staged entries, use a reviewed operation that excludes them and preserves the
   index, checking the exact bytes it will commit. If that cannot be established
   within permitted access, stop the commit and report the limit without
   unstaging or including unrelated content.
6. Create the authorized commit with the selected subject. Do not bypass hooks
   or rewrite history to overcome a failure. Capture its hash, subject and actual
   path list, then compare them against the intended scope and report residual
   work. Use scoped inspection when broader Git output could expose excluded
   paths; state any limit on the verification claim.

## Version tags and publication

Confirm the exact tag name, target revision and project release rules. Inspect
existing permitted local tags and remote tags only when relevant and authorized;
never move or overwrite an existing tag without explicit authority. Verify the
required checks for that target revision before asserting release readiness.

Use the project-selected tag type and message. For an annotated tag, inspect
its object type, target and message after creation; claim signing only after
checking the signature. A local tag does not publish a release.

Push only explicitly authorized commits or exact tag refs to the intended
remote. Broad flags such as `--tags` or `--follow-tags` can publish additional
refs and require matching scope. Creating a hosting release, publishing a tag
and pushing commits remain separate operations. Destructive history operations
require their own explicit authorization.

## Report

Return the verified root, permitted scope, validation actually performed,
commit hashes and subjects, tags with target/type/publication status, and any
remaining changes or blockers. Preserve the consumer project's record and
evidence model; a commit-only request does not require inventing a specification.
