---
name: app-case-study
description: Use when building an app that the owner wants to explain later as a "Design X" system design answer - when they ask to record, log or write up how an app was built, when a project has docs/build-log.md and a decision was made, reversed or measured, something broke, or a version was deployed, and when asked to write or update a case study of an app.
---

# App Case Study

Turns real work on an app into a system design answer that its owner can defend in an interview.

The code shows what was built. It does not show what was tried first, what broke, what was measured, or who decided. Nobody remembers those a month later, and they are what an interviewer asks about. So this has two parts:

| Part | What it is | When |
|---|---|---|
| **Build log**, `docs/build-log.md` | Short dated entries, facts only | While you build |
| **Case study** | The app told in the order of an interview answer | When the owner asks |

## Pick the job

| Situation | Do |
|---|---|
| The owner wants an app recorded, and it has no `docs/build-log.md` | [Start the log](#start-the-log) |
| It has one, and something worth an entry happened | [Add an entry](#add-an-entry) |
| The owner asks for the case study, or for an update of it | [Write the case study](#write-the-case-study) |

One request can need two jobs, such as starting the log and adding today's event. "Record this app for a case study" means the log. Write the case study itself only when asked for it.

`docs/build-log.md` is the switch: a project that has it is recorded, and one without it is not. Add it only when the owner asks for that app. For an employer's app, first ask what may be written down, and where.

## Start the log

1. Copy the build log layout from [references/templates.md](references/templates.md) to `docs/build-log.md`.
2. If the app already has a history, read its decision records, merged pull requests and Git history, and add the 5 to 10 events that changed the design or taught something. Date each one by its source, and link the source. Do not list every pull request. If you could not reach a source, say so in one line above the entries.
3. Add one line to the project's instruction file for agents, so that every agent keeps the log: "When a design decision is made, reversed or measured, something breaks, a version is deployed, or the owner notices something in use, add an entry to docs/build-log.md in the same pull request."
4. Link the log from the README's list of documents, if there is one.
5. [Check it](#check-it), then [report](#report).

## Add an entry

Write one when an answer to "why is it like this?" or "what went wrong?" changed:

- a choice between real options, or a choice that was reversed
- a bug, outage or review finding that changed the design, or that the tests did not catch
- a measurement, such as a time, a size, a cost or a number of users
- a first deploy, a restored backup, a move to another server
- something the owner noticed while using the app

An ordinary feature, a rename or a small fix gets no entry. When nothing qualifies, write nothing.

Use the entry layout at the top of the log, newest first, with one entry for each decision or problem. A small setting goes in the entry it belongs to. If you do not know the day it happened, use today and say in the entry that it is the day of writing.

When the full reasoning is in a decision record, link to it and write only what happened. When a design changes again, add a new entry that links to the old one. Correct an old entry only if it was wrong on the day it was written.

Then [check it](#check-it). Mention the entry in one line of your reply, with any question that only the owner can answer.

**Example**

Too thin: *Fixed double bookings.*

Useful in an interview (a made-up app that books meeting rooms):

```markdown
## 2026-03-14: The database refuses a double booking

- **Problem:** two people booked the same room at the same minute. The owner saw both names on the calendar.
- **Tried first:** checking for a free room just before saving. Two requests could both pass the check.
- **Now:** a constraint in Postgres refuses overlapping times, and the app offers the next free room.
- **Cost:** the rule is tied to Postgres, and moving a booking needs a delete and an insert in one transaction.
- **Decided by:** the agent proposed it, the owner agreed.
- **Source:** pull request 14
- **Not known:** how often it happened before anyone noticed.
```

## Write the case study

1. **Find its home.** Use the place the owner names. Otherwise update the case study if there is one. Otherwise put it where the app's decision records are, for example as a Note in the owner's Notion Project Docs. If they are in the repository, or there are none, use `docs/case-study.md`.
2. **Read the sources:** the build log, decision records, README, code, merged pull requests and Git history. If there is no log, the history still gives you most of it. Offer to start one in your report.
3. **Choose the question.** Name the general problem, not the app: "Design a room booking system for one office", not "Design RoomPal". Then name the one thing that makes it hard. For a small app that is rarely traffic.
4. **Choose two to four deep dives.** The best have a first try that failed, a choice with a real cost, or a failure that needed care. A feature that simply worked is not a deep dive.
5. **Write it** with the case study layout in [references/templates.md](references/templates.md). Keep the order, because it is the order of the interview.
6. [Check it](#check-it), then [report](#report).

For an update, add what is new in the log, then correct every section it changes: numbers, trade-offs, what went wrong, what is still open. Leave the rest, because the owner may have edited it.

## Keep it true

The owner will say this aloud as their own work, and one made-up reason can sink the interview.

- **Every fact has a source:** the code, a document, a pull request, a measurement or the owner's words. A reason or number without one goes under "Not known" in the log, and into your questions to the owner.
- **When the owner's words and the code disagree, record both.** Write what the owner said, put the difference under "Not known", and name it first in your report. Work that was never committed leaves no trace in Git, so neither side is wrong by default.
- **Mark what is not real.** Arithmetic is an "Estimate". Anything at a larger scale is a "Thought exercise, not built".
- **Say who decided and who built.** Name what the owner decided, what an agent chose alone, and that an agent wrote the code if it did. Merging a pull request shows that the owner accepted it, not that they chose each detail in it.
- **Keep ideas at their real size.** An option that was only mentioned was not compared. If you add an obvious alternative yourself, write that it was not considered at the time.
- **Do not hide what is awkward,** such as content that the source's terms do not let the owner copy. Prepare the answer, and tell the owner.
- **Keep the mistakes.** They are the most convincing part. Give the cause and the lesson.

Leave out secrets, private addresses, and personal data. If the repository is public, or you cannot tell, also leave out weaknesses that are still open and could be used in an attack, and tell the owner about them instead.

## Check it

The first two apply to every entry. The rest are for the case study.

- Compare each number, name and date with its source.
- Find each "because" and name its source to yourself. Without one, it becomes a question for the owner.
- Render each Mermaid diagram, for example with `npx -y @mermaid-js/mermaid-cli`. If you cannot, say so.
- Read the two-minute answer aloud in your head. It is at most 200 words and names the hard part.
- For each deep dive, ask "why not the simpler way?" and "what happens when it fails?". The text answers both.

## Report

After starting a log, or writing or updating a case study, say briefly:

- what you recorded or wrote, with the link
- the questions that only the owner can answer, each one short enough to answer in a line
- choices that an agent made alone, because the owner has to agree with them before defending them
- what you could not check
