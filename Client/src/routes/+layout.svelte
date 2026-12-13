<script>
	import '../app.css';
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { signOut } from './calendar/calendar.js';
	import { mustInstall } from './install/install.js';
	import { page } from '$app/state';
	import { getMemberToken } from '$lib/memberSession.js';
	import { VIEWS, fetchMe, switchView } from '$lib/viewAs.js';
	import { clearBadge, mustTurnOn } from '$lib/push.js';
	import { isActive } from '$lib/nav.js';
	import { CONTACT_EMAIL } from '$lib/config.js';

	let { children } = $props();
	let menuOpen = $state(false);
	let scrolled = $state(0);

	const publicLinks = [
		{ href: '/', label: 'Home' },
		{ href: '/about', label: 'About Us' },
		{ href: '/join', label: 'Join the Team' },
		{ href: '/sponsor', label: 'Sponsor the Team' }
	];
	// Only shown to someone who is signed in.
	const teamLinks = [
		{ href: '/dashboard', label: 'Dashboard' },
		{ href: '/chat', label: 'Chat' },
		{ href: '/calendar', label: 'Calendar' },
		{ href: '/tasks', label: 'Tasks' },
		{ href: '/sprint', label: 'Sprint' },
		{ href: '/log', label: 'Log' },
		{ href: '/ideas', label: 'Ideas' },
		{ href: '/parts', label: 'Parts' },
		{ href: '/profile', label: 'My profile' },
		{ href: '/alerts', label: 'Notifications' }
	];

	// The pages people use at the shop, shown as tabs at the bottom of a phone.
	const tabs = [
		{ href: '/dashboard', label: 'Today' },
		{ href: '/chat', label: 'Chat' },
		{ href: '/tasks', label: 'Tasks' },
		{ href: '/calendar', label: 'Calendar' },
		{ href: '/log', label: 'Log' }
	];
	const member = $derived([...tabs.map((tab) => tab.href), '/ideas', '/parts', '/alerts', '/review', '/who', '/sprint', '/approvals', '/pictures', '/profile'].some((path) => page.url.pathname.startsWith(path)));

	// Looked up again on every page change, so the menu follows signing in and out.
	const signedIn = $derived.by(() => page.url.pathname !== '' && getMemberToken() !== '');
	const links = $derived(signedIn ? teamLinks : [...publicLinks, { href: '/signin', label: 'Sign In' }]);

	// The role an admin is looking through, or '' for themselves.
	let viewing = $state('');
	$effect(() => {
		if (!signedIn) {
			viewing = '';
			return;
		}
		fetchMe().then((result) => (viewing = result.success ? result.member.viewAs : ''));
	});

	async function leave(event) {
		event.preventDefault();
		menuOpen = false;
		await signOut();
		goto('/signin');
	}

	// Team pages stay closed until a phone is in the Home Screen app with notifications on.
	$effect(() => {
		const path = page.url.pathname;
		if (!signedIn || !member) return;
		if (mustInstall()) {
			goto('/install', { replaceState: true });
			return;
		}
		if (path.startsWith('/alerts')) return;
		mustTurnOn().then((needed) => {
			if (needed && page.url.pathname === path) goto('/alerts', { replaceState: true });
		});
	});

	// Opening the app clears the number on its icon.
	onMount(() => {
		const seen = () => document.visibilityState === 'visible' && getMemberToken() && clearBadge();
		seen();
		document.addEventListener('visibilitychange', seen);
		return () => document.removeEventListener('visibilitychange', seen);
	});
</script>

<svelte:window bind:scrollY={scrolled} />

<nav class="navbar" style:box-shadow={scrolled > 100 ? '0 4px 20px rgba(0, 0, 0, 0.4)' : null}>
	<div class="nav-container">
		<div class="nav-logo">
			<h1>Honking Narwhals</h1>
			<p class="team-number">FIRST Robotics Team 9214</p>
		</div>
		<button class="menu-toggle" aria-label="Menu" onclick={() => (menuOpen = !menuOpen)}>
			<span>{menuOpen ? '✕' : '☰'}</span>
		</button>
		<ul class="nav-menu" class:active={menuOpen}>
			{#each links as link}
				<li><a href={link.href} class:active={isActive(page.url.pathname, link.href)} onclick={() => (menuOpen = false)}>{link.label}</a></li>
			{/each}
			{#if signedIn}
				<li><a href="/signin" onclick={leave}>Sign Out</a></li>
			{/if}
		</ul>
	</div>
</nav>

<div class:member={member && signedIn}>
{#if viewing}
	<div class="viewing" role="status">
		<span>Viewing as {VIEWS.find(([value]) => value === viewing)?.[1]}. What you tap is saved under your name.</span>
		<button type="button" onclick={() => switchView('')}>Back to admin</button>
	</div>
{/if}
{@render children()}

{#if !page.url.pathname.startsWith('/chat')}
<footer>
	<div class="container">
		<p>&copy; 2026 Honking Narwhals - FIRST Robotics Team 9214 | Norfolk, VA</p>
		<p>Meeting at <a href="http://www.757makerspace.com" target="_blank" rel="noopener">757 Makerspace</a> - 737 E 23rd St, Norfolk, VA 23504</p>
		<p><a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p>
	</div>
</footer>
{/if}
</div>

{#if member && signedIn}
	<nav class="tabbar" aria-label="Team pages">
		{#each tabs as tab}
			<a href={tab.href} class:active={isActive(page.url.pathname, tab.href)}>{tab.label}</a>
		{/each}
	</nav>
{/if}
