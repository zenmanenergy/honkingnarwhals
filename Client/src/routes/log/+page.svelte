<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { getMemberToken } from '$lib/memberSession.js';
	import { addTask, deleteLog, fetchLog, fetchLogs, fetchMe, sendLog } from './log.js';

	let isLoading = $state(true);
	let me = $state(null);
	let logs = $state([]);
	let students = $state([]);
	let meeting = $state(null);
	let log = $state(null);
	let text = $state('');
	let here = $state([]);
	let added = $state([]);
	let errorMessage = $state('');
	let timer;

	const lead = $derived(Boolean(me?.isMentor || me?.isAdmin));
	const canWrite = $derived(Boolean(me?.isStudent || lead));
	const others = $derived(students.filter((s) => s.id !== me?.id && !log?.people.some((p) => p.id === s.id)));
	const names = (people) => people.map((person) => person.firstName).join(', ');
	const today = $derived(meeting?.date);

	async function loadList() {
		const result = await fetchLogs();
		if (!result.success) {
			errorMessage = result.message;
			return;
		}
		logs = result.logs;
		students = result.students;
		meeting = result.meeting;
	}

	// Keep refreshing while a chat is open, so other phones see new messages.
	async function show(id) {
		clearTimeout(timer);
		const result = await fetchLog(id);
		if (!result.success) {
			errorMessage = result.message;
			return;
		}
		log = result.log;
		if (log.status !== 'ready') timer = setTimeout(() => show(id), log.status === 'thinking' ? 3000 : 6000);
	}

	async function send(reply) {
		errorMessage = '';
		const result = await sendLog(log?.id ?? '', reply, here);
		if (!result.success) {
			errorMessage = result.message;
			return;
		}
		text = '';
		here = [];
		await show(result.id);
	}

	function submit(event) {
		event.preventDefault();
		send(text);
	}

	async function makeTask(step) {
		const result = await addTask(step);
		if (result.success) added = [...added, step];
		else errorMessage = result.message;
	}

	async function remove() {
		if (!confirm('Delete this log?')) return;
		await deleteLog(log.id);
		back();
	}

	function back() {
		clearTimeout(timer);
		log = null;
		text = '';
		here = [];
		added = [];
		errorMessage = '';
		loadList();
	}

	onMount(() => {
		if (!getMemberToken()) return goto('/signin');
		Promise.all([fetchMe(), loadList()]).then(([result]) => {
			if (result.success) me = result.member;
			isLoading = false;
			const wanted = new URLSearchParams(window.location.search).get('log');
			if (wanted) show(wanted);
		});
		return () => clearTimeout(timer);
	});
</script>

<svelte:head>
	<title>Session log - Honking Narwhals</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<div class="form-container">
					<p><a href="/tasks">Tasks</a> - <a href="/calendar">Calendar</a></p>
					<h2>Session log</h2>
					{#if log}
						<p><button type="button" onclick={back}>All logs</button></p>
						<p><strong>{log.workDate}</strong> - {names(log.people)}</p>
					{:else if canWrite}
						<p>{meeting ? `${meeting.title}, ${meeting.date}.` : ''} What did you work on?</p>
					{/if}
					<p><small>Claude is an AI and can be wrong. Mentors and students who join can read this chat, and the team and parents can read the summary. Don't type personal details.</small></p>

					{#if log}
						{#each log.messages as entry}
							<div class="bubble {entry.role}">
								{#if entry.role === 'student'}<strong>{entry.firstName}:</strong> {/if}{entry.body}
							</div>
						{/each}
						{#if log.status === 'thinking'}
							<p role="status">Claude is writing.</p>
							<div class="task-buttons"><button onclick={() => send('')}>Stuck for 5 minutes? Retry</button></div>
						{/if}
						{#if log.status === 'error'}
							<div class="task-buttons"><button onclick={() => send('')}>Claude failed. Try again</button></div>
						{/if}
						{#if log.status === 'asking' && canWrite}
							<div class="task-buttons">
								{#each log.choices as choice}
									<button onclick={() => send(choice)}>{choice}</button>
								{/each}
							</div>
						{/if}
						{#if log.summary}
							<h3>Summary</h3>
							<p class="keep-lines">{log.summary}</p>
							{#if log.nextSteps.length}
								<h3>Next</h3>
								{#each log.nextSteps as step}
									<div class="task-buttons">
										<span>{step}</span>
										{#if lead}
											<button onclick={() => makeTask(step)} disabled={added.includes(step)}>{added.includes(step) ? 'Added' : 'Add task'}</button>
										{/if}
									</div>
								{/each}
							{/if}
						{/if}
					{/if}

					{#if canWrite}
						<form onsubmit={submit}>
							{#if others.length}
								<details>
									<summary>Who else is with you?{here.length ? ` (${here.length})` : ''}</summary>
									<div class="task-buttons">
										{#each others as student (student.id)}
											<label><input type="checkbox" value={student.id} bind:group={here}> {student.firstName}</label>
										{/each}
									</div>
								</details>
							{/if}
							<div class="form-group">
								<textarea rows="3" aria-label={log ? 'Your reply' : 'What you worked on'} placeholder={log ? 'Reply, add more, or correct the summary' : 'For example: we mounted the intake but the belt slips'} bind:value={text} maxlength="2000" required></textarea>
							</div>
							<div class="task-buttons"><button class="primary" type="submit" disabled={log?.status === 'thinking'}>Send</button></div>
						</form>
					{/if}
					{#if errorMessage}<p class="form-error" role="alert">{errorMessage}</p>{/if}

					{#if log && lead}
						<div class="task-buttons"><button onclick={remove}>Delete log</button></div>
					{/if}

					{#if !log && logs.length}
						<h3>Recent</h3>
						{#each logs as entry (entry.id)}
							<div class="student-card">
								<h3>{entry.workDate}{entry.title ? ` - ${entry.title}` : ''}</h3>
								<p>{names(entry.people)}</p>
								{#if entry.summary}<p class="keep-lines">{entry.summary}</p>{:else}<p>Not summarized yet.</p>{/if}
								<div class="task-buttons">
									{#if canWrite && entry.workDate === today && entry.status !== 'ready'}
										<button class="primary" onclick={() => show(entry.id)}>Join</button>
									{:else}
										<button onclick={() => show(entry.id)}>Open</button>
									{/if}
								</div>
							</div>
						{/each}
					{/if}
				</div>
			</div>
		</section>
	</main>
{/if}
