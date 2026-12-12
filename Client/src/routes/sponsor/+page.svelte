<script>
	import { onMount } from 'svelte';
	import { CONTACT_EMAIL } from '$lib/config.js';
	import { fadeIn } from '$lib/fadeIn.js';

	let isLoading = $state(true);

	onMount(() => {
		isLoading = false;
	});
</script>

<svelte:head>
	<title>Sponsor the Team - Honking Narwhals FIRST Robotics Team 9214</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
			<section class="page-header">
				<div class="container">
					<h1>Sponsor the Honking Narwhals</h1>
				</div>
			</section>

			<section class="content-section">
				<div class="container">
					<div class="highlight-box">
						<h3>💰 Team Sponsorship</h3>
						<p>We have one goal this year, SWERVE wheels! Unfortunately they cost about $5000. So any amount you can donate gets us closer to that goal!</p>
						<a href="https://www.zeffy.com/en-US/donation-form/donate-to-the-honking-narwhals" class="cta-button" target="_blank" rel="noopener">Sponsor the Honking Narwhals!</a>

					</div>
					<h2>Partner With Us</h2>
					<p>The Honking Narwhals are seeking partnerships with local businesses, organizations, and individuals who share our commitment to inspiring the next generation of engineers, scientists, and leaders. Your sponsorship directly impacts our ability to compete, learn, and grow.</p>

					<h2>Why Sponsor Our Team?</h2>
					<div class="benefits-grid">
						<div class="benefit-card" use:fadeIn>
							<h3>🎓 Invest in Education</h3>
							<p>Support STEM education and inspire students to pursue careers in science and technology.</p>
						</div>
						<div class="benefit-card" use:fadeIn>
							<h3>🌟 Community Impact</h3>
							<p>Make a tangible difference in the Norfolk community and support local youth.</p>
						</div>
						<div class="benefit-card" use:fadeIn>
							<h3>📣 Brand Visibility</h3>
							<p>Gain exposure at competitions, events, and through our team's marketing materials.</p>
						</div>
						<div class="benefit-card" use:fadeIn>
							<h3>🤝 Talent Pipeline</h3>
							<p>Connect with motivated, talented students who may become future employees.</p>
						</div>
					</div>

					<h2>What Does Your Sponsorship Support?</h2>
					<p>Funds raised through sponsorships help us cover essential costs including:</p>
					<ul class="support-list">
						<li>Competition registration fees and travel expenses</li>
						<li>Robot materials, parts, and components</li>
						<li>Tools and equipment maintenance</li>
						<li>Team uniforms and promotional materials</li>
						<li>Workshop space and utilities at 757 Makerspace</li>
						<li>Training and educational resources</li>
						<li>Community outreach and STEM promotion activities</li>
					</ul>

					<h2>Sponsorship Levels</h2>
					<div class="sponsorship-tiers">
						<div class="tier-card" use:fadeIn>
							<h3>🥉 Bronze Sponsor</h3>
							<p class="tier-amount">$500 - $999</p>
							<ul>
								<li>Logo on team website</li>
								<li>Recognition on social media</li>
								<li>Thank you letter</li>
							</ul>
						</div>
						<div class="tier-card" use:fadeIn>
							<h3>🥈 Silver Sponsor</h3>
							<p class="tier-amount">$1,000 - $2,499</p>
							<ul>
								<li>All Bronze benefits</li>
								<li>Logo on team t-shirts</li>
								<li>Recognition at competitions</li>
								<li>Invitations to team events</li>
							</ul>
						</div>
						<div class="tier-card" use:fadeIn>
							<h3>🥇 Gold Sponsor</h3>
							<p class="tier-amount">$2,500 - $4,999</p>
							<ul>
								<li>All Silver benefits</li>
								<li>Prominent logo placement on robot</li>
								<li>Featured sponsor recognition</li>
								<li>Company profile on our website</li>
							</ul>
						</div>
						<div class="tier-card featured" use:fadeIn>
							<h3>💎 Platinum Sponsor</h3>
							<p class="tier-amount">$5,000+</p>
							<ul>
								<li>All Gold benefits</li>
								<li>Naming rights opportunity</li>
								<li>Exclusive partnership recognition</li>
								<li>Speaking opportunity at team events</li>
								<li>Custom benefits package</li>
							</ul>
						</div>
					</div>

					<h2>In-Kind Donations</h2>
					<p>We also welcome in-kind donations of materials, equipment, services, or expertise. If your company can provide tools, parts, software licenses, mentorship, or other resources, please reach out!</p>

					<h2>Get Involved</h2>
					<p>Beyond financial support, we welcome mentors who can share their professional expertise with our students. Whether you're an engineer, programmer, designer, or business professional, your knowledge can help shape the next generation.</p>

					<div class="contact-section">
						<h2>Become a Sponsor Today</h2>
						<p>If you're interested in sponsoring the Honking Narwhals or would like more information about partnership opportunities, please contact us:</p>
						<div class="contact-info">
							<p><strong>Team 9214 - Honking Narwhals</strong></p>
							<p><a href="http://www.757makerspace.com" target="_blank" rel="noopener">757 Makerspace</a> - 737 E 23rd St, Norfolk, VA 23504</p>
							<p><a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p>
						</div>
						<p>We look forward to partnering with you to inspire the next generation of innovators!</p>
					</div>

				</div>
			</section>
		</main>
{/if}
