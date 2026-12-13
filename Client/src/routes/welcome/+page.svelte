<script>
	import { onMount } from 'svelte';
	import { setPassword } from './welcome.js';

	let token = $state('');
	let password = $state('');
	let repeat = $state('');
	let email = $state('');
	let message = $state('');
	let busy = $state(false);

	async function submit(event) {
		event.preventDefault();
		if (password !== repeat) {
			message = 'The two passwords do not match.';
			return;
		}
		busy = true;
		const result = await setPassword(token, password);
		if (result.success) email = result.email;
		message = result.success ? '' : result.message;
		busy = false;
	}

	onMount(() => {
		token = location.hash.slice(1);
	});
</script>

<svelte:head>
	<title>Set your password - Honking Narwhals</title>
</svelte:head>

<main>
	<section class="content-section">
		<div class="container admin-box">
			<h2>Set your password</h2>
			{#if email}
				<p>Saved. Sign in with {email} and your new password.</p>
				<p><a class="cta-button" href="/signin">Sign in</a></p>
			{:else}
				<form onsubmit={submit}>
					<div class="form-group">
						<label for="password">Password (8 or more characters)</label>
						<input type="password" id="password" bind:value={password} autocomplete="new-password" minlength="8" required>
					</div>
					<div class="form-group">
						<label for="repeat">Password again</label>
						<input type="password" id="repeat" bind:value={repeat} autocomplete="new-password" required>
					</div>
					<button type="submit" class="cta-button" disabled={busy || !token}>Save</button>
				</form>
				{#if message}<p class="form-error" role="alert">{message}</p>{/if}
			{/if}
		</div>
	</section>
</main>
