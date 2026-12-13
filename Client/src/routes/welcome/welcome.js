import { SuperFetch } from '$lib/SuperFetch.js';

export async function setPassword(token, password) {
	try {
		return await SuperFetch('/api/welcome', { token, password }, '');
	} catch (error) {
		console.error(error);
		return { success: false, message: 'Could not reach the server.' };
	}
}
