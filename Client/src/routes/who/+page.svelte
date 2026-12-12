<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { getMemberToken } from '$lib/memberSession.js';
	import { STATES, fetchWho, isReady, sendCheck, sendReminder, when } from './who.js';

	const GROUPS = [['parent', 'Parents'], ['student', 'Students'], ['mentor', 'Mentors']];

	let isLoading = $state(true);
	let people = $state([]);
	let busy = $state(false);
	let message = $state('');
	let errorMessage = $state('');

	// Those who need chasing come first.
	const group = (role) => people.filter((person) => person.role === role).sort((a, b) => isReady(a) - isReady(b));
	const count = (role) => group(role).filter(isReady).length;

	async function load() {
		const result = await fetchWho();
		if (result.success) people = result.people;
		else errorMessage = result.message;
	}

	async function run(action) {
		busy = true;
		errorMessage = '';
		const result = await action();
		message = result.success ? result.message : '';
		if (!result.success) errorMessage = result.message;
		await load();
		busy = false;
	}

	onMount(() => {
		if (!getMemberToken()) return goto('/signin');
		load().then(() => (isLoading = false));
	});
</script>

<svelte:head>
	<title>Who has the app - Honking Narwhals</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<h2>Who has the app</h2>
				{#if people.length}
					<div class="task-buttons">
						<button type="button" disabled={busy} onclick={() => run(sendReminder)}>Email the steps to everyone not set up</button>
						<button type="button" disabled={busy} onclick={() => run(() => sendCheck('all'))}>Send everyone a check</button>
					</div>
				{/if}
				{#if message}<p role="status">{message}</p>{/if}
				{#if errorMessage}<p class="form-error" role="alert">{errorMessage}</p>{/if}

				{#each GROUPS as [role, title] (role)}
					{#if group(role).length}
						<h3>{title}: {count(role)} of {group(role).length} can be notified</h3>
						{#each group(role) as person (person.id)}
							<div class="who-row" class:missing={!isReady(person)}>
								<strong>{person.name}</strong>
								<span>{STATES[person.state]}</span>
								{#if person.parent === 'no app'}<span class="form-error">No parent has the app</span>{/if}
								{#if person.parent === 'not linked'}<span class="form-error">No parent linked</span>{/if}
								{#if role === 'mentor' && !person.screened}<span>Not marked as screened</span>{/if}
								{#if person.confirmedAt}<small>Tapped a check {when(person.confirmedAt)}</small>
								{:else if person.askedAt}<small>Check sent {when(person.askedAt)}, no tap yet</small>{/if}
								{#if person.openedAt}<small>Last opened {when(person.openedAt)}</small>{/if}
								{#if isReady(person)}<button type="button" class="link-button" disabled={busy} onclick={() => run(() => sendCheck(person.id))}>Send check</button>{/if}
							</div>
						{/each}
					{/if}
				{/each}
			</div>
		</section>
	</main>
{/if}
