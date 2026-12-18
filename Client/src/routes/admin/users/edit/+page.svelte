<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { deleteUser, emptyUser, fetchUser, findUsers, linkUsers, resetPassword, saveUser, unlinkUsers } from './edit.js';

	let isLoading = $state(true);
	let user = $state(emptyUser());
	// The roles as saved, which decide what can be linked.
	let saved = $state(emptyUser());
	let parents = $state([]);
	let children = $state([]);
	let password = $state('');
	let message = $state('');
	let errorMessage = $state('');
	let linkSearch = $state('');
	let linkRole = $state('parent');
	let matches = $state([]);
	let skillList = $state([]);

	async function load(id) {
		const result = await fetchUser(id);
		if (result.success) {
			user = result.user;
			saved = { ...result.user };
			skillList = result.skillList;
			parents = result.parents;
			children = result.children;
			linkRole = saved.isStudent ? 'parent' : 'student';
		} else {
			errorMessage = result.message;
		}
		isLoading = false;
	}

	function show(result) {
		errorMessage = result.success ? '' : result.message;
		return result.success;
	}

	async function save(event) {
		event.preventDefault();
		message = '';
		const result = await saveUser(user, password);
		if (!show(result)) return;
		password = '';
		message = 'Saved.';
		await goto(`/admin/users/edit?id=${result.id}`, { replaceState: true, keepFocus: true });
		await load(result.id);
	}

	async function reset() {
		if (!confirm(`Set ${saved.firstName}'s password to "password"? They must choose a new one when they sign in.`)) return;
		message = '';
		const result = await resetPassword(saved.id);
		if (!show(result)) return;
		message = `Password is now "${result.password}". They choose their own when they sign in.`;
	}

	async function remove() {
		if (!confirm(`Delete ${saved.firstName} ${saved.lastName}? This cannot be undone.`)) return;
		if (show(await deleteUser(saved.id))) goto('/admin/users');
	}

	async function search(event) {
		event.preventDefault();
		const result = await findUsers(linkSearch, linkRole);
		if (show(result)) matches = result.users.filter((match) => match.id !== saved.id);
	}

	async function link(otherId) {
		const result = linkRole === 'parent' ? await linkUsers(otherId, saved.id) : await linkUsers(saved.id, otherId);
		if (!show(result)) return;
		matches = [];
		linkSearch = '';
		await load(saved.id);
	}

	async function unlink(parentId, studentId) {
		if (show(await unlinkUsers(parentId, studentId))) await load(saved.id);
	}

	onMount(() => {
		const id = page.url.searchParams.get('id');
		if (id) load(id);
		else isLoading = false;
	});
</script>

<svelte:head>
	<title>Edit User - Honking Narwhals Admin</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<div class="form-container">
					<p><a href="/admin/users">Back to all users</a></p>
					<h2>{saved.id ? `${saved.firstName} ${saved.lastName}` : 'Add User'}</h2>

					<form onsubmit={save}>
						<div class="form-row">
							<div class="form-group">
								<label for="firstName">First Name *</label>
								<input id="firstName" bind:value={user.firstName} required>
							</div>
							<div class="form-group">
								<label for="lastName">Last Name *</label>
								<input id="lastName" bind:value={user.lastName} required>
							</div>
						</div>
						<div class="form-row">
							<div class="form-group">
								<label for="email">Email</label>
								<input id="email" type="email" bind:value={user.email} autocomplete="off">
							</div>
							<div class="form-group">
								<label for="phone">Phone</label>
								<input id="phone" type="tel" bind:value={user.phone}>
							</div>
						</div>

						<div class="form-group">
							<label for="address">Address</label>
							<input id="address" bind:value={user.address} maxlength="300">
						</div>

						<fieldset class="role-boxes">
							<legend>Roles</legend>
							<label><input type="checkbox" bind:checked={user.isStudent}> Student</label>
							<label><input type="checkbox" bind:checked={user.isParent}> Parent</label>
							<label><input type="checkbox" bind:checked={user.isMentor}> Mentor</label>
							<label><input type="checkbox" bind:checked={user.isAdmin}> Admin</label>
						</fieldset>

						<fieldset class="role-boxes">
							<legend>Access</legend>
							<label><input type="checkbox" bind:checked={user.canSignIn}> Can sign in</label>
							<label><input type="checkbox" bind:checked={user.isScreened}> Passed Youth Protection screening</label>
						</fieldset>

						{#if user.isStudent}
							<div class="form-row">
								<div class="form-group">
									<label for="age">Age</label>
									<input id="age" type="number" min="1" max="120" bind:value={user.age}>
								</div>
								<div class="form-group">
									<label for="school">School</label>
									<input id="school" bind:value={user.school}>
								</div>
							</div>
						{/if}

						{#if user.isStudent && saved.id}
							<fieldset class="role-boxes">
								<legend>Skill sign-offs</legend>
								{#each skillList as skill}
									<label><input type="checkbox" value={skill} bind:group={user.skills}> {skill}</label>
								{/each}
							</fieldset>
							<fieldset class="role-boxes">
								<legend>Attendance</legend>
								<label><input type="checkbox" bind:checked={user.usuallyFridays}> Usually comes Fridays</label>
							</fieldset>
						{/if}

						{#if user.isAdmin || user.canSignIn}
							<div class="form-group">
								<label for="password">Temporary password (8 or more, leave blank to keep the current one)</label>
								<input id="password" type="text" bind:value={password} autocomplete="off" autocapitalize="off" spellcheck="false">
								<p>Tell them this password. They choose their own the first time they sign in.</p>
							</div>
						{/if}

						{#if errorMessage}
							<p class="form-error" role="alert">{errorMessage}</p>
						{:else if message}
							<p role="status">{message}</p>
						{/if}

						<div class="admin-toolbar">
							<button type="submit">Save</button>
							{#if saved.id && (saved.isAdmin || saved.canSignIn)}
								<button type="button" onclick={reset}>Reset password</button>
							{/if}
							{#if saved.id}
								<button type="button" class="danger" onclick={remove}>Delete</button>
							{/if}
						</div>
					</form>

					{#if saved.id && (saved.isStudent || saved.isParent || parents.length || children.length)}
						<h3>Family</h3>
						{#each parents as parent (parent.id)}
							<p class="family-row">
								Parent: <a href="/admin/users/edit?id={parent.id}" data-sveltekit-reload>{parent.firstName} {parent.lastName}</a>
								<button type="button" onclick={() => unlink(parent.id, saved.id)}>Unlink</button>
							</p>
						{/each}
						{#each children as child (child.id)}
							<p class="family-row">
								Child: <a href="/admin/users/edit?id={child.id}" data-sveltekit-reload>{child.firstName} {child.lastName}</a>
								<button type="button" onclick={() => unlink(saved.id, child.id)}>Unlink</button>
							</p>
						{/each}

						{#if saved.isStudent || saved.isParent}
							<form class="admin-toolbar" onsubmit={search}>
								<input type="search" placeholder="Find someone to link" aria-label="Find someone to link" bind:value={linkSearch}>
								<select aria-label="Link as" bind:value={linkRole} onchange={() => (matches = [])}>
									{#if saved.isStudent}<option value="parent">as a parent</option>{/if}
									{#if saved.isParent}<option value="student">as a child</option>{/if}
								</select>
								<button type="submit">Find</button>
							</form>
							{#each matches as match (match.id)}
								<p class="family-row">
									{match.firstName} {match.lastName} {match.email}
									<button type="button" onclick={() => link(match.id)}>Link</button>
								</p>
							{/each}
						{/if}
					{/if}
				</div>
			</div>
		</section>
	</main>
{/if}
