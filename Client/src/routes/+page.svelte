<script>
	import { onMount } from 'svelte';
	import { fadeIn } from '$lib/fadeIn.js';

	// YouTube's player loads only when someone presses play.
	const VIDEO_ID = '_fybREErgyM';

	let isLoading = $state(true);
	let playing = $state(false);

	onMount(() => {
		isLoading = false;
	});
</script>

<svelte:head>
	<title>Honking Narwhals - FIRST Robotics Team 9214</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<header class="hero">
			<div class="hero-overlay">
				<div class="hero-content">
					<h2>Welcome to the Honking Narwhals</h2>
					<p>FIRST Robotics Team 9214 | Norfolk, VA</p>
				</div>
			</div>
		</header>

		<main>
			<section class="info-section">
				<div class="container">
					<h2>What is FIRST Robotics?</h2>
					<p>FIRST (For Inspiration and Recognition of Science and Technology) Robotics Competition is an international high school robotics competition. Each year, teams of high school students, coaches, and mentors work during a six-week period to build robots capable of competing in that year's game that weigh up to 125 pounds.</p>

					<p>FIRST Robotics combines the excitement of sport with the rigors of science and technology. Under strict rules, limited time and resources, teams of students are challenged to raise funds, design a team brand, hone teamwork skills, and build and program industrial-size robots to play a difficult field game against like-minded competitors.</p>
				</div>
			</section>

			<section class="benefits-section">
				<div class="container">
					<h2>What Students Will Gain</h2>
					<div class="benefits-grid">
						<div class="benefit-card" use:fadeIn>
							<h3>🔧 Technical Skills</h3>
							<p>Learn engineering, programming, CAD design, and robotics fundamentals through hands-on experience.</p>
						</div>
						<div class="benefit-card" use:fadeIn>
							<h3>🤝 Teamwork</h3>
							<p>Collaborate with peers and mentors to solve complex problems and build something amazing together.</p>
						</div>
						<div class="benefit-card" use:fadeIn>
							<h3>💼 Leadership</h3>
							<p>Develop leadership and project management skills that will benefit you in college and career.</p>
						</div>
						<div class="benefit-card" use:fadeIn>
							<h3>🎓 Scholarships</h3>
							<p>Access to millions of dollars in FIRST scholarships from participating colleges and universities.</p>
						</div>
						<div class="benefit-card" use:fadeIn>
							<h3>🌟 Professional Network</h3>
							<p>Connect with industry professionals, mentors, and peers from around the world.</p>
						</div>
						<div class="benefit-card" use:fadeIn>
							<h3>🏆 Competition Experience</h3>
							<p>Participate in regional and national competitions, showcasing your team's innovation and skills.</p>
						</div>
					</div>
				</div>
			</section>

			<section class="video-section">
				<div class="container">
					<div class="video-container">
						{#if playing}
							<iframe src="https://www.youtube.com/embed/{VIDEO_ID}?autoplay=1" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
						{:else}
							<button type="button" class="video-play" aria-label="Play video" onclick={() => (playing = true)}>
								<img src="https://i.ytimg.com/vi/{VIDEO_ID}/hqdefault.jpg" alt="" loading="lazy">
								<span aria-hidden="true">▶</span>
							</button>
						{/if}
					</div>
				</div>
			</section>

			<section class="location-section">
				<div class="container">
					<h2>Where We Meet</h2>
					<p>We are proudly hosted at <strong><a href="http://www.757makerspace.com" target="_blank" rel="noopener">757 Makerspace</a> - 737 E 23rd St, Norfolk, VA 23504</strong> in Norfolk, Virginia. Our makerspace provides us with the tools, resources, and collaborative environment needed to design and build competitive robots.</p>
				</div>
			</section>

			<section class="meetingtime-section">
				<div class="container">
					<h2>When We Meet</h2>
					<p>We are in the 2027 PreSeason</p>
					<ul>
						<li>Friday 5pm-7pm</li>
					</ul>
					<p>We may add more days when the season starts</p>
				</div>
			</section>

			<section class="cost-section">
				<div class="container">
					<h2>Cost to join</h2>
					<p>$250/student. I know this is high, but the registration for First robotics is $6300, plus we will spend $1000-2000 on parts.
						However! We want you on the team. If cost is an issue, please let me know and we'll figure it out.
					</p>

				</div>
			</section>
			<section class="cost-section">
				<div class="container">
					<h2>Important Dates</h2>
					<ul>
						<li>Kickoff date: 1/9/2027</li>
					</ul>
					<p>More dates coming soon.</p>
				</div>
			</section>
			<section class="cta-section">
				<div class="container">
					<h2>Ready to Join?</h2>
					<p>Join the Honking Narwhals and become part of an exciting journey in robotics and innovation!</p>
					<a href="/join" class="cta-button">Join Our Team</a>
				</div>
			</section>
		</main>
{/if}
