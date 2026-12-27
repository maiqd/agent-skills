# Setup

Do this once per workspace, after the user agrees. It needs the Project Hub page from the `project-hub` skill. If there is none, create a plain page with that title.

## 1. Planner Settings

Look at the last two weeks and the next two weeks of the user's calendars first, and propose values from what you see. Ask only about what the calendars can't show. Create a page titled `Planner Settings` inside Project Hub:

```markdown
## Areas

| Area | Weekly target | Tasks come from | Best time |
| --- | --- | --- | --- |
| <Employer A> | <hours, or a share of work time> | <Jira, Azure DevOps, a Notion database, exported files in a named folder, pasted list> | <times> |
| <Learning> | <hours> | <page or list> | <times> |

## Working time

- **Time zone:**
- **Work days:**
- **Work windows:**
- **Protected, never planned over:** <sleep, meals, exercise, family>
- **Keep free:** 20% of each area's hours, for surprises
- **Weekends:**

## Fixed meetings

<How to tell which area a meeting belongs to.>

## People who can take small tasks

<Optional. Names or roles, and what they can do.>

## What goes in the plan

Only a task ID, a short neutral title, a due date and an estimate.
```

## 2. Weekly Plans

Create this database inside Project Hub, with one `planned` and one `actual` column for each area:

```sql
CREATE TABLE (
  "Week" TITLE,
  "Dates" DATE,
  "Status" STATUS('Draft':gray:to_do, 'Active':blue:in_progress, 'Reviewed':green:complete),
  "Free hours" NUMBER,
  "<Area> planned" NUMBER,
  "<Area> actual" NUMBER,
  "Lesson" RICH_TEXT
)
```

## Weekly page layout

Title: ISO week, such as `2027-W01`. Set `Dates` from Monday to Sunday.

```markdown
**Hours:** <free> free. <Area A> <n>, <Area B> <n>, <Learning> <n>.

## Results for this week

1. <Something finished, not something worked on>

## Days

| Day | Fixed | Block 1 | Block 2 | Block 3 |
| --- | --- | --- | --- | --- |

## Tasks

| Area | Task | Due | Estimate | Day |
| --- | --- | --- | --- | --- |

## Could be handed over

## Didn't fit

## Is this still real?

## Needs an answer
```
