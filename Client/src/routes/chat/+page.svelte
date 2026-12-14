<script>
	import { onMount, tick } from 'svelte';
	import { goto } from '$app/navigation';
	import Avatar from '$lib/Avatar.svelte';
	import { getMemberToken } from '$lib/memberSession.js';
	import { working } from '$lib/busy.svelte.js';
	import { dayOf, fetchChannels, fetchMessages, fetchPhoto, fetchPictures, fetchSeen, merge, moderate, preparePhoto, sendChat, sendTyping, setChannelMute, timeOf, typingLine } from './chat.js';

	const EVERY = 3000;
	// How often the others are told you are still writing.
	const TELL_EVERY = 3000;

	// The tabs have to fit across a phone. The full name is shown under them.
	const SHORT_NAMES = { team: 'Students', adults: 'Parents', all: 'News' };

	let isLoading = $state(true);
	let channels = $state([]);
	let chats = $state([]);
	let people = $state([]);
	let listing = $state(false);
	let lead = $state(false);
	let seen = $state(null);
	let find = $state('');
	let current = $state('');
	let messages = $state([]);
	let more = $state(false);
	let text = $state('');
	let chosen = $state('');
	let busy = $state(false);
	let errorMessage = $state('');
	let notice = $state('');
	let end = $state();
	let typing = $state([]);
	// Photos already fetched, the one waiting to be sent, and the one being looked at.
	let photos = $state({});
	let photo = $state(null);
	let viewing = $state('');
	let picker = $state();
	let told = 0;
	// Each picture is fetched once, and again only when that person changes it.
	let pictures = $state({});

	// A new private chat has no messages yet, so it is only in the list of people.
	const channel = $derived(
		channels.find((item) => item.id === current) ??
		chats.find((item) => item.id === current) ??
		people.filter((item) => item.id === current).map((item) => ({ ...item, canPost: true, mine: true }))[0]
	);
	const isPrivate = $derived(current.startsWith('d.'));
	const mine = $derived(chats.filter((item) => item.mine));
	const watched = $derived(chats.filter((item) => !item.mine));
	const matches = $derived(people.filter((item) => item.name.toLowerCase().includes(find.trim().toLowerCase())));
	const privateUnread = $derived(mine.reduce((sum, item) => sum + item.unread, 0));

	// Following along means the end of the messages is on screen, or nearly.
	const atBottom = () => !!end && end.getBoundingClientRect().top <= window.innerHeight + 150;
	// All the way down: anything less leaves the newest message behind the message box.
	async function toBottom() {
		await tick();
		window.scrollTo({ top: document.documentElement.scrollHeight });
	}

	function typed() {
		if (!text.trim() || Date.now() - told < TELL_EVERY) return;
		told = Date.now();
		sendTyping(current);
	}

	async function loadChannels() {
		const result = await fetchChannels();
		if (!result.success) {
			errorMessage = result.message;
			return;
		}
		const read = (item) => (item.id === current ? { ...item, unread: 0 } : item);
		channels = result.channels.map(read);
		chats = result.private.map(read);
		people = result.people;
		lead = result.lead;
	}

	async function loadPictures() {
		const wanted = new Map(messages.filter((item) => item.picture && pictures[item.from]?.version !== item.picture).map((item) => [item.from, item.picture]));
		if (!wanted.size) return;
		const result = await fetchPictures([...wanted.keys()]);
		if (!result.success) return;
		for (const [id, version] of wanted) pictures[id] = { version, image: result.pictures[id] ?? '' };
	}

	const asked_for = new Set();
	async function loadPhotos() {
		// Newest first: those are the ones on screen.
		for (const message of [...messages].reverse()) {
			if (!message.photo || asked_for.has(message.id)) continue;
			asked_for.add(message.id);
			const result = await fetchPhoto(message.id);
			if (result.success) photos[message.id] = result.image;
			else asked_for.delete(message.id);
		}
	}

	async function pick(event) {
		const file = event.currentTarget.files[0];
		// Cleared so that the same photo can be picked again.
		event.currentTarget.value = '';
		if (!file) return;
		errorMessage = '';
		const asked = current;
		try {
			const ready = await working(() => preparePhoto(file));
			if (asked !== current) return;
			photo = ready;
			toBottom();
		} catch (error) {
			console.error(error);
			errorMessage = 'That photo could not be read.';
		}
	}

	// The keyboard takes a moment to open. Stay at the newest message if that is where you were.
	function focused() {
		if (atBottom()) setTimeout(toBottom, 350);
	}

	async function refresh(scroll = false) {
		const asked = current;
		const follow = scroll || atBottom();
		const result = await fetchMessages(asked);
		// The person may have switched channels while this was on its way.
		if (asked !== current) return;
		if (!result.success) {
			errorMessage = result.message;
			return;
		}
		const newest = messages.at(-1)?.id;
		if (!messages.length) more = result.more;
		messages = merge(messages, result.messages);
		typing = result.typing;
		loadPictures();
		loadPhotos();
		if (follow && (scroll || messages.at(-1)?.id !== newest)) toBottom();
	}

	function showList() {
		listing = true;
		current = '';
		messages = [];
		photo = null;
		typing = [];
		find = '';
		errorMessage = '';
		notice = '';
		history.replaceState(history.state, '', '/chat?c=private');
		loadChannels();
	}

	async function open(id) {
		listing = false;
		current = id;
		seen = null;
		messages = [];
		photo = null;
		typing = [];
		told = 0;
		more = false;
		chosen = '';
		errorMessage = '';
		notice = '';
		history.replaceState(history.state, '', `/chat?c=${id}`);
		await refresh(true);
		await loadChannels();
	}

	async function earlier() {
		const asked = current;
		const result = await fetchMessages(asked, messages[0].sentAt);
		if (asked !== current || !result.success) return;
		more = result.more;
		messages = merge(messages, result.messages);
		loadPictures();
		loadPhotos();
	}

	async function send(event) {
		event?.preventDefault();
		if (busy || !(text.trim() || photo)) return;
		busy = true;
		errorMessage = '';
		const result = await sendChat(current, text, photo);
		if (result.success) {
			text = '';
			photo = null;
			told = 0;
			await refresh(true);
		} else {
			errorMessage = result.message;
		}
		busy = false;
	}

	async function act(message, action) {
		const question = action === 'remove' ? 'Remove this message for everyone?' : 'Tell the mentors about this message?';
		if (!confirm(question)) return;
		const result = await moderate(message.id, action);
		if (!result.success) errorMessage = result.message;
		else if (action === 'report') notice = 'The mentors have been told.';
		chosen = '';
		await refresh();
	}

	async function toggleSeen() {
		if (seen) {
			seen = null;
			return;
		}
		const result = await fetchSeen(current);
		if (result.success) seen = result.people;
		else errorMessage = result.message;
	}

	async function mute() {
		await setChannelMute(isPrivate ? 'direct' : current, !channel.muted);
		await loadChannels();
	}

	// Enter sends with a keyboard. On a phone, Return makes a new line and the button sends.
	function keys(event) {
		if (event.key === 'Enter' && !event.shiftKey && window.matchMedia('(pointer: fine)').matches) send(event);
	}

	onMount(() => {
		if (!getMemberToken()) return goto('/signin');
		let timer;
		let round = 0;
		let stopped = false;
		// One request at a time: the next is timed from the end of the last.
		async function poll() {
			if (document.visibilityState === 'visible') {
				if (current) await refresh();
				if (++round % 4 === 0) await loadChannels();
			}
			if (!stopped) timer = setTimeout(poll, EVERY);
		}
		(async () => {
			await loadChannels();
			const wanted = new URLSearchParams(window.location.search).get('c');
			const known = [...channels, ...chats].find((item) => item.id === wanted);
			const first = known ?? channels.find((item) => item.unread) ?? channels[0];
			isLoading = false;
			if (wanted === 'private') showList();
			else if (known || !wanted?.startsWith('d.')) {
				if (first) await open(first.id);
			} else await open(wanted);
			poll();
		})();
		return () => {
			stopped = true;
			clearTimeout(timer);
		};
	});
</script>

{#if viewing}
	<button type="button" class="photo-full" aria-label="Close photo" onclick={() => (viewing = '')}><img src={viewing} alt="Full size"></button>
{/if}

<svelte:head>
	<title>Chat - Honking Narwhals</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container chat">
				<nav class="chat-tabs" aria-label="Channels">
					{#each channels as item (item.id)}
						<button type="button" class:chosen={item.id === current} onclick={() => open(item.id)}>
							{SHORT_NAMES[item.id] ?? item.name}{#if item.unread} <span class="unread">{item.unread}</span>{/if}
						</button>
					{/each}
					<button type="button" class:chosen={listing || isPrivate} onclick={showList}>
						Private{#if privateUnread} <span class="unread">{privateUnread}</span>{/if}
					</button>
				</nav>
				{#snippet row(item)}
					<button type="button" onclick={() => open(item.id)}>
						{item.name}{#if item.role} <small>{item.role}</small>{/if}{#if item.unread} <span class="unread">{item.unread}</span>{/if}
					</button>
				{/snippet}

				{#if listing}
					{#if mine.length}
						<h3>My private chats</h3>
						<div class="chat-list">{#each mine as item (item.id)}{@render row(item)}{/each}</div>
					{/if}
					{#if watched.length}
						<h3>Chats you can read</h3>
						<div class="chat-list">{#each watched as item (item.id)}{@render row(item)}{/each}</div>
					{/if}
					<h3>New message</h3>
					{#if people.length}
						<input class="chat-find" aria-label="Find a person" placeholder="Find a person" bind:value={find}>
						<div class="chat-list">{#each matches as item (item.id)}{@render row(item)}{/each}</div>
					{:else}
						<p>Private messages are not open to you yet. A student needs a parent with the app, and a second screened mentor. Ask a mentor.</p>
					{/if}
				{:else if !channel}
					<p>That chat is not available.</p>
				{:else}
					{#if isPrivate}
						<p><button type="button" class="link-button" onclick={showList}>Back</button> <strong>{channel.name}</strong></p>
						{#if channel.note}<p class="chat-note">{channel.note}</p>{/if}
					{:else}
						<p><small>{channel.name}. {current === 'all' ? 'Mentors post here.' : 'Everyone here sees this.'}</small></p>
					{/if}
					<p><button type="button" class="link-button" onclick={mute}>{channel.muted ? 'Notifications are off - turn on' : 'Turn off notifications'}</button></p>
					{#if more}<p><button type="button" class="link-button" onclick={earlier}>Show earlier messages</button></p>{/if}

					{#each messages as message, i (message.id)}
						{#if i === 0 || dayOf(message) !== dayOf(messages[i - 1])}<p class="chat-day">{dayOf(message)}</p>{/if}
						<div class="chat-row" class:mine={message.mine}>
							<!-- A message without a picture now has none, even if one was fetched earlier. -->
							<Avatar id={message.from} name={message.name} image={message.picture ? pictures[message.from]?.image : ''} />
							<div class="bubble" class:student={message.mine} class:claude={!message.mine}>
								{#if message.removed}
									<em>Message removed</em>
								{:else}
									<button type="button" class="chat-message" onclick={() => (chosen = chosen === message.id ? '' : message.id)}>
										<strong>{message.name}{message.mentor ? ' (mentor)' : ''}</strong><br>
										{#if message.body}<span class="chat-body">{message.body}</span>{/if}
										<small>{timeOf(message)}</small>
									</button>
									{#if message.photo}
										<button type="button" class="chat-photo" style:aspect-ratio="{message.photo.width} / {message.photo.height}" aria-label="Open photo from {message.name}"
											onclick={() => (viewing = photos[message.id] ?? '')}>
											{#if photos[message.id]}<img src={photos[message.id]} alt="From {message.name}">{/if}
										</button>
									{/if}
									{#if chosen === message.id}
										<div class="task-buttons">
											{#if message.canRemove}<button type="button" onclick={() => act(message, 'remove')}>Remove</button>{/if}
											{#if !message.mine}<button type="button" onclick={() => act(message, 'report')}>Report</button>{/if}
										</div>
									{/if}
								{/if}
							</div>
						</div>
					{:else}
						<p>No messages yet.</p>
					{/each}
					{#if lead && messages.length}
						<p><button type="button" class="link-button" onclick={toggleSeen}>{seen ? 'Hide' : 'Who has seen the last message?'}</button></p>
						{#if seen}
							<ul class="seen-list">
								{#each seen as person}
									<li>{person.name}: {person.seen ? 'seen' : person.app ? 'not yet' : 'not yet, and has no notifications'}</li>
								{/each}
							</ul>
						{/if}
					{/if}
					<div class="chat-end" bind:this={end}></div>

					{#if notice}<p role="status">{notice}</p>{/if}
					{#if errorMessage}<p class="form-error" role="alert">{errorMessage}</p>{/if}
					{#if channel.canPost}
						<form class="composer" onsubmit={send}>
							{#if typing.length}<p class="typing" role="status">{typingLine(typing)}</p>{/if}
							{#if photo}
								<div class="photo-waiting">
									<img src={photo.image} alt="Ready to send">
									<button type="button" onclick={() => (photo = null)}>Remove</button>
								</div>
							{/if}
							<button type="button" class="attach" aria-label="Add a photo" onclick={() => picker.click()} onmousedown={(event) => event.preventDefault()}>+</button>
							<input type="file" accept="image/*" hidden bind:this={picker} onchange={pick}>
							<textarea rows="1" aria-label="Message" placeholder="Message" maxlength="1000" bind:value={text} onkeydown={keys} oninput={typed} onfocus={focused}></textarea>
							<!-- Keeps the keyboard up, so the button does not move as it is tapped. -->
							<button type="submit" disabled={busy || !(text.trim() || photo)} onmousedown={(event) => event.preventDefault()}>Send</button>
						</form>
					{/if}
				{/if}
			</div>
		</section>
	</main>
{/if}
