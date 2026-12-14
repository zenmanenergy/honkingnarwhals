<script>
	import { navigating } from '$app/state';
	import { isBusy } from './busy.svelte.js';
</script>

{#if isBusy() || navigating.to}
	<div class="spinner" role="status" aria-label="Working"></div>
{/if}
