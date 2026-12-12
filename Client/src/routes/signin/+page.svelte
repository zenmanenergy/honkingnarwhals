<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { setMemberToken } from '$lib/memberSession.js';
	import { requestLink, signIn } from './signin.js';

	// The address is remembered while you switch to your mail for the code.
	const KEY = 'honkingNarwhalsSignIn';

	let isLoading = $state(true);
	let email = $state('');
	let code = $state('');
	let sent = $state(false);
	let busy = $state(false);
	let message = $state('');

	function remember(value) {
		try {
			if (value) localStorage.setItem(KEY, JSON.stringify({ email: value, at: Date.now() }));
			else localStorage.removeItem(KEY);
		} catch { /* storage blocked: the address has to be typed again */ }
	}

	async function send(event) {
		event.preventDefault();
		busy = true;
		const result = await requestLink(email);
		message = result.message;
		if (result.success) {
			sent = true;
			remember(email);
		}
		busy = false;
	}

	async function finish(event) {
		event.preventDefault();
		busy = true;
		const result = await signIn(email, code);
		if (result.success) {
			setMemberToken(result.token);
			remember('');
			goto('/dashboard', { replaceState: true });
		} else {
			message = result.message;
			code = '';
		}
		busy = false;
	}

	function startOver() {
		sent = false;
		code = '';
		message = '';
		remember('');
	}

	onMount(() => {
		try {
			const saved = JSON.parse(localStorage.getItem(KEY) ?? 'null');
			if (saved && Date.now() - saved.at < 15 * 60000) {
				email = saved.email;
				sent = true;
			}
		} catch { /* nothing saved */ }
		isLoading = false;
	});
</script>

<svelte:head>
	<title>Sign In - Honking Narwhals</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container admin-box">
				<h2>Team Sign In</h2>
				{#if sent}
					<form onsubmit={finish}>
						<p>Type the 6-digit code emailed to {email}.</p>
						<div class="form-group">
							<label for="code">Code</label>
							<input id="code" class="code-input" bind:value={code} inputmode="numeric" autocomplete="one-time-code" pattern="[0-9 ]*" maxlength="7" required>
						</div>
						<button type="submit" class="cta-button" disabled={busy}>Sign in</button>
					</form>
					<p><button type="button" class="link-button" onclick={startOver}>Use another email or get a new code</button></p>
				{:else}
					<form onsubmit={send}>
						<div class="form-group">
							<label for="email">Your email</label>
							<input type="email" id="email" bind:value={email} autocomplete="email" required>
						</div>
						<button type="submit" class="cta-button" disabled={busy}>Email me a code</button>
					</form>
				{/if}
				{#if message}
					<p role="status">{message}</p>
				{/if}
				<p><a href="/install">Get the app on your phone</a></p>
				<p><a href="/admin">Admin sign in</a></p>
			</div>
		</section>
	</main>
{/if}
