<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import Avatar from '$lib/Avatar.svelte';
	import { getMemberToken } from '$lib/memberSession.js';
	import { fetchMine, removePicture, saveMine, shrink } from './pictures.js';

	let isLoading = $state(true);
	let mine = $state('');
	let others = $state([]);
	let busy = $state(false);
	let errorMessage = $state('');

	async function load() {
		const result = await fetchMine();
		if (result.success) {
			mine = result.mine;
			others = result.others;
		} else errorMessage = result.message;
	}

	async function choose(event) {
		const input = event.currentTarget;
		const file = input.files[0];
		if (!file) return;
		errorMessage = '';
		busy = true;
		try {
			const result = await saveMine(await shrink(file));
			if (result.success) await load();
			else errorMessage = result.message;
		} catch (error) {
			console.error(error);
			errorMessage = 'That picture could not be opened. Try another one.';
		}
		input.value = '';
		busy = false;
	}

	async function remove(userId, name) {
		if (userId && !confirm(`Remove ${name}'s picture?`)) return;
		const result = await removePicture(userId);
		if (!result.success) errorMessage = result.message;
		await load();
	}

	onMount(() => {
		if (!getMemberToken()) return goto('/signin');
		load().then(() => (isLoading = false));
	});
</script>

<svelte:head>
	<title>Picture - Honking Narwhals</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<div class="form-container">
					<h2>My picture</h2>
					<p>Shown beside your messages in chat. A drawing, your robot or a pet is fine. Keep it school-appropriate; mentors can see and remove pictures.</p>
					{#if mine}<p><img class="avatar-preview" src={mine} alt="Your chat picture"></p>{/if}
					<div class="form-group">
						<label for="picture">{mine ? 'Change picture' : 'Choose a picture'}</label>
						<input type="file" id="picture" accept="image/*" disabled={busy} onchange={choose}>
					</div>
					{#if mine}<div class="task-buttons"><button onclick={() => remove('', '')}>Remove my picture</button></div>{/if}
					{#if errorMessage}<p class="form-error" role="alert">{errorMessage}</p>{/if}

					{#if others.length}
						<h3>Everyone's pictures</h3>
						{#each others as person (person.id)}
							<div class="picture-row">
								<Avatar id={person.id} name="{person.firstName} {person.lastName}" image={person.image} size={56} />
								<span>{person.firstName} {person.lastName}</span>
								<button onclick={() => remove(person.id, person.firstName)}>Remove</button>
							</div>
						{/each}
					{/if}
				</div>
			</div>
		</section>
	</main>
{/if}
