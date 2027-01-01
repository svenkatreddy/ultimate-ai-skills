# Releasing ultimate-ai-skills

Core releases go to npm through trusted publishing. No token
lives in this repo after the one-time bootstrap.

## Versioning

- Minor bump for new skills.
- Patch bump only for security or bug fixes.
- The git tag must match the package version. The publish
  workflow checks this and stops if they differ.

## One-time bootstrap

npm cannot hold a trusted publisher for a package that does
not exist yet, so the first release needs a placeholder.

1. Create a granular npm token that can stage publish, and
   save it as the repo secret NPM_TOKEN. Never paste the
   token into chat, a file, or a commit.
2. Run the Bootstrap package workflow by hand. It stages
   ultimate-ai-skills@0.0.0, a placeholder that claims the
   name.
3. Approve the staged placeholder on npm, in Safari, with
   the security key.
4. In the package settings on npm, add a trusted publisher:
   GitHub Actions, user svenkatreddy, repository
   ultimate-ai-skills, workflow publish.yml, environment
   empty, direct publish ticked. A new trusted publisher
   defaults to stage-only and cannot be edited later, so
   tick direct publish while creating it.
5. Tag the release, for example v1.0.0, and publish the
   GitHub release. The publish workflow syncs the video
   skills, runs the smoke test, and publishes with
   provenance.
6. Check npm shows the new version as latest, and that a
   plain install gets all 71 skills.
7. Delete bootstrap.yml, the NPM_TOKEN secret, and the
   token itself.

## Every release after that

1. Bump the version, update CHANGELOG.md, run npm test.
2. Merge to main after review comments are fixed and the
   unresolved count is checked again.
3. Tag vX.Y.Z and publish the GitHub release.
4. Verify latest on npm and a plain install. A green
   workflow is not proof the package is live.

## Brand packs

Brand packs pin this package exact and sync it in at test
and release time. They never copy core skills into their
repo. When core publishes a new minor, each brand pack
reviews the bump, updates its pin, and releases its own
minor. A core patch for a security or bug fix flows down
the same way, as a brand patch.
