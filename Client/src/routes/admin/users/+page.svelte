<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { PAGE_SIZE, fetchUsers, logout, roleNames } from './users.js';

	let isLoading = $state(true);
	let users = $state([]);
	let total = $state(0);
	let offset = $state(0);
	let search = $state('');
	let role = $state('');
	let errorMessage = $state('');

	async function load(newOffset) {
		const result = await fetchUsers(search, role, newOffset);
		errorMessage = result.success ? '' : result.message;
		users = result.users ?? [];
		total = result.total ?? 0;
		offset = newOffset;
		isLoading = false;
	}

	function runSearch(event) {
		event.preventDefault();
		load(0);
	}

	async function signOut() {
		await logout();
		goto('/admin');
	}

	onMount(() => {
		load(0);
	});
</script>

<svelte:head>
	<title>Users - Honking Narwhals Admin</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<h2>Users ({total})</h2>
				<form class="admin-toolbar" onsubmit={runSearch}>
					<input type="search" placeholder="Search name, email or school" aria-label="Search" bind:value={search}>
					<select aria-label="Role" bind:value={role} onchange={() => load(0)}>
						<option value="">Everyone</option>
						<option value="student">Students</option>
						<option value="parent">Parents</option>
						<option value="mentor">Mentors</option>
						<option value="admin">Admins</option>
					</select>
					<button type="submit">Search</button>
					<button type="button" onclick={() => goto('/admin/users/edit')}>Add User</button>
					<button type="button" onclick={() => goto('/approvals')}>Sign-ups</button>
					<button type="button" onclick={() => goto('/calendar')}>Calendar</button>
					<button type="button" onclick={signOut}>Log Out</button>
				</form>

				{#if errorMessage}
					<p class="form-error" role="alert">{errorMessage}</p>
				{:else if users.length === 0}
					<p>No users found.</p>
				{/if}

				{#each users as user (user.id)}
					<div class="student-card">
						<h3><a href="/admin/users/edit?id={user.id}">{user.firstName} {user.lastName}</a></h3>
						<p>{roleNames(user)}{user.canSignIn ? '' : ' - cannot sign in yet'}</p>
						<p>{user.email} {user.phone}</p>
					</div>
				{/each}

				<div class="pager">
					<button onclick={() => load(offset - PAGE_SIZE)} disabled={offset === 0}>Previous</button>
					<button onclick={() => load(offset + PAGE_SIZE)} disabled={offset + PAGE_SIZE >= total}>Next</button>
				</div>
			</div>
		</section>
	</main>
{/if}
