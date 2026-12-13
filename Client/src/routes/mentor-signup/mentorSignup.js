import { SuperFetch } from '$lib/SuperFetch.js';

// Returns an empty string on success, otherwise the message to show.
export async function submitMentor(details) {
	try {
		const result = await SuperFetch('/api/students/signup', { kind: 'mentor', ...details });
		return result.success ? '' : result.message;
	} catch (error) {
		console.error(error);
		return 'Could not reach the server. Please try again.';
	}
}
