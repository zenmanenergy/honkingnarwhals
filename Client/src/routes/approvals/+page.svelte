<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { getMemberToken } from '$lib/memberSession.js';
	import { getToken } from '$lib/session.js';
	import { approve, fetchSignups, mailHref, makeLink, reject, textHref } from './approvals.js';

	let isLoading = $state(true);
	let signups = $state([]);
	let noPassword = $state([]);
	let links = $state({});
	let busy = $state(false);
	let errorMessage = $state('');

	async function load() {
		const result = await fetchSignups();
		if (result.success) {
			signups = result.signups;
			noPassword = result.noPassword;
		} else errorMessage = result.message;
	}

	async function decide(action, signup) {
		if (action === reject && !confirm(`Reject ${signup.people[0].name}? The form is thrown away.`)) return;
		errorMessage = '';
		busy = true;
		const result = await action(signup.id);
		if (!result.success) errorMessage = result.message;
		await load();
		busy = false;
	}

	async function getLink(person) {
		errorMessage = '';
		const result = await makeLink(person.id);
		if (result.success) links[person.id] = result.link;
		else errorMessage = result.message;
	}

	onMount(() => {
		if (!getMemberToken() && !getToken()) return goto('/signin');
		load().then(() => (isLoading = false));
	});
</script>

<svelte:head>
	<title>Sign-ups - Honking Narwhals</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<h2>Waiting for approval ({signups.length})</h2>
				{#if errorMessage}<p class="form-error" role="alert">{errorMessage}</p>{/if}
				{#each signups as signup (signup.id)}
					<div class="student-card">
						<p><small>Age {signup.age} - {signup.school}</small></p>
						{#each signup.people as person}
							<p><strong>{person.role}: {person.name}</strong><br>{person.email} {person.phone}
								{#if person.existing}<br><strong>Already on the site. Check this is really them before approving.</strong>{/if}
							</p>
						{/each}
						<div class="task-buttons">
							<button class="primary" disabled={busy} onclick={() => decide(approve, signup)}>Approve</button>
							<button disabled={busy} onclick={() => decide(reject, signup)}>Reject</button>
						</div>
					</div>
				{:else}
					<p>Nothing is waiting.</p>
				{/each}

				{#if noPassword.length}
					<h3>Needs a password</h3>
					<p>Send each person their own link. It works once, for 14 days. Check the number or address first.</p>
					{#each noPassword as person (person.id)}
						<div class="student-card">
							<p><strong>{person.firstName} {person.lastName}</strong><br>{person.email} {person.phone}</p>
							<div class="task-buttons">
								{#if links[person.id]}
									{#if person.phone}<a class="cta-button" href={textHref(person.phone, links[person.id])}>Text it</a>{/if}
									<a class="cta-button" href={mailHref(person.email, links[person.id])}>Email it</a>
									<button onclick={() => navigator.clipboard.writeText(links[person.id])}>Copy</button>
								{:else}
									<button onclick={() => getLink(person)}>Make link</button>
								{/if}
							</div>
						</div>
					{/each}
				{/if}
			</div>
		</section>
	</main>
{/if}
