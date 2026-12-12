<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { getMemberToken } from '$lib/memberSession.js';
	import { calendar, fetchUpcoming, formatShort, fetchMe, fetchMeeting, formatWhen, saveRsvp, setStatus, signOut, suggestMeeting } from './calendar.js';

	let isLoading = $state(true);
	let me = $state(null);
	let meeting = $state(null);
	let draft = $state(null);
	let errorMessage = $state('');
	let notice = $state('');
	let refresh = () => {};
	let upcoming = $state([]);

	const loadUpcoming = async () => (upcoming = await fetchUpcoming());

	const canLead = $derived(Boolean(me?.isMentor || me?.isAdmin));
	const canConfirm = $derived(Boolean(canLead || me?.isStudent));
	const people = $derived(me ? [{ id: me.id, firstName: me.firstName }, ...me.children] : []);

	function answerOf(userId) {
		return meeting.answers.find((entry) => entry.userId === userId)?.answer;
	}

	async function open(id) {
		if (meeting?.id !== id) notice = '';
		draft = null;
		const result = await fetchMeeting(id);
		errorMessage = result.success ? '' : result.message;
		meeting = result.meeting ?? null;
	}

	function select(newDraft) {
		meeting = null;
		errorMessage = '';
		draft = newDraft;
	}

	async function change(action) {
		const result = await action;
		notice = result.task ? `Your task: ${result.task}` : '';
		if (result.success) {
			await open(meeting.id);
			refresh();
			loadUpcoming();
		} else {
			errorMessage = result.message;
		}
	}

	async function suggest(event) {
		event.preventDefault();
		const result = await suggestMeeting(draft);
		if (!result.success) {
			errorMessage = result.message;
			return;
		}
		refresh();
		loadUpcoming();
		await open(result.id);
	}

	function close() {
		meeting = null;
		draft = null;
		errorMessage = '';
	}

	async function leave() {
		await signOut();
		goto('/signin');
	}

	onMount(async () => {
		if (!getMemberToken()) return goto('/signin');
		const result = await fetchMe();
		if (result.success) me = result.member;
		else errorMessage = result.message;
		isLoading = false;
		loadUpcoming();
		const wanted = new URLSearchParams(window.location.search).get('meeting');
		if (wanted) open(wanted);
	});
</script>

<svelte:head>
	<title>Team Calendar - Honking Narwhals</title>
</svelte:head>

<svelte:window onkeydown={(event) => event.key === 'Escape' && close()} />

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<div class="calendar-head">
					<h2>Team Calendar</h2>
					{#if me}
						<p>Signed in as {me.firstName} <button type="button" onclick={leave}>Sign out</button></p>
					{/if}
				</div>
				{#if upcoming.length}
					<h3>Coming up</h3>
					<div class="upcoming">
						{#each upcoming.slice(0, 5) as session (session.id)}
							<button type="button" class="meeting-{session.status}" onclick={() => open(session.id)}>
								<strong>{formatShort(session)}</strong><br>{session.title}{session.status === 'suggested' ? ' - not confirmed' : ''}
							</button>
						{/each}
					</div>
				{/if}
				<p>Tap a day to suggest a work session (on a phone, press and hold). Yellow sessions are not confirmed yet.</p>
				{#if me}
					<div use:calendar={{ onSelect: select, onOpen: open, onReady: (reload) => (refresh = reload) }}></div>
				{/if}
				{#if errorMessage && !draft && !meeting}
					<p class="form-error" role="alert">{errorMessage}</p>
				{/if}
			</div>
		</section>

		{#if draft || meeting}
			<div class="popup-back">
				<div class="popup" role="dialog" aria-modal="true" aria-label="Session">
					<button type="button" class="popup-close" aria-label="Close" onclick={close}>✕</button>

					{#if draft}
						<h3>Suggest a session</h3>
						<form onsubmit={suggest}>
							<div class="form-group">
								<label for="title">What will you work on?</label>
								<input id="title" bind:value={draft.title} maxlength="200" required>
							</div>
							<div class="form-group">
								<label for="date">Date</label>
								<input id="date" type="date" bind:value={draft.date} required>
							</div>
							<div class="form-row">
								<div class="form-group">
									<label for="start">Start</label>
									<input id="start" type="time" step="900" bind:value={draft.start} required>
								</div>
								<div class="form-group">
									<label for="end">End</label>
									<input id="end" type="time" bind:value={draft.end} required>
								</div>
							</div>
							<button type="submit" class="popup-button">Suggest</button>
						</form>
					{:else}
						<h3>{meeting.title}</h3>
						<p>{formatWhen(meeting)}</p>
						<p><strong>{meeting.status === 'suggested' ? 'Suggested, not confirmed' : meeting.status === 'confirmed' ? 'Confirmed' : 'Cancelled'}</strong></p>
						<p>Adults signed up: {meeting.adults} ({meeting.screenedAdults} screened)</p>
						{#if meeting.screenedAdults < 2 && meeting.status !== 'cancelled'}
							<p class="form-error">FIRST expects two screened adults.</p>
						{/if}

						{#if !meeting.isPast && meeting.status !== 'cancelled'}
							{#each people as person (person.id)}
								<p class="rsvp-row">
									<span>{person.firstName}</span>
									{#each [['coming', 'Coming'], ['maybe', 'Maybe'], ['cant', "Can't"]] as [value, label]}
										<button type="button" class:chosen={answerOf(person.id) === value} aria-pressed={answerOf(person.id) === value}
											onclick={() => change(saveRsvp(meeting.id, person.id, value))}>{label}</button>
									{/each}
								</p>
							{/each}
						{/if}

						{#if notice}<p role="status"><a href="/tasks">{notice}</a></p>{/if}

						{#each [['coming', 'Coming'], ['maybe', 'Maybe'], ['cant', "Can't make it"]] as [value, label]}
							{@const names = meeting.answers.filter((entry) => entry.answer === value)}
							{#if names.length}
								<p><strong>{label}:</strong> {names.map((entry) => entry.firstName + (entry.isAdult ? ' (adult)' : '')).join(', ')}</p>
							{/if}
						{/each}

						{#if !meeting.isPast}
							<p class="rsvp-row">
								{#if canConfirm && (meeting.status === 'suggested' || (meeting.status === 'cancelled' && canLead))}
									<button type="button" class="popup-button" onclick={() => change(setStatus(meeting.id, 'confirmed'))}>Confirm</button>
								{/if}
								{#if canLead && meeting.status !== 'cancelled'}
									<button type="button" onclick={() => change(setStatus(meeting.id, 'cancelled'))}>Cancel session</button>
								{/if}
							</p>
						{/if}
					{/if}

					{#if errorMessage}
						<p class="form-error" role="alert">{errorMessage}</p>
					{/if}
				</div>
			</div>
		{/if}
	</main>
{/if}
