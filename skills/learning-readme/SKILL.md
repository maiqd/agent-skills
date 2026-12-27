---
name: learning-readme
description: Keeps a project's README good enough to learn the project from - what it is for, how each part works (with diagrams), and why each decision, setting and limit is there. Use when a feature or fix has just been coded, right after opening a pull request, when asked to write, update or review a README, and when someone asks "why is this needed?" or "how does this work?" about something the README should have explained.
---

# Learning README

The owner reads the README to catch up on code that an agent wrote, and to learn from it. Every "why is this here?" or "how does this work?" they have to ask in a review is a gap in the README.

**The bar:** someone who knows the language but not this project reads the README once. They could then explain the project in an interview: what it is for, how each part works, and why it is built that way.

## Pick the job

| Situation | Do |
|---|---|
| There is no README, or it only says how to install or run the project, whatever brought you here | [Write it from the start](#write-it-from-the-start) |
| Code was just written or changed | [After a change](#after-a-change) |
| A pull request was just opened, or you are asked to review the README | [Review a pull request](#review-a-pull-request) |

Look at the README before you pick. One new section in a README that never says what the project is for still teaches nobody the project.

If the project belongs to someone else, such as an open source project or an employer, report the gaps and change nothing unless the user asks.

## What a reader asks

This is the checklist for all three jobs. Skip a row that the project has nothing for.

| About | The README answers | Best shown as |
|---|---|---|
| Purpose | What is it for, who uses it, and what does normal use look like? | Two or three sentences and one diagram |
| Each module or part | What is its job? How does its main flow go, from what starts it to the result, and what happens when a step fails? | One diagram for each flow, then the rules as bullets. One line for a part that only passes data on |
| Business rules | How does it choose, count, sort or limit? | The exact numbers in a table, a diagram for the order |
| Data and files | Where does it come from, where is it kept, what is it called, and when is it replaced? | Sequence diagram |
| Technical decisions | Why this, what was turned down, and what does it cost? | Table: decision, main reason, cost, with a link to the full record |
| Settings and options | What does each option that the code or a config file sets do, and why this value and not the default? | Table: option, value, why |
| Security | Which attack does each header, check and policy stop, and how? | Table: protection, value, what it stops. A sequence diagram that includes the attacker for the hard ones |
| Limits, retries, timeouts, locks | What goes wrong without it, and what happens when it is reached? | Table, or two sentences |
| Tests | How do they run? What starts for each test, class or run? What is real, what is replaced, and why? Which practices do they follow? | Diagram, a table of real and replaced, a short list of practices |
| Running it | Which commands, in order, and what should appear? | Commands that you ran |

Give each option, header, limit and flow its own row or sentence. One row that covers five of them names them all and explains none, and the owner has to ask again.

Some answers belong next to the code, because that is where the question comes up:

- **A script or config file** starts with a comment: what it is for, who or what runs it and when, and who does not if that is easy to get wrong. Read the comment of each one in the change. "Creates the tables" says what it does, not when you would need it.
- **Code that breaks the project's own pattern**, such as raw SQL in a project that uses an ORM, has a comment with the reason.
- **Rules and commands for agents** go in the project's instruction file for agents, the one that `/init` creates in Claude Code. The README explains, that file instructs. See [The file for agents](#the-file-for-agents).

## After a change

1. Read the whole change: what is not committed, and the branch's commits against the default branch.
2. Read the whole README, not only the part you expect to edit.
3. List two things: what the README now says that is no longer true, and what in the change would make the owner ask "what is this?" or "why?". New modules, flows, rules, numbers, options, headers, dependencies and scripts usually do.
4. Correct what is false first, then add what is missing, in the section where a reader would look for it. Leave the other sections as they are.
5. If the project has no [file for agents](#the-file-for-agents), add one.
6. Finish with [Check it](#check-it) and [Report](#report).

A bug fix, a rename or a refactor often leaves nothing to explain. Then change nothing and say so in one line. An edit made only to have edited something hides the ones that matter.

## Review a pull request

1. Read the full diff against the base branch, not only the last commit.
2. Go through it file by file as the owner. Write down the question each part would raise, using the checklist above. Then look for the answer in the README, or in a comment at that spot.
3. Check every statement in the README that this diff could have made false.
4. If this is your own pull request, or you were asked to fix it, make the changes on the same branch in a separate commit and push. Correct the pull request's description if it no longer matches. On anyone else's pull request, only report.
5. If the project has no [file for agents](#the-file-for-agents), add one.
6. Finish with [Check it](#check-it) and [Report](#report). Do not post review comments or merge unless asked.

## Write it from the start

Read the code, the tests, the decision records and the history first. Then use this order, so that a reader can stop at any point and still have a correct picture:

1. What it is for, and links to the sections once there are more than about five
2. How it works: one diagram of the whole
3. The modules, one by one, each with its flow
4. Technical decisions
5. Security, if there is any
6. Run it
7. Tests
8. Links to other documents

When it grows past about 400 lines, move the longest section to `docs/` and leave a short summary and a link.

If the project has no [file for agents](#the-file-for-agents), add one. Then finish with [Check it](#check-it) and [Report](#report).

## The file for agents

The next agent reads this file before anything else, so it saves the owner from repeating the project's conventions in every review. It is the file that `/init` creates in Claude Code. Other agents use other names, so look for those before you add a second one.

Keep it short: the commands to build, run and test, where things are, and the conventions that the code follows. Link to the README for explanations.

## Get the facts right

The reader learns from this page and may repeat it in an interview, so a wrong reason does more harm than a missing one.

- **Take names, numbers and defaults from the code as it is now**, not from memory or an old document.
- **Take reasons from a source:** the conversation, a decision record, a commit message or a comment. You can work out from the code what goes wrong without a thing, and you may write that. You cannot work out why somebody wanted it, or chose that number. If no source says so, the README gives the value and what it does, and your report asks the owner for the reason. A likely reason that you made up looks just like a real one.
- **Look up what a framework or library does** in its official documentation before you explain it.
- **Give the cost as well as the benefit.** A decision with no downside has not been explained.
- **Keep the README about the project.** Questions for the owner, bugs that you found and the result of a test run go in your report. In the README they are out of date by the next day.

## Write it to teach

- Use plain, short sentences. Call the reader "you". Explain a technical term the first time it appears.
- Say what goes wrong without the thing. That is the quickest way to explain why it exists.
- Give exact values: "5 wrong passwords lock the account for 5 minutes", not "the account locks after several attempts".
- Do not list every class, file or endpoint. The code shows those better, and the list goes out of date.
- Explain each thing once, and link to it from elsewhere. When a decision record has the details, still give the short reason here.
- Keep out secrets, private addresses and personal data.

**Example**

Too thin: *Sign-in uses a `ConcurrencyLimiter`.*

Teaches: *One sign-in runs at a time, and five may wait (`ConcurrencyLimiter`). Without it, 30 guesses sent together could all pass the lock check before any failure was counted. The cost is that everyone shares one queue, which is fine for an app with one user.*

## Diagrams

Draw what has an order, a choice or several parts talking to each other. Use a table for options and a sentence for a single fact.

- One flow in each diagram, with about ten boxes at most. Include the branch where it fails.
- Label boxes with what happens ("Ask Notion to create the page"), not with class names.
- Use Mermaid, because GitHub draws it. `sequenceDiagram` shows who calls whom. `flowchart TD` shows steps and choices. A long `flowchart LR` shrinks until nobody can read it.
- Put a label in double quotes if it has punctuation in it. Write `:id`, not `<id>`, which GitHub hides because it looks like an HTML tag.

## Check it

- Go through [What a reader asks](#what-a-reader-asks) once more, row by row. For each row, the README has the answer or the project has nothing to say. Rows about options and tests are the easiest to answer only in part.
- Compare every number, option, name and command you wrote with the code.
- Find each "because", "so that" and "why" that you wrote, and name its source to yourself. Take out the ones without a source, and ask about them in the report.
- Run the commands you added or changed, if that is safe.
- Render every diagram you added or changed, for example with `npx -y @mermaid-js/mermaid-cli`. If you cannot, say so.
- Follow the links and section anchors.
- Read it once more as the owner. If you would still ask "why?", answer it.

## Report

The owner may read only your last message. If you did other work first, such as a feature, start with the result of that work: what changed, whether the tests pass, and what the owner must know. Repeat it even if you said it before the README check. Then say in a few lines:

- what the README explains now that it did not before
- which questions only the owner can answer, such as a reason you could not find
- what you could not check
