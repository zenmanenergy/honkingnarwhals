<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import Avatar from '$lib/Avatar.svelte';
	import { getMemberToken } from '$lib/memberSession.js';
	import { changePassword, fetchProfile, removePicture, saveDetails, savePicture, shrink } from './profile.js';

	let isLoading = $state(true);
	let profile = $state(null);
	let phone = $state('');
	let school = $state('');
	let current = $state('');
	let password = $state('');
	let repeat = $state('');
	let busy = $state(false);
	// Which part of the page the last message belongs to.
	let message = $state({ part: '', text: '', failed: false });

	const person = $derived(profile?.person);
	const name = $derived(person ? `${person.firstName} ${person.lastName}` : '');
	const roles = $derived(person ? [['isStudent', 'Student'], ['isParent', 'Parent'], ['isMentor', 'Mentor'], ['isAdmin', 'Admin']].filter(([key]) => person[key]).map(([, label]) => label).join(', ') : '');

	const say = (part, result, done) => (message = { part, text: result.success ? done : result.message, failed: !result.success });

	async function load() {
		const result = await fetchProfile();
		if (result.success) {
			profile = result;
			phone = result.person.phone;
			school = result.person.school;
		} else say('page', result, '');
	}

	async function choose(event) {
		const input = event.currentTarget;
		const file = input.files[0];
		if (!file) return;
		busy = true;
		try {
			const result = await savePicture(await shrink(file));
			if (result.success) await load();
			say('picture', result, 'Picture saved.');
		} catch (error) {
			console.error(error);
			say('picture', { success: false, message: 'That picture could not be opened. Try another one.' }, '');
		}
		input.value = '';
		busy = false;
	}

	async function remove() {
		const result = await removePicture();
		if (result.success) await load();
		say('picture', result, 'Picture removed.');
	}

	async function details(event) {
		event.preventDefault();
		say('details', await saveDetails(phone, school), 'Saved.');
	}

	async function changeIt(event) {
		event.preventDefault();
		if (password !== repeat) {
			say('password', { success: false, message: 'The two new passwords do not match.' }, '');
			return;
		}
		const result = await changePassword(current, password);
		if (result.success) current = password = repeat = '';
		say('password', result, 'Password changed.');
	}

	onMount(() => {
		if (!getMemberToken()) return goto('/signin');
		load().then(() => (isLoading = false));
	});
</script>

<svelte:head>
	<title>My profile - Honking Narwhals</title>
</svelte:head>

{#snippet note(part)}
	{#if message.part === part && message.text}<p class={message.failed ? 'form-error' : ''} role="status">{message.text}</p>{/if}
{/snippet}

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<div class="form-container">
					<h2>My profile</h2>
					{@render note('page')}
					{#if profile}
						<div class="profile-head">
							<Avatar id={person.id} {name} image={profile.picture} size={96} />
							<p><strong>{name}</strong><br>{roles}</p>
						</div>

						<div class="form-group">
							<label for="picture">{profile.picture ? 'Change picture' : 'Add a picture'}</label>
							<input type="file" id="picture" accept="image/*" disabled={busy} onchange={choose}>
							<p><small>Shown beside your chat messages. A drawing, your robot or a pet is fine. Mentors can see and remove pictures.</small></p>
						</div>
						{#if profile.picture}<div class="task-buttons"><button onclick={remove}>Remove picture</button></div>{/if}
						{@render note('picture')}

						<h3>My details</h3>
						<p><strong>Email:</strong> {person.email}</p>
						{#if person.age}<p><strong>Age:</strong> {person.age}</p>{/if}
						{#if profile.parents.length}<p><strong>Parents:</strong> {profile.parents.join(', ')}</p>{/if}
						{#if profile.children.length}<p><strong>Students:</strong> {profile.children.join(', ')}</p>{/if}
						<p><small>Ask a mentor to correct your name, email or family.</small></p>
						<form onsubmit={details}>
							<div class="form-group">
								<label for="phone">Phone</label>
								<input type="tel" id="phone" bind:value={phone} maxlength="30" autocomplete="tel">
							</div>
							{#if person.isStudent}
								<div class="form-group">
									<label for="school">School</label>
									<input type="text" id="school" bind:value={school} maxlength="200">
								</div>
							{/if}
							<div class="task-buttons"><button type="submit">Save details</button></div>
						</form>
						{@render note('details')}

						<h3>Change password</h3>
						<form onsubmit={changeIt}>
							<div class="form-group">
								<label for="current">Current password</label>
								<input type="password" id="current" bind:value={current} autocomplete="current-password" required>
							</div>
							<div class="form-group">
								<label for="password">New password (8 or more characters)</label>
								<input type="password" id="password" bind:value={password} autocomplete="new-password" minlength="8" required>
							</div>
							<div class="form-group">
								<label for="repeat">New password again</label>
								<input type="password" id="repeat" bind:value={repeat} autocomplete="new-password" required>
							</div>
							<div class="task-buttons"><button type="submit">Change password</button></div>
						</form>
						{@render note('password')}

						<p><a href="/alerts">Notification settings</a></p>
						{#if person.isMentor || person.isAdmin}<p><a href="/pictures">Check everyone's chat pictures</a></p>{/if}
					{/if}
				</div>
			</div>
		</section>
	</main>
{/if}
