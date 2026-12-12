<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { getToken } from '$lib/session.js';
	import { login } from './login.js';

	let isLoading = $state(true);
	let errorMessage = $state('');

	async function submit(event) {
		event.preventDefault();
		errorMessage = await login(event.currentTarget);
		if (!errorMessage) goto('/admin/users');
	}

	onMount(() => {
		if (getToken()) goto('/admin/users');
		isLoading = false;
	});
</script>

<svelte:head>
	<title>Admin Login - Honking Narwhals</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container admin-box">
				<h2>Admin Login</h2>
				<form onsubmit={submit}>
					<div class="form-group">
						<label for="email">Email</label>
						<input type="email" id="email" name="email" autocomplete="username" required>
					</div>
					<div class="form-group">
						<label for="password">Password</label>
						<input type="password" id="password" name="password" autocomplete="current-password" required>
					</div>
					{#if errorMessage}
						<p class="form-error" role="alert">{errorMessage}</p>
					{/if}
					<button type="submit" class="cta-button">Log In</button>
				</form>
			</div>
		</section>
	</main>
{/if}
