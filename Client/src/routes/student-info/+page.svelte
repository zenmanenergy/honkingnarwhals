<script>
	import { onMount } from 'svelte';
	import { PAYMENT_URL } from '$lib/config.js';
	import { formatPhone, submitStudent } from './studentInfo.js';

	let isLoading = $state(true);
	let isSubmitting = $state(false);
	let saved = $state(false);
	let errorMessage = $state('');
	let age = $state(null);
	// An adult student may sign up without a parent.
	const needParent = $derived(!(age >= 18));

	async function submit(event) {
		event.preventDefault();
		const form = event.currentTarget;
		if (form.password.value !== form.repeat.value) {
			errorMessage = 'The two passwords do not match.';
			return;
		}
		isSubmitting = true;
		errorMessage = await submitStudent(form);
		saved = !errorMessage;
		isSubmitting = false;
	}

	onMount(() => {
		isLoading = false;
	});
</script>

<svelte:head>
	<title>Student Information Form - Honking Narwhals Team 9214</title>
</svelte:head>

{#if isLoading}
	<div class="page-loading"></div>
{:else}
	<main>
			<section class="page-header">
				<div class="container">
					<h1>Student Information Form</h1>
					<p>Step 1 of 2: Tell us about yourself</p>
				</div>
			</section>

			<section class="content-section">
				<div class="container">
					<div class="form-container">
						<h2>Student & Family Information</h2>
						<p>Please fill out all fields below. This information helps us stay in touch with you and your family throughout the robotics season.</p>

						{#if !saved}
	<form class="student-form" onsubmit={submit} oninput={formatPhone}>
							<!-- Student Information -->
							<div class="form-section">
								<h3>Student Information</h3>

								<div class="form-row">
									<div class="form-group">
										<label for="studentFirstName">Student First Name *</label>
										<input type="text" id="studentFirstName" name="studentFirstName" required>
									</div>
									<div class="form-group">
										<label for="studentLastName">Student Last Name *</label>
										<input type="text" id="studentLastName" name="studentLastName" required>
									</div>
								</div>

								<div class="form-row">
									<div class="form-group">
										<label for="studentEmail">Student Email *</label>
										<input type="email" id="studentEmail" name="studentEmail" required>
									</div>
									<div class="form-group">
										<label for="studentPhone">Student Phone</label>
										<input type="tel" id="studentPhone" name="studentPhone">
									</div>
								</div>

								<div class="form-row">
									<div class="form-group">
										<label for="studentAge">Student Age *</label>
										<input type="number" id="studentAge" name="studentAge" min="11" max="19" bind:value={age} required>
									</div>
									<div class="form-group">
										<label for="studentSchool">Student School *</label>
										<input type="text" id="studentSchool" name="studentSchool" required>
									</div>
								</div>

								<div class="form-row">
									<div class="form-group">
										<label for="password">Choose a password (8 or more characters) *</label>
										<input type="password" id="password" name="password" autocomplete="new-password" minlength="8" required>
									</div>
									<div class="form-group">
										<label for="repeat">Password again *</label>
										<input type="password" id="repeat" name="repeat" autocomplete="new-password" required>
									</div>
								</div>
							</div>

							<!-- Parent/Guardian 1 Information -->
							<div class="form-section">
								<h3>Parent/Guardian 1 Information{needParent ? '' : ' (Optional)'}</h3>

								<div class="form-row">
									<div class="form-group">
										<label for="parent1FirstName">First Name *</label>
										<input type="text" id="parent1FirstName" name="parent1FirstName" required={needParent}>
									</div>
									<div class="form-group">
										<label for="parent1LastName">Last Name *</label>
										<input type="text" id="parent1LastName" name="parent1LastName" required={needParent}>
									</div>
								</div>

								<div class="form-row">
									<div class="form-group">
										<label for="parent1Email">Email *</label>
										<input type="email" id="parent1Email" name="parent1Email" required={needParent}>
									</div>
									<div class="form-group">
										<label for="parent1Phone">Phone *</label>
										<input type="tel" id="parent1Phone" name="parent1Phone" required={needParent}>
									</div>
								</div>
							</div>

							<!-- Parent/Guardian 2 Information (Optional) -->
							<div class="form-section">
								<h3>Parent/Guardian 2 Information (Optional)</h3>

								<div class="form-row">
									<div class="form-group">
										<label for="parent2FirstName">First Name</label>
										<input type="text" id="parent2FirstName" name="parent2FirstName">
									</div>
									<div class="form-group">
										<label for="parent2LastName">Last Name</label>
										<input type="text" id="parent2LastName" name="parent2LastName">
									</div>
								</div>

								<div class="form-row">
									<div class="form-group">
										<label for="parent2Email">Email</label>
										<input type="email" id="parent2Email" name="parent2Email">
									</div>
									<div class="form-group">
										<label for="parent2Phone">Phone</label>
										<input type="tel" id="parent2Phone" name="parent2Phone">
									</div>
								</div>
							</div>

							{#if errorMessage}
	<p class="form-error" role="alert">{errorMessage}</p>
	{/if}

	<div class="form-actions">
								<button type="submit" class="cta-button" disabled={isSubmitting}>{isSubmitting ? 'Submitting...' : 'Create account'}</button>
								</div>
						</form>
	{:else}

						<div class="next-steps">
							<h3>✅ Information Received!</h3>
							<p>A mentor will check it. Once approved, sign in with your email and the password you chose. Your parents will be sent a link to choose theirs.</p>
							<p>Now proceed to Step 2:</p>
							<a href={PAYMENT_URL} class="cta-button" target="_blank" rel="noopener">Pay Team Membership ($250)</a>
							<p><small>After completing payment, we'll be in touch with meeting details and next steps!</small></p>
						</div>
	{/if}
					</div>
				</div>
			</section>
		</main>
{/if}
