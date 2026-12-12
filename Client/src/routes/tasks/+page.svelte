<script>
	import { onMount, tick } from 'svelte';
	import { goto } from '$app/navigation';
	import { getMemberToken } from '$lib/memberSession.js';
	import { STUCK_REASONS, fetchMe, fetchTasks, saveSetting, saveTask, saveUsual, taskAction } from './tasks.js';

	let isLoading = $state(true);
	let me = $state(null);
	let tasks = $state([]);
	let skills = $state([]);
	let students = $state([]);
	let robot = $state('');
	let priorities = $state('');
	let dates = $state('');
	let newTitle = $state('');
	let newSkill = $state('');
	let editing = $state(null);
	let message = $state('');
	let errorMessage = $state('');
	let target = $state('');

	const lead = $derived(Boolean(me?.isMentor || me?.isAdmin));
	const onIt = (task) => task.people.some((person) => person.id === me.id);
	const mine = $derived(tasks.filter((task) => onIt(task) && task.status !== 'done'));
	const toCheck = $derived(tasks.filter((task) => task.status === 'check' && !onIt(task)));
	const stuck = $derived(tasks.filter((task) => task.status === 'stuck' && !onIt(task)));
	const open = $derived(tasks.filter((task) => ['todo', 'doing'].includes(task.status) && !onIt(task)));
	const done = $derived(tasks.filter((task) => task.status === 'done'));
	const people = $derived(me ? [me, ...me.children].filter((person) => person !== me || me.isStudent) : []);

	async function load() {
		const [meResult, result] = await Promise.all([fetchMe(), fetchTasks()]);
		if (meResult.success) me = meResult.member;
		if (result.success) {
			tasks = result.tasks;
			skills = result.skills;
			students = result.students;
			robot = result.settings.robot ?? '';
			priorities = result.settings.priorities ?? '';
			dates = result.settings.dates ?? '';
		} else {
			errorMessage = result.message;
		}
		isLoading = false;
	}

	async function run(action, note = '') {
		message = '';
		const result = await action;
		errorMessage = result.success ? '' : result.message;
		if (result.success) {
			message = note;
			editing = null;
			await load();
		}
	}

	function addTask(event) {
		event.preventDefault();
		run(saveTask({ action: 'add', title: newTitle, skill: newSkill }), 'Task added.');
		newTitle = '';
	}

	function saveEdit(event) {
		event.preventDefault();
		run(saveTask({ action: 'edit', id: editing.id, title: editing.title, skill: editing.skill, due: editing.dueDate }));
	}

	onMount(() => {
		if (!getMemberToken()) return goto('/signin');
		target = new URLSearchParams(window.location.search).get('task') ?? '';
		load().then(async () => {
			await tick();
			document.getElementById(target)?.scrollIntoView({ block: 'center' });
		});
	});
</script>

<svelte:head>
	<title>Tasks - Honking Narwhals</title>
</svelte:head>

{#snippet card(task)}
	<div class="student-card" class:target={task.id === target} id={task.id}>
		<h3>{task.title}</h3>
		<p>
			{task.subsystem}
			{task.skill ? ` - needs ${task.skill}` : ''}
			{task.dueDate ? ` - due ${task.dueDate}` : ''}
			{task.people.length ? ` - ${task.people.map((person) => person.firstName).join(' and ')}` : ''}
		</p>
		{#if task.status === 'stuck'}<p class="form-error">Stuck: {task.stuckReason}</p>{/if}
		{#if task.stuckReason === 'Missing a part'}<p><a href={`/parts?task=${task.id}`}>Ask for the part</a></p>{/if}
		{#if task.status === 'check'}<p><strong>Waiting for a check</strong></p>{/if}
		{#if task.waitingOn.length}<p><small>Waiting on: {task.waitingOn.join(', ')}</small></p>{/if}
		{#if task.doneWhen}<p><strong>Done when:</strong> {task.doneWhen}</p>{/if}
		{#if task.details || task.parts}
			<details>
				<summary>Steps and parts</summary>
				{#if task.parts}<p><strong>Parts:</strong> {task.parts}</p>{/if}
				<p class="keep-lines">{task.details}</p>
			</details>
		{/if}

		<div class="task-buttons">
			{#if onIt(task) && task.status === 'doing'}
				<button class="primary" onclick={() => run(taskAction('done', task.id), 'Sent for a check.')}>Done</button>
				<button onclick={() => run(taskAction('swap', task.id))}>Swap</button>
			{/if}
			{#if task.status === 'stuck' && (onIt(task) || lead)}
				<button onclick={() => run(taskAction('unstick', task.id))}>Unstuck</button>
			{/if}
			{#if task.status === 'check' && !onIt(task) && (lead || me.isStudent)}
				<button class="primary" onclick={() => run(taskAction('approve', task.id))}>It passes</button>
				<button onclick={() => run(taskAction('reject', task.id))}>Send back</button>
			{/if}
			{#if me.isStudent && !onIt(task) && ['todo', 'doing'].includes(task.status) && task.people.length < task.peopleNeeded && !task.waitingOn.length}
				<button onclick={() => run(taskAction('claim', task.id))}>I'll take it</button>
			{/if}
		</div>

		{#if onIt(task) && task.status === 'doing'}
			<details class="more">
				<summary>I'm stuck</summary>
				<div class="task-buttons">
					{#each STUCK_REASONS as reason}
						<button onclick={() => run(taskAction('stuck', task.id, reason))}>{reason}</button>
					{/each}
				</div>
			</details>
		{/if}

		{#if lead && task.status !== 'done'}
			<details class="more">
			<summary>Mentor controls</summary>
			<div class="task-buttons">
				<button onclick={() => run(saveTask({ action: 'top', id: task.id }))}>Top</button>
				<button aria-label="Move up" onclick={() => run(saveTask({ action: 'up', id: task.id }))}>▲</button>
				<button aria-label="Move down" onclick={() => run(saveTask({ action: 'down', id: task.id }))}>▼</button>
				<select aria-label="Assign to" value={task.people[0]?.id ?? ''} onchange={(event) => run(taskAction('assign', task.id, event.currentTarget.value))}>
					<option value="">Nobody</option>
					{#each students as student (student.id)}
						<option value={student.id}>{student.firstName}</option>
					{/each}
				</select>
				<button onclick={() => (editing = { ...task })}>Edit</button>
				<button onclick={() => confirm(`Delete "${task.title}"?`) && run(saveTask({ action: 'delete', id: task.id }))}>Delete</button>
			</div>
			{#if editing?.id === task.id}
				<form class="admin-toolbar" onsubmit={saveEdit}>
					<input aria-label="Title" bind:value={editing.title} required>
					<select aria-label="Skill sign-off" bind:value={editing.skill}>
						<option value="">No sign-off</option>
						{#each skills as skill}<option value={skill}>{skill}</option>{/each}
					</select>
					<input type="date" aria-label="Due date" bind:value={editing.dueDate}>
					<button type="submit">Save</button>
				</form>
			{/if}
			</details>
		{/if}
	</div>
{/snippet}

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<h2>Tasks</h2>
				<p><a href="/ideas">Have an idea? Plan it with Claude</a>{#if lead} - <a href="/review">Claude's suggestions</a>{/if}</p>
				{#if errorMessage}<p class="form-error" role="alert">{errorMessage}</p>{/if}
				{#if message}<p role="status">{message}</p>{/if}

				{#each people as person (person.id)}
					<label class="usual">
						<input type="checkbox" checked={Boolean(person.usuallyFridays)} onchange={(event) => run(saveUsual(person.id, event.currentTarget.checked), 'Saved.')}>
						{person.id === me.id ? 'I usually come Fridays' : `${person.firstName} usually comes Fridays`}
					</label>
				{/each}

				<h3>My task</h3>
				{#each mine as task (task.id)}{@render card(task)}{/each}
				{#if me?.isStudent && !mine.some((task) => task.status === 'doing')}
					<div class="task-buttons">
						<button class="primary" onclick={() => run(taskAction('next'))}>Give me a task</button>
					</div>
				{/if}

				{#if stuck.length}
					<h3>Stuck</h3>
					{#each stuck as task (task.id)}{@render card(task)}{/each}
				{/if}
				{#if toCheck.length}
					<h3>Needs a check</h3>
					{#each toCheck as task (task.id)}{@render card(task)}{/each}
				{/if}

				<h3>Open tasks ({open.length})</h3>
				{#each open as task (task.id)}{@render card(task)}{/each}
				{#if done.length}
					<details>
						<summary>Done ({done.length})</summary>
						{#each done as task (task.id)}{@render card(task)}{/each}
					</details>
				{/if}

				{#if lead}
					<h3>Add a task</h3>
					<form class="admin-toolbar" onsubmit={addTask}>
						<input aria-label="New task" placeholder="New task" bind:value={newTitle} required>
						<select aria-label="Skill sign-off" bind:value={newSkill}>
							<option value="">No sign-off</option>
							{#each skills as skill}<option value={skill}>{skill}</option>{/each}
						</select>
						<button type="submit">Add</button>
						<button type="button" onclick={() => confirm('Add the 12 swerve setup steps?') && run(saveTask({ action: 'swerve' }), 'Swerve steps added.')}>Add swerve setup</button>
					</form>

					<h3>What Claude should know</h3>
					<div class="form-group">
						<label for="robot">Robot and shop (drivetrain, tools, materials)</label>
						<textarea id="robot" rows="6" bind:value={robot}></textarea>
					</div>
					<div class="task-buttons"><button onclick={() => run(saveSetting('robot', robot), 'Saved.')}>Save</button></div>
					<div class="form-group">
						<label for="priorities">This season's priorities</label>
						<textarea id="priorities" rows="6" bind:value={priorities}></textarea>
					</div>
					<div class="task-buttons"><button onclick={() => run(saveSetting('priorities', priorities), 'Saved.')}>Save</button></div>
					<div class="form-group">
						<label for="dates">Key dates, one per line (2027-01-09 Kickoff)</label>
						<textarea id="dates" rows="5" bind:value={dates}></textarea>
					</div>
					<div class="task-buttons"><button onclick={() => run(saveSetting('dates', dates), 'Saved.')}>Save</button></div>
				{/if}
			</div>
		</section>
	</main>
{/if}
