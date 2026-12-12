<script>
	import { onMount } from 'svelte';
	import { fadeIn } from '$lib/fadeIn.js';

	let isLoading = $state(true);

	onMount(() => {
		isLoading = false;
	});
</script>

<svelte:head>
	<title>About Us - Honking Narwhals FIRST Robotics Team 9214</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
			<section class="page-header">
				<div class="container">
					<h1>About the Honking Narwhals</h1>
				</div>
			</section>

			<section class="content-section">
				<div class="container">
					<h2>Our Story</h2>
					<p>The Honking Narwhals, FIRST Robotics Team 9214, is a dedicated group of high school students in the Norfolk Va Area, united by our passion for science, technology, engineering, and mathematics (STEM). Our team name represents our unique spirit - just like the narwhal's distinctive tusk, we stand out in our creativity and innovation.</p>

					<h2>Our Mission</h2>
					<p>Our mission is to inspire young people to be science and technology leaders by engaging them in exciting mentor-based programs that build engineering and technology skills, inspire innovation, and foster well-rounded life capabilities including self-confidence, communication, and leadership.</p>

					<h2>Our Home</h2>
					<p>We are proud to call <strong>757 Makerspace</strong> our home. This incredible facility in Norfolk, VA provides us with access to professional-grade equipment, tools, and a collaborative environment that fosters creativity and innovation. The makerspace allows us to prototype, design, and build our competition robots while learning real-world engineering skills.</p>

					<h2>Team Structure</h2>
					<div class="team-roles">
						<div class="role-card" use:fadeIn>
							<h3>Design & Build Team</h3>
							<p>Responsible for mechanical design, fabrication, and assembly of the robot.</p>
						</div>
						<div class="role-card" use:fadeIn>
							<h3>Programming Team</h3>
							<p>Develops the code that brings our robot to life and makes it competitive.</p>
						</div>
						<div class="role-card" use:fadeIn>
							<h3>Strategy & Scouting</h3>
							<p>Analyzes game rules, develops competition strategies, and scouts other teams.</p>
						</div>
						<div class="role-card" use:fadeIn>
							<h3>Business & Outreach</h3>
							<p>Manages fundraising, sponsorships, marketing, and community engagement.</p>
						</div>
					</div>

					<h2>Core Values</h2>
					<ul class="values-list">
						<li><strong>Coopertition®</strong> - Displaying unqualified kindness and respect in the face of fierce competition</li>
						<li><strong>Gracious Professionalism®</strong> - Competing with high-quality work while maintaining respect and compassion</li>
						<li><strong>Innovation</strong> - Pursuing creative and unique solutions to challenges</li>
						<li><strong>Teamwork</strong> - Working together to achieve our common goals</li>
						<li><strong>Learning</strong> - Continuously growing our knowledge and skills</li>
					</ul>
				</div>
			</section>
		</main>
{/if}
