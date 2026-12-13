<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { getMemberToken } from '$lib/memberSession.js';
	import { VIEWS, switchView } from '$lib/viewAs.js';
	import { isIphone, isSupported, refreshDevice } from '$lib/push.js';
	import { fetchSignups } from '../approvals/approvals.js';
	import { fetchChannels } from '../chat/chat.js';
	import { daysText } from '../sprint/sprint.js';
	import { ANSWERS, answer, answerOf, comingNames, fetchDashboard, formatWhen, taskDone } from './dashboard.js';

	let isLoading = $state(true);
	let data = $state(null);
	let errorMessage = $state('');
	let needsSetup = $state(false);
	let unread = $state(0);
	// Admins only; anyone else is told no and sees nothing.
	let pending = $state(null);

	// Who this person can answer for: themselves and their children.
	const people = $derived(data ? [{ id: data.member.id, firstName: 'Me' }, ...data.member.children] : []);
	const needsNothing = $derived(data?.lead && !['flags', 'stuck', 'check', 'toConfirm', 'parts'].some((key) => data.lead[key].length));

	async function load() {
		const result = await fetchDashboard();
		if (result.success) data = result;
		else errorMessage = result.message;
	}

	async function run(request) {
		errorMessage = '';
		const result = await request;
		if (!result.success) errorMessage = result.message;
		await load();
	}

	onMount(() => {
		if (!getMemberToken()) return goto('/signin');
		load().then(() => (isLoading = false));
		fetchSignups().then((result) => (pending = result.success ? result.signups.length + result.changes.length : null));
		fetchChannels().then((result) => (unread = result.success ? [...result.channels, ...result.private.filter((item) => item.mine)].reduce((sum, item) => sum + item.unread, 0) : 0));
		refreshDevice().then((on) => (needsSetup = !on && (isSupported() || isIphone())));
	});
</script>

<svelte:head>
	<title>Dashboard - Honking Narwhals</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				{#if errorMessage}<p class="form-error" role="alert">{errorMessage}</p>{/if}
				{#if data}
					<h2>Hi {data.member.firstName}</h2>
					{#if data.member.canSwitch}
						<p class="rsvp-row">
							<span>View as</span>
							{#each VIEWS as [value, label]}
								<button class:chosen={data.member.viewAs === value} aria-pressed={data.member.viewAs === value}
									onclick={() => run(switchView(value))}>{label}</button>
							{/each}
						</p>
					{/if}
					{#if pending !== null}
						<p><a href="/approvals">Sign-ups{pending ? ` - ${pending} waiting for approval` : ''}</a></p>
					{/if}
					{#if data.sprint?.active}
						<a class="sprint-goal" href="/sprint">
							<small>Sprint goal - {daysText(data.sprint.daysLeft)}</small>
							<strong>{data.sprint.goal}</strong>
							<span>{data.sprint.done} of {data.sprint.total} tasks done</span>
						</a>
					{:else if data.lead}
						<div class="dash-list"><a href="/sprint">Start the next sprint</a></div>
					{/if}
					{#if data.sprint?.askRetro}
						<div class="dash-list"><a href="/sprint">Two quick questions about this sprint</a></div>
					{/if}
					{#if unread}
						<div class="dash-list"><a href="/chat">Chat - {unread} new</a></div>
					{/if}
					{#if needsSetup}
						<div class="dash-list"><a href="/alerts">Get notifications on this device - set up</a></div>
					{/if}

					{#if data.lead}
						<h3>Needs you</h3>
						<div class="dash-list">
							{#each data.lead.flags as flag}<a class="urgent" href={flag.path}>Safety check - {flag.label}</a>{/each}
							{#each data.lead.stuck as task}<a href="/tasks?task={task.id}">Stuck: {task.title} - {task.stuckReason}</a>{/each}
							{#each data.lead.check as task}<a href="/tasks?task={task.id}">To check: {task.title}</a>{/each}
							{#each data.lead.toConfirm as meeting}<a href="/calendar?meeting={meeting.id}">Confirm? {meeting.title}, {formatWhen(meeting.startsAt)}</a>{/each}
							{#each data.lead.parts as part}<a href="/parts">Order: {part.name} x{part.quantity}</a>{/each}
						</div>
						{#if needsNothing}<p>Nothing waiting on you.</p>{/if}
					{/if}

					{#if data.student?.task}
						<h3>My task</h3>
						<div class="student-card">
							<h3><a href="/tasks?task={data.student.task.id}">{data.student.task.title}</a></h3>
							{#if data.student.task.doneWhen}<p><strong>Done when:</strong> {data.student.task.doneWhen}</p>{/if}
							{#if data.student.task.status === 'doing'}
								<div class="task-buttons"><button class="primary" onclick={() => run(taskDone(data.student.task.id))}>Done</button></div>
							{:else}
								<p>{data.student.task.status === 'stuck' ? 'Marked stuck. A mentor has been told.' : 'Waiting to be checked.'}</p>
							{/if}
						</div>
					{:else if data.student}
						<h3>My task</h3>
						<p>None yet. <a href="/tasks">See open tasks</a></p>
					{/if}

					<h3>Next session</h3>
					{#if data.next}
						<div class="student-card">
							<p><strong><a href="/calendar?meeting={data.next.id}">{formatWhen(data.next.startsAt)}</a></strong> - {data.next.title}{data.next.status === 'suggested' ? ' (not confirmed)' : ''}</p>
							<p>{comingNames(data.next) ? `Coming: ${comingNames(data.next)}` : 'Nobody has answered yet.'}</p>
							{#if !data.next.screenedAdults}<p class="form-error">No screened adult signed up yet.</p>{/if}
							{#each people as person (person.id)}
								<p class="rsvp-row">
									<span>{person.firstName}</span>
									{#each ANSWERS as [value, label]}
										<button class:chosen={answerOf(data.next, person.id) === value} aria-pressed={answerOf(data.next, person.id) === value}
											onclick={() => run(answer(data.next.id, person.id, value))}>{label}</button>
									{/each}
								</p>
							{/each}
						</div>
					{:else}
						<p>Nothing scheduled. <a href="/calendar">Suggest a session</a></p>
					{/if}

					{#if data.parent}
						{#each data.parent.children as child (child.id)}
							<h3>{child.firstName}</h3>
							<div class="student-card">
								<p><strong>Working on:</strong> {child.task ? child.task.title : 'Nothing assigned yet'}</p>
								{#each child.logs as log}<p class="summary"><strong>{log.workDate}:</strong> {log.summary}</p>{/each}
							</div>
						{/each}
						{#if data.parent.needAdult.length}
							<h3>Can you be the adult?</h3>
							<div class="dash-list">
								{#each data.parent.needAdult as meeting}<a href="/calendar?meeting={meeting.id}">{formatWhen(meeting.startsAt)} - {meeting.title}</a>{/each}
							</div>
						{/if}
					{/if}

					{#if data.dates.length}
						<h3>Coming dates</h3>
						{#each data.dates as date}<p><strong>{date.days === 0 ? 'Today' : `${date.days} days`}</strong> - {date.name}</p>{/each}
					{/if}

					{#if data.lead}
						<h3>Team</h3>
						<p><a href="/who">Who has the app</a></p>
						<p>Tasks: {data.lead.counts.doing ?? 0} in progress, {data.lead.counts.todo ?? 0} to do, {data.lead.counts.done ?? 0} done</p>
						{#if data.lead.noTask.length}<p>No task: {data.lead.noTask.join(', ')}</p>{/if}
						{#each data.lead.logs as log}<p class="summary"><a href="/log?log={log.id}">{log.workDate}</a> - {log.summary}</p>{/each}
						<p><a href="/review">Claude's suggestions</a></p>
					{/if}

					<p><a href="/parts">Parts</a> - <a href="/alerts">Notifications</a></p>
				{/if}
			</div>
		</section>
	</main>
{/if}
