import { SuperFetch } from '$lib/SuperFetch.js';
import { setToken } from '$lib/session.js';

export async function login(form) {
	try {
		const result = await SuperFetch('/api/admin/login', Object.fromEntries(new FormData(form)));
		if (!result.success) return result.message;
		setToken(result.token);
		return '';
	} catch (error) {
		console.error(error);
		return 'Could not reach the server.';
	}
}
