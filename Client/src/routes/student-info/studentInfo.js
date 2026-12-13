import { SuperFetch } from '$lib/SuperFetch.js';
import { markStudentInfoCompleted } from '$lib/studentCookie.js';

// Returns an empty string on success, otherwise the message to show.
export async function submitStudent(form) {
	try {
		const result = await SuperFetch('/api/students/signup', Object.fromEntries([...new FormData(form)].filter(([name]) => name !== 'repeat')));
		if (!result.success) return result.message;
		markStudentInfoCompleted();
		return '';
	} catch (error) {
		console.error(error);
		return 'There was an error submitting your information. Please try again or contact us directly.';
	}
}

export function formatPhone(event) {
	const input = event.target;
	if (input.type !== 'tel') return;
	const digits = input.value.replace(/\D/g, '');
	if (digits.length === 10) input.value = `(${digits.slice(0, 3)}) ${digits.slice(3, 6)}-${digits.slice(6)}`;
}
