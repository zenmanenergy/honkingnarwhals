<script>
	import { submitMentor } from './mentorSignup.js';

	let form = $state({ firstName: '', lastName: '', email: '', phone: '', password: '' });
	let repeat = $state('');
	let busy = $state(false);
	let saved = $state(false);
	let errorMessage = $state('');

	async function submit(event) {
		event.preventDefault();
		if (form.password !== repeat) {
			errorMessage = 'The two passwords do not match.';
			return;
		}
		busy = true;
		errorMessage = await submitMentor(form);
		saved = !errorMessage;
		busy = false;
	}
</script>

<svelte:head>
	<title>Mentor Account - Honking Narwhals</title>
</svelte:head>

<main>
	<section class="content-section">
		<div class="container admin-box">
			<h2>Mentor Account</h2>
			{#if saved}
				<p role="status">Thanks. Once it is approved, <a href="/signin">sign in</a> with your email and the password you chose.</p>
			{:else}
				<form onsubmit={submit}>
					<div class="form-group">
						<label for="firstName">First name</label>
						<input id="firstName" bind:value={form.firstName} maxlength="100" autocomplete="given-name" required>
					</div>
					<div class="form-group">
						<label for="lastName">Last name</label>
						<input id="lastName" bind:value={form.lastName} maxlength="100" autocomplete="family-name" required>
					</div>
					<div class="form-group">
						<label for="email">Email</label>
						<input type="email" id="email" bind:value={form.email} maxlength="255" autocomplete="email" required>
					</div>
					<div class="form-group">
						<label for="phone">Phone</label>
						<input type="tel" id="phone" bind:value={form.phone} maxlength="30" autocomplete="tel" required>
					</div>
					<div class="form-group">
						<label for="password">Choose a password (8 or more characters)</label>
						<input type="password" id="password" bind:value={form.password} autocomplete="new-password" minlength="8" required>
					</div>
					<div class="form-group">
						<label for="repeat">Password again</label>
						<input type="password" id="repeat" bind:value={repeat} autocomplete="new-password" required>
					</div>
					{#if errorMessage}<p class="form-error" role="alert">{errorMessage}</p>{/if}
					<button type="submit" class="cta-button" disabled={busy}>Create account</button>
				</form>
			{/if}
		</div>
	</section>
</main>
