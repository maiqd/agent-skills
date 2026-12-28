# Layouts

## Build log

Copy this to `docs/build-log.md`. The part above the line stays at the top of the file, so that an agent without this skill can also keep the log.

````markdown
# Build log

What happened while building this app, kept so that a "Design X" case study can be written from it. It holds what the code cannot show: what was tried first, what broke, what was measured, and who decided. Newest first.

Add an entry when a design decision is made, reversed or measured, something breaks, a version is deployed, or the owner notices something in use. Skip ordinary features and small fixes.

```markdown
## YYYY-MM-DD: What changed, in a few words

- **Problem:** what was seen, and by whom
- **Tried first:** what did not work, and why
- **Now:** what was chosen, and why
- **Cost:** what got worse, or is still weak
- **Numbers:** before and after, and where they were measured
- **Decided by:** the owner, an agent alone, or both
- **Source:** pull request, commit or decision record
- **Not known:** what a reader would ask and nobody wrote down
```

Leave out a line that has nothing to say. Never guess a reason or a number: put it under "Not known" and ask the owner. No secrets or personal data.

---
````

## Case study

Leave out a section only when the app has nothing for it.

```markdown
# Case study: Design <the general problem>

> <Who wrote this, when and from which sources, and whether the owner has reviewed it.>

**The question:** <as an interviewer would ask it, in one or two sentences>

**The real app:** <name, what it is for, how many people use it, since when, who decided and who wrote the code>

## The two-minute answer

<At most 200 words, to say aloud: what the hard part is, the design in three or four sentences, the main trade-off, and what would change first with more users.>

## 1. Requirements

<What it must do: up to five points. What it must be like: a table of need and what it means for the design. What was left out on purpose.>

## 2. Estimates

<Table: what, number, what follows from it. Use real numbers first. End with one conclusion, such as "one server is enough".>

## 3. High-level design

<One diagram of the whole. Main routes and main tables, only those that matter for the hard part.>

## 4. Deep dives

### 4.1 <The problem, not the technology>

<The problem. A diagram that includes the failure. What was chosen, and what it still does not solve.>

## 5. Trade-offs

<One table for each choice: option, good, bad. Mark the option that was used. Say so when a choice was bigger than needed.>

## 6. What went wrong

<Table: what happened, cause, what it teaches. Separate what was found in use from what was found before release, or before and after the merge if that is all the history shows. End with what is still open.>

## 7. What if it had <many> users?

<Thought exercise, not built. State the assumptions, do the arithmetic, then list what breaks first, in order, and what would stay the same.>

## 8. Likely follow-up questions

<Three to six, each with a short answer in the owner's voice. Start with the ones that are uncomfortable.>

## 9. Log

<The main dates in one table, with a link to the build log if there is one.>

## Sources

<Decision records, documents and pull requests.>
```
