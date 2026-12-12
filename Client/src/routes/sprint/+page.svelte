<script>
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { getMemberToken } from '$lib/memberSession.js';
	import { daysText, fetchSprint, finishSprint, proposeSprint, saveRetro, setSprintTask, startSprint } from './sprint.js';

	let isLoading = $state(true);
	let data = $state(null);
	let plan = $state(null);
	let days = $state(14);
	let helped = $state('');
	let inWay = $state('');
	let adding = $state('');
	let busy = $state(false);
	let message = $state('');
	let errorMessage = $state('');

	const sprint = $derived(data?.sprint);
	const picked = $derived(plan ? plan.tasks.filter((task) => task.picked).map((task) => task.id) : []);

	async function load() {
		const result = await fetchSprint();
		if (!result.success) {
			errorMessage = result.message;
			return;
		}
		data = result;
		helped = result.mine?.helped ?? '';
		inWay = result.mine?.inWay ?? '';
	}

	async function run(action, after) {
		busy = true;
		message = '';
		errorMessage = '';
		const result = await action();
		if (result.success) {
			after?.(result);
			await load();
		} else {
			errorMessage = result.message;
		}
		busy = false;
	}

	function finish() {
		if (sprint.active && !confirm('Finish this sprint and write the review?')) return;
		run(finishSprint);
	}

	onMount(() => {
		if (!getMemberToken()) return goto('/signin');
		load().then(() => (isLoading = false));
	});
</script>

<svelte:head>
	<title>Sprint - Honking Narwhals</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
		<section class="content-section">
			<div class="container">
				<h2>Sprint</h2>
				<p><a href="/sprint/how">How we sprint</a></p>
				{#if errorMessage}<p class="form-error" role="alert">{errorMessage}</p>{/if}
				{#if message}<p role="status">{message}</p>{/if}

				{#if sprint}
					<div class="sprint-goal">
						<small>{sprint.active ? daysText(sprint.daysLeft) : 'Last sprint'}</small>
						<strong>{sprint.goal}</strong>
						<span>{sprint.done} of {sprint.total} tasks done</span>
					</div>

					{#if sprint.review}
						<h3>Review</h3>
						<p class="summary">{sprint.review}</p>
					{/if}

					{#if data.student && sprint.retroOpen}
						<h3>Two questions</h3>
						<p><small>Mentors can read your answers.</small></p>
						<form class="retro" onsubmit={(event) => { event.preventDefault(); run(() => saveRetro(helped, inWay), () => (message = 'Saved. Thank you.')); }}>
							<label>What helped?<textarea rows="2" maxlength="500" bind:value={helped}></textarea></label>
							<label>What got in the way?<textarea rows="2" maxlength="500" bind:value={inWay}></textarea></label>
							<div class="task-buttons"><button type="submit" class="primary" disabled={busy || !(helped.trim() || inWay.trim())}>Save</button></div>
						</form>
					{/if}

					<h3>Tasks</h3>
					<div class="dash-list">
						{#each data.tasks as task (task.id)}
							<div class="sprint-task">
								<a href="/tasks?task={task.id}">{task.status === 'done' ? 'Done: ' : task.status === 'stuck' ? 'Stuck: ' : ''}{task.title}</a>
								{#if data.lead && sprint.active}<button type="button" class="link-button" disabled={busy} onclick={() => run(() => setSprintTask(task.id, false))}>Take out</button>{/if}
							</div>
						{/each}
					</div>

					{#if data.lead && sprint.active}
						{#if data.others.length}
							<label class="sprint-add">Add a task
								<select bind:value={adding} onchange={() => adding && run(() => setSprintTask(adding, true), () => (adding = ''))}>
									<option value="">Choose</option>
									{#each data.others as task (task.id)}<option value={task.id}>{task.title}</option>{/each}
								</select>
							</label>
						{/if}
					{/if}

					{#if data.lead}
						{#if data.answers.length}
							<h3>Answers</h3>
							{#each data.answers as answer}
								<p class="summary"><strong>{answer.firstName}</strong><br>{#if answer.helped}Helped: {answer.helped}<br>{/if}{#if answer.inWay}In the way: {answer.inWay}{/if}</p>
							{/each}
						{/if}
						<div class="task-buttons">
							<button type="button" disabled={busy} onclick={finish}>{sprint.active ? 'Finish sprint' : 'Rewrite the review'}</button>
						</div>
					{/if}
				{:else}
					<p>No sprint yet.</p>
				{/if}

				{#if data?.lead && !sprint?.active}
					<h3>Next sprint</h3>
					{#if !plan}
						<div class="task-buttons"><button type="button" class="primary" disabled={busy} onclick={() => run(proposeSprint, (result) => (plan = result))}>Propose a sprint</button></div>
					{:else}
						{#if plan.note}<p>{plan.note}</p>{/if}
						<label class="sprint-add">Goal<textarea rows="3" maxlength="300" bind:value={plan.goal}></textarea></label>
						<label class="sprint-add">Length
							<select bind:value={days}>
								<option value={7}>1 week</option>
								<option value={14}>2 weeks</option>
							</select>
						</label>
						<div class="sprint-pick">
							{#each plan.tasks as task (task.id)}
								<label><input type="checkbox" bind:checked={task.picked}> {task.title}</label>
							{/each}
						</div>
						<div class="task-buttons">
							<button type="button" class="primary" disabled={busy || !plan.goal.trim() || !picked.length} onclick={() => run(() => startSprint(plan.goal, picked, days), () => (plan = null))}>Start sprint with {picked.length} tasks</button>
						</div>
					{/if}
				{/if}
			</div>
		</section>
	</main>
{/if}
