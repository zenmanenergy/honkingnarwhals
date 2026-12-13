<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import Avatar from '$lib/Avatar.svelte';
	import { getMemberToken } from '$lib/memberSession.js';
	import { fetchPictures, removePicture } from './pictures.js';

	// Mentors only. Your own picture is on the profile page.
	let isLoading = $state(true);
	let others = $state([]);
	let errorMessage = $state('');

	async function load() {
		const result = await fetchPictures();
		if (!result.success) errorMessage = result.message;
		else if (!result.lead) return goto('/profile', { replaceState: true });
		else others = result.others;
		isLoading = false;
	}

	async function remove(person) {
		if (!confirm(`Remove ${person.firstName}'s picture?`)) return;
		const result = await removePicture(person.id);
		if (!result.success) errorMessage = result.message;
		await load();
	}

	onMount(() => {
		if (!getMemberToken()) return goto('/signin');
		load();
	});
</script>

<svelte:head>
	<title>Chat pictures - Honking Narwhals</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<div class="form-container">
					<h2>Chat pictures</h2>
					{#if errorMessage}<p class="form-error" role="alert">{errorMessage}</p>{/if}
					{#each others as person (person.id)}
						<div class="picture-row">
							<Avatar id={person.id} name="{person.firstName} {person.lastName}" image={person.image} size={56} />
							<span>{person.firstName} {person.lastName}</span>
							<button onclick={() => remove(person)}>Remove</button>
						</div>
					{:else}
						<p>No one else has added a picture.</p>
					{/each}
				</div>
			</div>
		</section>
	</main>
{/if}
