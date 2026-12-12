<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { getMemberToken } from '$lib/memberSession.js';
	import { APPLY_LABEL, applySuggestion, fetchReview, startReview } from './review.js';

	let isLoading = $state(true);
	let review = $state({ state: '', at: '', suggestions: [] });
	let errorMessage = $state('');
	let timer;

	function detail(entry) {
		const action = JSON.parse(entry.action);
		if (entry.kind === 'due') return `Due ${action.due}`;
		if (entry.kind === 'meeting') return `${action.title}: ${action.start.replace('T', ' ')} to ${action.end.slice(11)}`;
		if (entry.kind === 'add_task') return [action.title, action.details].filter(Boolean).join(' - ');
		return '';
	}

	async function load() {
		clearTimeout(timer);
		const result = await fetchReview();
		if (result.success) {
			review = result;
			if (result.state === 'thinking') timer = setTimeout(load, 3000);
		} else {
			errorMessage = result.message;
		}
		isLoading = false;
	}

	async function run(action) {
		errorMessage = '';
		const result = await action;
		if (!result.success) errorMessage = result.message;
		await load();
	}

	onMount(() => {
		if (!getMemberToken()) return goto('/signin');
		load();
		return () => clearTimeout(timer);
	});
</script>

<svelte:head>
	<title>Suggestions - Honking Narwhals</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<h2>Claude's suggestions</h2>
				<p><a href="/tasks">Tasks</a> - <a href="/calendar">Calendar</a></p>
				{#if errorMessage}<p class="form-error" role="alert">{errorMessage}</p>{/if}

				{#if review.state === 'thinking'}
					<p role="status">Claude is reading the schedule and tasks.</p>
				{:else}
					<div class="task-buttons">
						<button class="primary" onclick={() => run(startReview())}>Review now</button>
						{#if review.at}<span>Last run {review.at.replace('T', ' ')}</span>{/if}
					</div>
					{#if review.state === 'error'}<p class="form-error">The last review failed. Try again.</p>{/if}
					{#if review.state === 'ready' && !review.suggestions.length}<p>Nothing to change right now.</p>{/if}

					{#each review.suggestions as entry (entry.id)}
						<div class="student-card">
							<h3>{entry.title}</h3>
							<p>{entry.reason}</p>
							{#if detail(entry)}<p class="keep-lines"><strong>{detail(entry)}</strong></p>{/if}
							{#if entry.status === 'new'}
								<div class="task-buttons">
									{#if APPLY_LABEL[entry.kind]}
										<button class="primary" onclick={() => run(applySuggestion(entry.id, 'apply'))}>{APPLY_LABEL[entry.kind]}</button>
									{/if}
									<button onclick={() => run(applySuggestion(entry.id, 'dismiss'))}>Dismiss</button>
								</div>
							{:else}
								<p><small>{entry.status === 'applied' ? 'Applied' : 'Dismissed'}</small></p>
							{/if}
						</div>
					{/each}
				{/if}
			</div>
		</section>
	</main>
{/if}
