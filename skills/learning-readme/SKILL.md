---
name: learning-readme
description: Write, update or review a README so that its owner can learn the project from it - the purpose, a diagram of each module's business flow, the rules, the technical decisions and why they were made, the settings, and how the tests work. Use this whenever coding work in a repo is finished, right after a pull request is opened, and whenever the user asks to write, improve or review a README or says they want to understand a project, even if they never say "README".
---

# Learning README

The owner reads the README to learn the project, often while reviewing a pull request that an agent wrote. They want to understand how it works and why it was built that way, without working it out from the code. Install steps alone don't do that.

A good test: after reading only the README, could the owner explain this project in an interview, including why each unusual choice was made?

## Steps

1. **Read the change.** Compare the whole branch with the default branch, plus uncommitted work. If you were asked about the project as a whole, read the whole project.
2. **Read the README as the owner.** Then go through the change file by file, and stop wherever the owner would ask "what is this for?" or "why this way?". Those questions are your list.
3. **Answer each one in the README.** Use the table below. Read the code before you describe it: a wrong explanation teaches the wrong thing.
4. **Remove what is no longer true**, including in diagrams.
5. **Add `CLAUDE.md` if the repo has neither `CLAUDE.md` nor `AGENTS.md`**, and give each script its opening comment (see below). The owner asks for these in the same reviews, because the next agent starts from that file.
6. **Check it.** Run the commands you added or changed, if that is safe. Follow each diagram against the code. Check that every path exists and that every contents link has a heading with that name.
7. **Report briefly** (see the end).

If the change teaches nothing new, such as a typo fix or a refactor that keeps the design, leave the README alone and say so in one line. Padding makes the useful parts harder to find.

## What the owner wants to find

| Question | What to write |
|---|---|
| What is it for? | Its purpose and who uses it, in the first few lines. |
| How does it work? | One diagram of the whole, then the main flow in numbered steps. |
| What does each module do? | A diagram of the module's **business flow**: what starts it, what it decides, what comes out. Give one to every module that makes decisions, and one line of text to a module that only passes data on. A table or a list of folders doesn't answer this. |
| What are the rules? | Rules that decide something (what gets picked, when it expires, who may do it), with the real numbers and the reason for them. |
| Why was it built this way? | Each main technical decision: what was chosen, why, and what was turned down. Name the tech stack here. |
| What does this setting do? | Each security, limit, timeout or retry setting that someone chose: its value, what it does, and why that value. |
| Why does this exist? | For each guard (a filter, a header, a lock, a throttle): what goes wrong without it, with a concrete example. |
| Why is this one different? | Code that breaks the project's own pattern, such as raw SQL where the rest uses an ORM. |
| Where does the data go? | How files, images and records are stored, named and cleaned up. |
| How do the tests work? | What starts for a test run, what is real and what is faked and why, how tests stay apart, and the command to run them. |
| How do I run it? | The commands, what they need, and what you should see. |

Use the rows that fit the project. A small script may need three of them in ten lines.

## How to write it

- **Explain why, not only what.** "Sign-in allows 5 attempts, then locks for 15 minutes" is half an answer. Add: "so a password can't be guessed by trying thousands."
- **Never make up a reason.** Look in the code comments, commits, ADRs and the conversation. If the reason isn't there, write what the code does and ask the owner in your report, not in the README. Don't fill a "why" column with where the value is set. An invented reason looks just like a real one.
- **Draw flows in Mermaid**, which GitHub shows as a picture. Use `flowchart` for decisions and `sequenceDiagram` when several parts talk to each other. Label the arrows, and keep one idea in each diagram. Put label text in double quotes, and write `:id` instead of `<id>`, which GitHub would read as an HTML tag and hide.
- **Use plain words.** Explain a technical term the first time, in the same sentence.
- **Put the big picture first**, details later. Add a contents line once there are more than about six sections.
- **Keep one home for each fact.** Link to an ADR or setup guide instead of copying it. Still give the short reason in the README, so the owner can learn without opening five files.
- **Keep out** secrets, private addresses and personal data.

**Example: a guard**

> Before: `RequestHeaderFilter` checks the `X-App-Request` header.
>
> After: **Every request that changes data needs the `X-App-Request` header.** Another website can make your browser send a form to this app with your cookie attached. It can't add a custom header without the app's permission, so a request without one is refused.

## Two things next to the README

- **Scripts** (`*.sh`, `*.sql`, CI helpers): a comment at the top says what it does, who runs it and when.
- **`CLAUDE.md`:** keep it short: the commands, the layout and the project's conventions. Link to the README for the explanations.

## After a pull request is opened

Review the whole pull request against its README with the steps above. If this session opened the pull request, commit the README fix to its branch and push it. If it is someone else's, change nothing and report what is missing. Don't post review comments on GitHub or merge unless asked.

## Report

If you were asked for something else first, such as a feature or a pull request, start with the result of that work: what changed, whether the tests pass, and anything the owner must know. They may read only your last message. Then a few lines about the README:

- what the README now explains that it didn't before
- questions only the owner can answer, such as a reason you couldn't find
- anything you couldn't check
