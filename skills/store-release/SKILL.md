---
name: store-release
description: Release an Expo app to TestFlight and Google Play internal testing in one run - version, changelog, both builds, both uploads, team message. Use for a store release or a TestFlight and Android build together. Not for dev or preview builds.
disable-model-invocation: true
---

# Store release

Ship one production version to **TestFlight** (iOS) and **Google Play internal testing** (Android) with Expo EAS. This skill does not release the app to the public: a person does that in App Store Connect and Play Console.

## Project settings

Check these once and write them in the project's `AGENTS.md` or `CLAUDE.md`:

| Setting | Default |
| --- | --- |
| Build and submit profile in `eas.json` | `production` |
| Play track in the submit profile | `internal` |
| Release commit message | `chore: release X.Y.Z` |
| Team channel for the changelog | none: show the text, do not send |

Before the first run, check that:

- `eas whoami` shows the right account, and store access is set up for both platforms.
- `autoIncrement` is on in the production build profile. It raises the iOS build number and the Android version code.
- the app version comes from `package.json` or `app.json`. If `app.config.js` sets it in another way, stop and ask.

`autoIncrement` does not raise the version that people see. Apple rejects an upload if this version is not higher than the approved one (`ITMS-90186`, `ITMS-90062`). Step 1 takes care of it.

## 1. Prepare

From the app folder:

```bash
node <path to this skill>/scripts/prepare-release.mjs
```

It changes nothing and prints JSON.

- `userFacingCommits` is empty: stop. There is nothing new to ship.
- `alreadyBumped` is true: this version was prepared before. Keep it and skip step 3.
- No earlier release was found: ask for the tag or commit of the last release and pass it with `--since`.
- For a bigger release, add `--bump minor` or `--bump major`, only if the user asks.

## 2. Changelog

Write it from `userFacingCommits` only. One bullet for each change that a user can see, a few simple words, no technical terms. Skip a commit if a user cannot see its effect.

```
1.4.2 (iOS 31 / Android 35)

- Tap an episode to open it
- Wishlist is now called Saved
```

The build numbers come later, in step 5.

**Stop here.** Show the version and the changelog, and ask for a yes before you build.

## 3. Save the version

```bash
node <path to this skill>/scripts/prepare-release.mjs --apply
```

Use the same `--bump` and `--since` as in step 1. Commit only the files in `changedFiles`, with the message `chore: release X.Y.Z`. Do not push. The commit must exist before the builds, so each build points to the right code.

## 4. Build and upload

Start both builds:

```bash
eas build --profile production --platform ios --non-interactive --no-wait --json --message "X.Y.Z: short summary"
eas build --profile production --platform android --non-interactive --no-wait --json --message "X.Y.Z: short summary"
```

Check each one with `eas build:view <build-id> --json` every few minutes, until its status is `FINISHED`, `ERRORED` or `CANCELED`. If a build fails, give the build link and the error, and stop. Do not start it again without asking.

When a build is finished, upload that exact build:

```bash
eas submit --platform ios --profile production --id <ios-build-id> --non-interactive --wait
eas submit --platform android --profile production --id <android-build-id> --non-interactive --wait
```

Use the build id, not `--latest`: someone else may have started a newer build. If the store refuses access, report it and stop. Do not say that a build is uploaded until the upload is finished.

## 5. Report

1. Version, build numbers and links for both platforms. Say that Apple still needs time to process the build.
2. The final changelog with real build numbers, in a block that is easy to copy.
3. What failed or was skipped.

If the project settings name a team channel and a chat tool is connected, show the message and send it after a yes.

## If one platform fails

Keep the version. Fix the problem, and build and upload only that platform. If the fix needs a code change, start again from step 1: both platforms get a new version.
