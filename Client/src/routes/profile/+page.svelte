<script>
	import { working } from '$lib/busy.svelte.js';
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import Avatar from '$lib/Avatar.svelte';
	import { getMemberToken } from '$lib/memberSession.js';
	import { addParent, cancelRequest, changePassword, fetchProfile, removeParent, removePicture, saveDetails, savePicture, shrink } from './profile.js';

	let isLoading = $state(true);
	let profile = $state(null);
	const blankParent = () => ({ firstName: '', lastName: '', email: '', phone: '' });
	// What is typed in the boxes, kept apart from what is saved.
	let form = $state({ firstName: '', lastName: '', email: '', phone: '', address: '', age: '', school: '', password: '' });
	let parent = $state(blankParent());
	let adding = $state(false);
	const newEmail = $derived(!!profile && form.email.trim().toLowerCase() !== profile.person.email.toLowerCase());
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
			const { firstName, lastName, email, phone, address, age, school } = result.person;
			form = { firstName, lastName, email, phone, address, age: age ?? '', school, password: '' };
		} else say('page', result, '');
	}

	async function choose(event) {
		const input = event.currentTarget;
		const file = input.files[0];
		if (!file) return;
		busy = true;
		try {
			const result = await savePicture(await working(() => shrink(file)));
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
		const result = await saveDetails({ ...form, age: form.age ?? '' });
		if (result.success) await load();
		say('details', result, 'Saved.');
	}

	async function askToAdd(event) {
		event.preventDefault();
		const result = await addParent(parent);
		if (result.success) {
			parent = blankParent();
			adding = false;
			await load();
		}
		say('family', result, 'Sent to a mentor to approve.');
	}

	async function askToRemove(one) {
		if (!confirm(`Ask a mentor to remove ${one.name}?`)) return;
		const result = await removeParent(one.id);
		if (result.success) await load();
		say('family', result, 'Sent to a mentor to approve.');
	}

	async function cancel(id) {
		const result = await cancelRequest(id);
		if (result.success) await load();
		say('family', result, 'Cancelled.');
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
						<form onsubmit={details}>
							<div class="form-group">
								<label for="firstName">First name</label>
								<input id="firstName" bind:value={form.firstName} maxlength="100" autocomplete="given-name" required>
							</div>
							<div class="form-group">
								<label for="lastName">Last name</label>
								<input id="lastName" bind:value={form.lastName} maxlength="100" autocomplete="family-name" required>
							</div>
							<div class="form-group">
								<label for="email">Email (you sign in with this)</label>
								<input type="email" id="email" bind:value={form.email} maxlength="255" autocomplete="email" required>
							</div>
							{#if newEmail}
								<div class="form-group">
									<label for="confirm">Your password, to change your email</label>
									<input type="password" id="confirm" bind:value={form.password} autocomplete="current-password" required>
								</div>
							{/if}
							<div class="form-group">
								<label for="phone">Phone</label>
								<input type="tel" id="phone" bind:value={form.phone} maxlength="30" autocomplete="tel">
							</div>
							<div class="form-group">
								<label for="address">Address</label>
								<input id="address" bind:value={form.address} maxlength="300" autocomplete="street-address">
							</div>
							{#if person.isStudent}
								<div class="form-group">
									<label for="age">Age</label>
									<input type="number" id="age" bind:value={form.age} min="1" max="120">
								</div>
								<div class="form-group">
									<label for="school">School</label>
									<input type="text" id="school" bind:value={form.school} maxlength="200">
								</div>
							{/if}
							<div class="task-buttons"><button type="submit">Save details</button></div>
						</form>
						{@render note('details')}

						{#if profile.children.length}
							<h3>My students</h3>
							<p>{profile.children.join(', ')}</p>
						{/if}

						{#if person.isStudent || profile.parents.length}
							<h3>My parents</h3>
							{#each profile.parents as one (one.id)}
								<p class="picture-row"><span>{one.name}</span>
									{#if person.isStudent}<button type="button" onclick={() => askToRemove(one)}>Remove</button>{/if}
								</p>
							{/each}
							{#each profile.requests as request (request.id)}
								<p class="picture-row"><span>Waiting for a mentor: {request.kind === 'add' ? 'add' : 'remove'} {request.name}</span>
									<button type="button" onclick={() => cancel(request.id)}>Cancel</button>
								</p>
							{/each}
							{#if person.isStudent}
								<p><small>A mentor approves changes. Each parent edits their own details when they sign in.</small></p>
								{#if adding}
									<form onsubmit={askToAdd}>
										<div class="form-group"><label for="parentFirst">Parent's first name</label><input id="parentFirst" bind:value={parent.firstName} maxlength="100" required></div>
										<div class="form-group"><label for="parentLast">Parent's last name</label><input id="parentLast" bind:value={parent.lastName} maxlength="100" required></div>
										<div class="form-group"><label for="parentEmail">Parent's email</label><input type="email" id="parentEmail" bind:value={parent.email} maxlength="255" required></div>
										<div class="form-group"><label for="parentPhone">Parent's phone</label><input type="tel" id="parentPhone" bind:value={parent.phone} maxlength="30"></div>
										<div class="task-buttons"><button type="submit">Send</button><button type="button" onclick={() => (adding = false)}>Cancel</button></div>
									</form>
								{:else}
									<div class="task-buttons"><button type="button" onclick={() => (adding = true)}>Add a parent</button></div>
								{/if}
							{/if}
							{@render note('family')}
						{/if}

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
