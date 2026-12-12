# Sprints

A light version of Scrum: a goal, a short task list, a huddle and a look back. No roles, points or charts.

## Mentors
1. Open Sprint and tap "Propose a sprint". Claude suggests a goal and tasks from the open list. Nothing is saved yet.
2. Change the goal, tick or untick tasks, choose 1 or 2 weeks, and start. Students and mentors are told the goal.
3. During the sprint you can add or take out tasks.
4. Near the end students are asked what helped and what got in the way.
5. Tap "Finish sprint" for the review. "Rewrite the review" includes answers that arrived later.

One sprint runs at a time. Auto-assignment hands out sprint tasks first. Students keep the task they
already have. Unfinished tasks stay open for the next sprint.

## Who sees what
Everyone signed in sees the goal, tasks and review. Retrospective answers are seen by mentors, and by
the student who wrote them. Claude reads them without names. An answer that mentions an injury,
danger or bullying alerts mentors and is left out of the review.

## The tutorial
`/sprint/how` explains the team's version. To add a general Scrum video, set `SCRUM_VIDEO_URL` in
`Client/src/lib/config.js` to a link your students can open, then deploy.
