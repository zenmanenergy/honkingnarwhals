<script>
	import { onMount } from 'svelte';
	import { getMemberToken } from '$lib/memberSession.js';
	import { detectPhone } from './install.js';

	// Where the Share button usually is, by iPhone browser.
	const WHERE = {
		Safari: 'at the bottom of the screen. If you do not see it, tap the three dots first.',
		Chrome: 'at the right end of the address bar.',
		Firefox: 'in the menu.',
		Edge: 'in the menu.'
	};

	let phone = $state({ system: '', browser: '' });
	let installEvent = $state(null);
	let signedIn = $state(false);

	async function install() {
		const event = installEvent;
		installEvent = null;
		window.installOffer = null;
		await event.prompt();
	}

	onMount(() => {
		phone = detectPhone();
		signedIn = getMemberToken() !== '';
		// Android browsers that can install the app hand us the button to do it (caught in app.html).
		const offer = () => (installEvent = window.installOffer ?? null);
		offer();
		window.addEventListener('installoffer', offer);
		return () => window.removeEventListener('installoffer', offer);
	});
</script>

<svelte:head>
	<title>Get the app - Honking Narwhals</title>
</svelte:head>

<main>
	<section class="content-section">
		<div class="container admin-box">
			<h2>Get the Narwhals app</h2>
			{#if signedIn && (phone.system === 'ios' || phone.system === 'android')}
				<p><strong>One more step. On a phone or tablet, the team pages only open in the Home Screen app.</strong></p>
			{/if}

			{#if phone.system === 'installed'}
				<p>You are in the app. Sign in, then turn notifications on.</p>
				<p><a class="cta-button" href="/dashboard">Continue</a></p>
			{:else if phone.system === 'ios'}
				<ol class="steps">
					<li>
						Tap Share
						<svg class="share-icon" viewBox="0 0 24 24" role="img" aria-label="square with an arrow pointing up">
							<path d="M7 10H5v11h14V10h-2M12 15V3M8 7l4-4 4 4" fill="none" stroke="currentColor" stroke-width="2" />
						</svg>
						- {WHERE[phone.browser]}
					</li>
					<li>Scroll down and tap Add to Home Screen, then Add.</li>
					<li>Open Narwhals from your Home Screen and sign in.</li>
					<li>When it asks, turn on notifications.</li>
				</ol>
				<p><small>No Add to Home Screen? Open honkingnarwhals.com/install in Safari instead. Notifications need iOS 16.4 or newer.</small></p>
			{:else if phone.system === 'android'}
				{#if installEvent}
					<p><button type="button" class="cta-button" onclick={install}>Install the app</button></p>
				{/if}
				<ol class="steps">
					<li>{installEvent ? 'Or open' : 'Open'} the browser menu and tap Add to Home screen or Install app.</li>
					<li>Open Narwhals from your Home screen and sign in.</li>
					<li>When it asks, turn on notifications.</li>
				</ol>
			{:else if phone.system === 'computer'}
				<p>Point your phone camera at this code.</p>
				<img class="qr" src="/install-qr.png" alt="QR code for honkingnarwhals.com/install">
				<p><a href="/install-sheet.pdf" target="_blank" rel="noopener">Printable sheet (PDF)</a></p>
				<p><a href="/signin">Sign in on this computer</a></p>
			{/if}
		</div>
	</section>
</main>
