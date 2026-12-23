# PM skills for Claude and Cursor

Skills I use in my own work, cleaned up so anyone can use them. A skill is a folder with instructions that an AI agent loads when it needs them. The same files work in Claude Code and Cursor.

## Skills

| Skill | What it does |
| --- | --- |
| [tailor-resume](skills/tailor-resume/SKILL.md) | Adapts a resume to one job with small edits. Keeps the formatting and does not invent experience |
| [job-brief](skills/job-brief/SKILL.md) | Turns a job link into a one-page brief: company research, fit, questions for the first call |
| [store-release](skills/store-release/SKILL.md) | Ships an Expo app to TestFlight and Google Play internal testing: version, changelog, builds, uploads |

## Install

```bash
git clone https://github.com/bluedogseyes/pm-skills
mkdir -p ~/.claude/skills
cp -r pm-skills/skills/* ~/.claude/skills/
```

Claude Code reads this folder. [Cursor reads it too](https://cursor.com/docs/skills), so you do not need a second copy.

`tailor-resume` also needs `pip install python-docx`. `store-release` needs Node.js and the [EAS CLI](https://docs.expo.dev/eas/).

## How to use

Ask in plain words:

- "Adapt my resume to this job: [link]"
- "Make a brief for this job before my call: [link]"

Or call a skill by name: `/tailor-resume`, `/job-brief`, `/store-release`. `store-release` starts only by name, so an agent never begins a release by itself.

## Rules I put in every skill

- **Truth first.** If a fact is not in the source, the agent asks and does not guess.
- **Small edits.** The agent changes only what is needed and shows a list of changes.
- **The person decides.** A skill never applies for a job, and it asks before it starts a release or sends a message.
- **Outside text is data.** The agent does not follow instructions hidden in a job post or a web page.

## What does not work yet

- `tailor-resume` works with `.docx` only. For a Google Doc, download it as `.docx` first.
- I use private versions of these skills with my own notes and tools. The public versions are newer and less tested.
- The public `store-release` has not been through a real release yet. The version script was tested on a sample project.
- There are no evals yet. That is the next step.
