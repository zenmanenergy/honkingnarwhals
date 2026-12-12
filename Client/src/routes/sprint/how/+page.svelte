<script>
	import { SCRUM_VIDEO_URL } from '$lib/config.js';

	const STEPS = [
		['One goal', 'Each sprint lasts two weeks and has one goal you can check by watching or testing, like "the robot drives straight under its own power".'],
		['A short task list', 'A mentor approves the tasks for the sprint. When you need a new task, the app gives you one of these first.'],
		['A five minute huddle', 'At the start of a session, say what you are doing and what is in your way. Then get building.'],
		['Stuck? Say so', 'Tap Stuck on your task. Do not wait for the next huddle.'],
		['Look back', 'Near the end, answer two questions: what helped, and what got in the way. The team reads the review and picks the next goal.']
	];
</script>

<svelte:head>
	<title>How we sprint - Honking Narwhals</title>
</svelte:head>

<main>
	<section class="content-section">
		<div class="container">
			<h2>How we sprint</h2>
			<p>We build the robot in short rounds, so we find out early when something is not working.</p>
			<ol class="how-steps">
				{#each STEPS as [title, text]}
					<li><strong>{title}</strong><br>{text}</li>
				{/each}
			</ol>
			{#if SCRUM_VIDEO_URL}
				<p><a href={SCRUM_VIDEO_URL} target="_blank" rel="noopener">Watch: how Scrum works</a>. Full Scrum has more roles and meetings than we use.</p>
			{/if}
			<p><a href="/sprint">Back to the sprint</a></p>
		</div>
	</section>
</main>
