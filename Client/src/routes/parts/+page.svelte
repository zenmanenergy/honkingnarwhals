<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { getMemberToken } from '$lib/memberSession.js';
	import { fetchMe, fetchParts, savePart } from './parts.js';

	let isLoading = $state(true);
	let me = $state(null);
	let parts = $state([]);
	let name = $state('');
	let quantity = $state(1);
	let reason = $state('');
	let taskId = '';
	let errorMessage = $state('');

	const lead = $derived(Boolean(me?.isMentor || me?.isAdmin));
	const LABEL = { needed: 'Needed', ordered: 'Ordered', arrived: 'Arrived' };

	async function load() {
		const result = await fetchParts();
		if (result.success) parts = result.parts;
		else errorMessage = result.message;
	}

	async function run(fields) {
		errorMessage = '';
		const result = await savePart(fields);
		if (!result.success) errorMessage = result.message;
		await load();
		return result.success;
	}

	async function request(event) {
		event.preventDefault();
		if (await run({ action: 'request', name, quantity, reason, taskId })) {
			name = '';
			quantity = 1;
			reason = '';
			taskId = '';
		}
	}

	onMount(() => {
		if (!getMemberToken()) return goto('/signin');
		taskId = new URLSearchParams(window.location.search).get('task') ?? '';
		Promise.all([fetchMe(), load()]).then(([result]) => {
			if (result.success) me = result.member;
			isLoading = false;
		});
	});
</script>

<svelte:head>
	<title>Parts - Honking Narwhals</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<h2>Parts</h2>
				<p><a href="/tasks">Tasks</a></p>
				<form class="admin-toolbar" onsubmit={request}>
					<input aria-label="Part" placeholder="Part needed" bind:value={name} maxlength="200" required>
					<input type="number" aria-label="How many" min="1" max="1000" bind:value={quantity} required>
					<input aria-label="What for" placeholder="What for" bind:value={reason} maxlength="500">
					<button type="submit">Ask for it</button>
				</form>
				{#if errorMessage}<p class="form-error" role="alert">{errorMessage}</p>{/if}

				{#each parts as part (part.id)}
					<div class="student-card">
						<h3>{part.name} x{part.quantity}</h3>
						<p><strong>{LABEL[part.status]}</strong>{part.firstName ? ` - asked by ${part.firstName}` : ''}{part.task ? ` - for ${part.task}` : ''}</p>
						{#if part.reason}<p>{part.reason}</p>{/if}
						{#if lead && part.status !== 'arrived'}
							<div class="task-buttons">
								{#if part.status === 'needed'}
									<button onclick={() => run({ action: 'ordered', id: part.id })}>Ordered</button>
								{/if}
								<button onclick={() => run({ action: 'arrived', id: part.id })}>Arrived</button>
								<button onclick={() => confirm(`Drop "${part.name}"?`) && run({ action: 'dropped', id: part.id })}>Drop</button>
							</div>
						{/if}
					</div>
				{:else}
					<p>No parts on the list.</p>
				{/each}
			</div>
		</section>
	</main>
{/if}
