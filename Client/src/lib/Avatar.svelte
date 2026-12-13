<script>
	import { colourOf, initials } from './avatar.js';

	let { id = '', name = '', image = '', size = 36 } = $props();
</script>

{#if image}
	<img class="avatar" src={image} alt="" style:width="{size}px" style:height="{size}px">
{:else}
	<span class="avatar" aria-hidden="true" style:width="{size}px" style:height="{size}px" style:background={colourOf(id)}>{initials(name)}</span>
{/if}
