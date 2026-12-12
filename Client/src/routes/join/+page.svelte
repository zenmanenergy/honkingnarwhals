<script>
	import { onMount } from 'svelte';
	import { CONTACT_EMAIL, PAYMENT_URL } from '$lib/config.js';
	import { isStudentInfoCompleted } from '$lib/studentCookie.js';

	let isLoading = $state(true);
	let studentInfoDone = $state(false);

	onMount(() => {
		studentInfoDone = isStudentInfoCompleted();
		isLoading = false;
	});
</script>

<svelte:head>
	<title>Join the Team - Honking Narwhals FIRST Robotics Team 9214</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
			<section class="page-header">
				<div class="container">
					<h1>Join the Honking Narwhals</h1>
				</div>
			</section>

			<section class="content-section">
				<div class="container">
					<h2>Become Part of Our Team</h2>
					<p>We are always looking for passionate, dedicated students who want to learn about robotics, engineering, programming, and teamwork. Whether you're a seasoned builder or have never touched a wrench, there's a place for you on the Honking Narwhals!</p>


					<div class="highlight-box">
						<h3>🤖 Join Team 9214 - Two Simple Steps</h3>
						<p>Ready to become a Honking Narwhal? Follow these two easy steps:</p>

						<div class="join-steps">
							<div class="step-item" class:completed={studentInfoDone}>
								<h4>Step 1: Student Information {studentInfoDone ? '✅' : ''}</h4>
								<p>Fill out our student information form with your details and parent/guardian contact information.</p>
								<a href="/student-info" class="cta-button" class:completed-button={studentInfoDone}>{studentInfoDone ? '✅ Completed' : 'Complete Student Info Form'}</a>
							</div>

							<div class="step-item">
								<h4>Step 2: Pay Team Membership</h4>
								<p class="cost-info">Team membership fee: <strong>$250 per student</strong></p>
								<p>This fee covers competition registration, materials, tools, travel expenses, and team apparel.</p>
								<a href={PAYMENT_URL} class="cta-button" target="_blank" rel="noopener">Pay Team Membership</a>
							</div>
						</div>

						<p><strong>Need Financial Assistance?</strong> If the membership cost is too high for your family, please email <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a> and we'll work out a cost that you can handle.</p>
					</div>

					<h2>Meeting Information</h2>
					<div class="info-box">
						<p><strong>Location:</strong> 757 Makerspace, Norfolk, VA - 737 E 23rd St, Norfolk, VA 23504</p>
						<p><strong>Pre-Season:</strong> Runs from October - January 1 day per week. Meeting times Friday 5:00-7:00PM</p>
						<p><strong>Official Season:</strong> Intensive 6-week period (January-February) leading up to competitions in March 4-6 days per week</p>
					</div>

					<h2>District Events</h2>
					<div class="info-box">
						Not announced yet.

					</div>

					<h2>Regional Events</h2>
					<div class="info-box">
						<p><strong>We have to win Districts first!</strong></p>
					</div>

					<h2>Who Can Join?</h2>
					<p>The Honking Narwhals welcomes high school students from the Norfolk, VA area who are interested in STEM fields. You don't need any prior experience - just enthusiasm and a willingness to learn! If our team has fewer than 25 students, we will accept middle school students.</p>

					<h2>What's Expected of Team Members?</h2>
					<ul class="expectations-list">
						<li><strong>Commitment:</strong> Regular attendance at team meetings and build sessions</li>
						<li><strong>Collaboration:</strong> Working effectively with team members and mentors</li>
						<li><strong>Learning:</strong> Being open to new skills and challenges</li>
						<li><strong>Participation:</strong> Contributing to team activities, competitions, and outreach events</li>
						<li><strong>Professionalism:</strong> Representing the team with integrity and respect</li>
					</ul>

					<h2>No Experience Required!</h2>
					<p>Many of our most successful team members started with no robotics experience. We provide training and mentorship in all areas including:</p>
					<div class="skills-grid">
						<div class="skill-item">CAD</div>
						<div class="skill-item">Robot Programming</div>
						<div class="skill-item">Electronics & Wiring</div>
						<div class="skill-item">Fabrication & Machining</div>
						<div class="skill-item">Project Management</div>
						<div class="skill-item">Marketing & Outreach</div>
						<div class="skill-item">Graphic Design</div>
						<div class="skill-item">Video Production</div>
					</div>





					<h2>Ready to Join?</h2>
					<p>If you're interested in joining the Honking Narwhals or would like more information, please reach out to us. We'd love to hear from you!</p>

					<div class="contact-info">
						<p>For more information about joining Team 9214, email <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a> or visit us at <strong>757 Makerspace</strong> during our meeting times.</p>
					</div>


				</div>
			</section>
		</main>
{/if}
