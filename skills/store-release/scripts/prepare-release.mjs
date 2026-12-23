#!/usr/bin/env node
// Prepare a store release: find the next version and the commits to announce.
//
//   node prepare-release.mjs                 print a JSON report, change nothing
//   node prepare-release.mjs --apply         write the next version
//   node prepare-release.mjs --bump minor    patch (default), minor or major
//   node prepare-release.mjs --since <ref>   compare with this tag or commit
//
// Run it from the app folder. The last release is the newest "chore: release X.Y.Z" commit.

import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, writeFileSync } from "node:fs";

const args = process.argv.slice(2);
const option = (name) => {
  const i = args.indexOf(name);
  return i === -1 ? undefined : args[i + 1];
};
const fail = (message) => {
  console.error(message);
  process.exit(1);
};
const git = (...a) => execFileSync("git", a, { encoding: "utf8" }).trim();
const readJson = (file) => JSON.parse(readFileSync(file, "utf8"));
const writeJson = (file, data) => writeFileSync(file, JSON.stringify(data, null, 2) + "\n");

const RELEASE = /^chore: release (\d+\.\d+\.\d+)$/;
const INTERNAL = /^(chore|docs|test|ci|build|refactor|style)(\(.+\))?!?:|^Merge /;

if (!existsSync("package.json")) fail("No package.json here. Run this from the app folder.");
if (git("status", "--porcelain")) fail("The working tree is not clean. Commit or stash your changes first.");

const current = readJson("package.json").version;
if (!/^\d+\.\d+\.\d+$/.test(current ?? "")) fail(`Version "${current}" in package.json is not X.Y.Z.`);

const log = git("log", "--format=%h%x09%s").split("\n").map((line) => {
  const [hash, ...subject] = line.split("\t");
  return { hash, subject: subject.join("\t") };
});

// If HEAD is a release commit, that release was prepared but maybe not built. Reuse its version.
const alreadyBumped = RELEASE.test(log[0].subject);
const since = option("--since") ?? log.slice(alreadyBumped ? 1 : 0).find((c) => RELEASE.test(c.subject))?.hash;
if (!since) fail("No earlier release commit found. Pass --since <tag or commit of the last release>.");

const bump = option("--bump") ?? "patch";
const [major, minor, patch] = current.split(".").map(Number);
const next = {
  patch: `${major}.${minor}.${patch + 1}`,
  minor: `${major}.${minor + 1}.0`,
  major: `${major + 1}.0.0`,
}[bump];
if (!next) fail("--bump must be patch, minor or major.");
const nextVersion = alreadyBumped ? current : next;

const commits = git("log", "--format=%s", `${since}..HEAD`).split("\n").filter(Boolean);
const report = {
  currentVersion: current,
  nextVersion,
  alreadyBumped,
  since,
  userFacingCommits: commits.filter((s) => !INTERNAL.test(s)),
  skippedCommits: commits.filter((s) => INTERNAL.test(s)),
  changedFiles: [],
};

if (args.includes("--apply") && !alreadyBumped) {
  const save = (file, edit) => {
    if (!existsSync(file)) return;
    const data = readJson(file);
    if (edit(data) === false) return;
    writeJson(file, data);
    report.changedFiles.push(file);
  };
  save("package.json", (d) => { d.version = nextVersion; });
  save("package-lock.json", (d) => {
    d.version = nextVersion;
    if (d.packages?.[""]) d.packages[""].version = nextVersion;
  });
  save("app.json", (d) => {
    if (!d.expo?.version) return false;
    d.expo.version = nextVersion;
  });
}
console.log(JSON.stringify(report, null, 2));
