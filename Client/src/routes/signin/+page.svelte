<script>
	import { goto } from '$app/navigation';
	import { clearMemberToken, setMemberToken } from '$lib/memberSession.js';
	import { clearToken, setToken } from '$lib/session.js';
	import { offerAgain } from '$lib/push.js';
	import { signIn } from './signin.js';

	let email = $state('');
	let password = $state('');
	let newPassword = $state('');
	let repeat = $state('');
	let mustChange = $state(false);
	let busy = $state(false);
	let message = $state('');

	async function submit(event) {
		event.preventDefault();
		if (mustChange && newPassword !== repeat) {
			message = 'The two new passwords do not match.';
			return;
		}
		busy = true;
		const result = await signIn(email, password, mustChange ? newPassword : '');
		if (result.success) {
			if (result.admin) {
				clearMemberToken();
				setToken(result.token);
			} else {
				clearToken();
				setMemberToken(result.token);
			}
			offerAgain();
			goto('/dashboard', { replaceState: true });
		} else {
			message = result.message;
			mustChange = !!result.mustChange;
		}
		busy = false;
	}
</script>

<svelte:head>
	<title>Sign In - Honking Narwhals</title>
</svelte:head>

<main>
	<section class="content-section">
		<div class="container admin-box">
			<h2>Team Sign In</h2>
			<form onsubmit={submit}>
				<div class="form-group">
					<label for="email">Email</label>
					<input type="email" id="email" bind:value={email} autocomplete="username" readonly={mustChange} required>
				</div>
				<div class="form-group">
					<label for="password">{mustChange ? 'Temporary password' : 'Password'}</label>
					<input type="password" id="password" bind:value={password} autocomplete="current-password" readonly={mustChange} required>
				</div>
				{#if mustChange}
					<div class="form-group">
						<label for="newPassword">New password (8 or more characters)</label>
						<input type="password" id="newPassword" bind:value={newPassword} autocomplete="new-password" minlength="8" required>
					</div>
					<div class="form-group">
						<label for="repeat">New password again</label>
						<input type="password" id="repeat" bind:value={repeat} autocomplete="new-password" required>
					</div>
				{/if}
				<button type="submit" class="cta-button" disabled={busy}>{mustChange ? 'Save and sign in' : 'Sign in'}</button>
			</form>
			{#if message}
				<p role="status">{message}</p>
			{/if}
			<p>New student? <a href="/student-info">Create an account</a></p>
			<p>New mentor? <a href="/mentor-signup">Create a mentor account</a></p>
			<p>Forgot your password? Ask a mentor for a new temporary one.</p>
			<p><a href="/install">Get the app on your phone</a></p>
			<p><a href="/admin">Admin sign in</a></p>
		</div>
	</section>
</main>
