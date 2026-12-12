<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { getMemberToken } from '$lib/memberSession.js';
	import { confirmCheck } from './confirm.js';

	let isLoading = $state(true);
	let done = $state(false);

	onMount(() => {
		if (!getMemberToken()) return goto('/signin');
		confirmCheck().then((result) => {
			done = result.success;
			isLoading = false;
		});
	});
</script>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<h2>{done ? 'Got it. Your notifications work.' : 'Could not reach the server. Tap the notification again.'}</h2>
				<p><a href="/dashboard">Go to Today</a></p>
			</div>
		</section>
	</main>
{/if}
