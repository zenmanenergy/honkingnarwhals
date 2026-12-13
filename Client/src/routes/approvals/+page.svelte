<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { getMemberToken } from '$lib/memberSession.js';
	import { getToken } from '$lib/session.js';
	import { approve, approveChange, fetchSignups, mailHref, makeLink, reject, rejectChange, textHref } from './approvals.js';

	let isLoading = $state(true);
	let signups = $state([]);
	let noPassword = $state([]);
	let changes = $state([]);
	let links = $state({});
	let busy = $state(false);
	let copied = $state(false);
	let errorMessage = $state('');

	async function load() {
		const result = await fetchSignups();
		if (result.success) {
			signups = result.signups;
			noPassword = result.noPassword;
			changes = result.changes;
		} else errorMessage = result.message;
	}

	async function decide(action, signup) {
		if (action === reject && !confirm(`Reject ${signup.people[0].name}? The form is thrown away.`)) return;
		if (action === approve && signup.mentor && !confirm(`Make ${signup.people[0].name} a mentor? Mentors can see student information.`)) return;
		errorMessage = '';
		busy = true;
		const result = await action(signup.id);
		if (!result.success) errorMessage = result.message;
		await load();
		busy = false;
	}

	async function decideChange(action, change) {
		errorMessage = '';
		busy = true;
		const result = await action(change.id);
		if (!result.success) errorMessage = result.message;
		await load();
		busy = false;
	}

	async function copyMentorPage() {
		await navigator.clipboard.writeText(`${window.location.origin}/mentor-signup`);
		copied = true;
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
						{#if signup.mentor}
							<p><strong>Asking to be a mentor</strong></p>
						{:else}
							<p><small>Age {signup.age} - {signup.school}</small></p>
						{/if}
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
				<p>New mentor? <button type="button" onclick={copyMentorPage}>{copied ? 'Copied' : 'Copy the mentor sign-up link'}</button></p>

				{#if changes.length}
					<h3>Family changes</h3>
					{#each changes as change (change.id)}
						<div class="student-card">
							<p><strong>{change.student}</strong> asks to {change.kind === 'add' ? 'add' : 'remove'} a parent:<br>
								{change.name}<br>{change.email} {change.phone}
								{#if change.existing}<br><strong>Already on the site. Check this is really them.</strong>{/if}
							</p>
							<div class="task-buttons">
								<button class="primary" disabled={busy} onclick={() => decideChange(approveChange, change)}>Approve</button>
								<button disabled={busy} onclick={() => decideChange(rejectChange, change)}>Reject</button>
							</div>
						</div>
					{/each}
				{/if}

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
