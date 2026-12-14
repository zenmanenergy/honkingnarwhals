<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { working } from '$lib/busy.svelte.js';
	import { getMemberToken } from '$lib/memberSession.js';
	import { fetchPushStatus, isInstalled, isIphone, isSupported, refreshDevice, sendMessage, sendTest, setMute, turnOff, turnOn } from '$lib/push.js';

	let isLoading = $state(true);
	// Shown on its own after signing in, rather than picked from the menu.
	const first = $derived(page.url.searchParams.has('first'));
	const onPhone = /Android|iPhone|iPad|iPod/.test(navigator.userAgent);
	let status = $state({ publicKey: '', muted: [], students: [] });
	// 'install' (iPhone, not on the Home Screen), 'unsupported', 'off' or 'on'
	let device = $state('off');
	let busy = $state(false);
	let installed = $state(false);
	let blocked = $state(false);
	let picked = $state([]);
	let text = $state('');
	let path = $state('/tasks');
	let message = $state('');
	let errorMessage = $state('');
	const KINDS = [
		['tasks', 'My tasks and parts'],
		['schedule', 'Sessions and who is coming'],
		['team', 'Week ahead, key dates and logs'],
		['lead', 'Mentor notices']
	];

	async function toggle(kind, wanted) {
		await setMute(kind, !wanted);
		await load();
	}

	async function load() {
		const result = await fetchPushStatus();
		if (result.success) status = result;
		else errorMessage = result.message;
	}

	async function enable() {
		errorMessage = '';
		busy = true;
		const result = await working(() => turnOn(status.publicKey));
		if (result.success) {
			device = 'on';
			if (installed || first) goto('/dashboard');
		} else {
			blocked = Notification.permission === 'denied';
			errorMessage = result.message;
		}
		busy = false;
	}

	async function disable() {
		await turnOff();
		device = 'off';
	}

	async function test() {
		message = '';
		errorMessage = '';
		const result = await sendTest();
		if (result.success) message = 'Test sent. It should arrive in a few seconds.';
		else errorMessage = result.message;
	}

	async function deliver(students) {
		message = '';
		errorMessage = '';
		const result = await sendMessage(text, students, path);
		if (!result.success) {
			errorMessage = result.message;
			return;
		}
		message = `Sent to ${result.sent}.` + (result.missed.length ? ` Could not reach: ${result.missed.join(', ')}.` : '');
		if (result.sent) text = '';
	}

	onMount(() => {
		if (!getMemberToken()) return goto('/signin');
		(async () => {
			await load();
			installed = isInstalled();
			blocked = isSupported() && Notification.permission === 'denied';
			if (isIphone() && !isInstalled()) device = 'install';
			else if (!isSupported()) device = 'unsupported';
			else device = (await refreshDevice()) ? 'on' : 'off';
			isLoading = false;
		})();
	});
</script>

<svelte:head>
	<title>Notifications - Honking Narwhals</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<div class="form-container">
					<h2>Notifications</h2>
					{#if !status.publicKey}
						<p>Notifications are not set up yet.</p>
					{:else if device === 'install'}
						<p>On an iPhone, put the team app on your Home Screen first, then turn notifications on inside it.</p>
						<p><a href="/install">Show me how</a></p>
					{:else if device === 'unsupported'}
						<p>This browser cannot receive notifications. Urgent messages will come by email.</p>
					{:else if device === 'off'}
						{#if installed}
							<p><strong>Turn notifications on to use the team app.</strong> It is how the team reaches you about tasks, schedule changes and messages.</p>
						{:else}
							<p>Get new tasks and schedule changes on this device. Without it, only urgent messages come, by email.</p>
						{/if}
						{#if blocked}
							{#if onPhone}
								<p>They are blocked for this app. Open your phone's Settings, then Notifications, then Narwhals, and turn on Allow Notifications. Come back and tap the button.</p>
							{:else}
								<p>They are blocked for this site. Click the icon just left of the web address, change Notifications to Allow, then reload this page and press the button.</p>
							{/if}
						{/if}
						<div class="task-buttons">
							<button class="primary" disabled={busy} onclick={enable}>Turn on notifications</button>
							{#if first}
								<button onclick={() => goto('/dashboard')}>Not now</button>
							{/if}
						</div>
					{:else}
						<p>Notifications are on for this device.</p>
						<div class="task-buttons">
							<button onclick={test}>Send a test</button>
							{#if !installed}
								<button onclick={disable}>Turn off</button>
							{/if}
						</div>
						<h3>Send me</h3>
						{#each KINDS.filter(([kind]) => kind !== 'lead' || status.students.length) as [kind, label]}
							<label class="usual"><input type="checkbox" checked={!status.muted.includes(kind)} onchange={(event) => toggle(kind, event.currentTarget.checked)}> {label}</label>
						{/each}
						<p><small>Automatic messages wait between 21:00 and 07:00 unless urgent.</small></p>
					{/if}

					{#if status.students.length}
						<h3>Message students</h3>
						<div class="form-group">
							<textarea rows="3" aria-label="Message" placeholder="Short message" bind:value={text} maxlength="500"></textarea>
						</div>
						<label>Message opens
							<select bind:value={path}>
								<option value="/tasks">Tasks</option>
								<option value="/calendar">Calendar</option>
								<option value="/log">Session log</option>
								<option value="/ideas">Ideas</option>
							</select>
						</label>
						<div class="task-buttons">
							<button class="primary" onclick={() => deliver('coming')}>Send to next session</button>
							<button onclick={() => deliver(picked.join(','))} disabled={!picked.length}>Send to picked ({picked.length})</button>
						</div>
						{#each status.students as student (student.id)}
							<label class="usual"><input type="checkbox" value={student.id} bind:group={picked}> {student.firstName}{student.hasApp ? '' : ' (email only)'}</label>
						{/each}
					{/if}
					{#if message}<p role="status">{message}</p>{/if}
					{#if errorMessage}<p class="form-error" role="alert">{errorMessage}</p>{/if}
				</div>
			</div>
		</section>
	</main>
{/if}
