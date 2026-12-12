<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { getMemberToken } from '$lib/memberSession.js';
	import { STATUS, fetchIdea, fetchIdeas, fetchMe, reviewIdea, sendMessage } from './ideas.js';

	let isLoading = $state(true);
	let me = $state(null);
	let ideas = $state([]);
	let idea = $state(null);
	let text = $state('');
	let skip = $state([]);
	let errorMessage = $state('');
	let timer;

	const lead = $derived(Boolean(me?.isMentor || me?.isAdmin));

	async function loadList() {
		const result = await fetchIdeas();
		if (result.success) ideas = result.ideas;
		else errorMessage = result.message;
	}

	// While Claude works, ask again every few seconds.
	async function show(id) {
		clearTimeout(timer);
		const result = await fetchIdea(id);
		if (!result.success) {
			errorMessage = result.message;
			return;
		}
		if (idea?.id !== id) skip = [];
		idea = result.idea;
		if (idea.status === 'thinking') timer = setTimeout(() => show(id), 3000);
		else loadList();
	}

	async function send(reply) {
		errorMessage = '';
		const result = await sendMessage(idea?.id ?? '', reply);
		if (!result.success) {
			errorMessage = result.message;
			return;
		}
		text = '';
		skip = [];
		await show(result.id);
	}

	function submit(event) {
		event.preventDefault();
		send(text);
	}

	async function review(decision) {
		const result = await reviewIdea(idea.id, decision, skip);
		errorMessage = result.success ? '' : result.message;
		if (result.success) await show(idea.id);
	}

	function startNew() {
		clearTimeout(timer);
		idea = null;
		text = '';
		errorMessage = '';
		loadList();
	}

	onMount(() => {
		if (!getMemberToken()) return goto('/signin');
		Promise.all([fetchMe(), loadList()]).then(([result]) => {
			if (result.success) me = result.member;
			isLoading = false;
			const wanted = new URLSearchParams(window.location.search).get('idea');
			if (wanted) show(wanted);
		});
		return () => clearTimeout(timer);
	});
</script>

<svelte:head>
	<title>Ideas - Honking Narwhals</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<div class="form-container">
					<p><a href="/tasks">Tasks</a></p>
					<h2>{idea ? idea.title : 'New idea'}</h2>
					<p><small>Claude is an AI and can be wrong. Mentors can read these chats. Don't type personal details.</small></p>

					{#if idea}
						<p><button type="button" onclick={startNew}>New idea</button> <strong>{STATUS[idea.status]}</strong></p>
						{#each idea.messages as entry}
							<div class="bubble {entry.role}">{entry.body}</div>
						{/each}
						{#if idea.status === 'thinking'}
							<p role="status">Thinking and researching. This can take a minute or two.</p>
							{#if idea.mine}<div class="task-buttons"><button onclick={() => send('')}>Stuck for 5 minutes? Retry</button></div>{/if}
						{/if}
						{#if idea.status === 'error' && idea.mine}
							<div class="task-buttons"><button onclick={() => send('')}>Try again</button></div>
						{/if}
						{#if idea.status === 'asking' && idea.mine}
							<div class="task-buttons">
								{#each idea.choices as choice}
									<button onclick={() => send(choice)}>{choice}</button>
								{/each}
							</div>
						{/if}

						{#if idea.plan && idea.status !== 'thinking'}
							<h3>Action plan</h3>
							<p class="keep-lines">{idea.plan}</p>
							{#if idea.sources.length}
								<h3>Sources</h3>
								<ul>
									{#each idea.sources.filter((url) => url.startsWith('https://') || url.startsWith('http://')) as url}
										<li><a href={url} target="_blank" rel="noopener noreferrer">{url}</a></li>
									{/each}
								</ul>
							{/if}
							<h3>Tasks</h3>
							{#each idea.draft as task, index}
								<div class="student-card">
									<h3>{index + 1}. {task.title}</h3>
									<p>{task.subsystem}{task.skill ? ` - needs ${task.skill}` : ''}{task.hours ? ` - about ${task.hours} h` : ''}</p>
									<p><strong>Done when:</strong> {task.doneWhen}</p>
									<details>
										<summary>Steps and parts</summary>
										{#if task.parts}<p><strong>Parts:</strong> {task.parts}</p>{/if}
										<p class="keep-lines">{task.details}</p>
									</details>
									{#if lead && idea.status === 'ready'}
										<label><input type="checkbox" value={index + 1} bind:group={skip}> Leave this one out</label>
									{/if}
								</div>
							{/each}
							{#if lead && idea.status === 'ready'}
								<div class="task-buttons">
									<button class="primary" onclick={() => review('approve')}>Approve tasks</button>
									<button onclick={() => review('reject')}>Reject</button>
								</div>
							{/if}
						{/if}
					{/if}

					{#if !idea || (idea.mine && ['asking', 'ready', 'rejected'].includes(idea.status))}
						<form class="admin-toolbar" onsubmit={submit}>
							<input aria-label={idea ? 'Your reply' : 'Your idea'} placeholder={idea ? 'Reply or ask for a change' : 'For example: build the intake'} bind:value={text} maxlength="2000" required>
							<button type="submit">{idea ? 'Send' : 'Add'}</button>
						</form>
					{/if}
					{#if errorMessage}<p class="form-error" role="alert">{errorMessage}</p>{/if}

					{#if !idea && ideas.length}
						<h3>{lead ? 'All ideas' : 'My ideas'}</h3>
						{#each ideas as entry (entry.id)}
							<div class="task-buttons">
								<button onclick={() => show(entry.id)}>{entry.title}</button>
								<span>{entry.firstName} - {STATUS[entry.status]}</span>
							</div>
						{/each}
					{/if}
				</div>
			</div>
		</section>
	</main>
{/if}
