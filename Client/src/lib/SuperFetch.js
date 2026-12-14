import { API_URL } from './config.js';
import { getToken } from './session.js';
import { watched } from './busy.svelte.js';

// Pass a plain object as formData to send a POST (login and signup only). Everything else is a GET.
export function SuperFetch(path, formData = null, token = getToken()) {
	return watched(path, () => send(path, formData, token));
}

async function send(path, formData, token) {
	const options = { headers: {} };
	if (token) options.headers.Authorization = `Bearer ${token}`;
	if (formData) {
		options.method = 'POST';
		options.body = new URLSearchParams(formData);
	}

	const response = await fetch(`${API_URL}${path}`, options);
	if (response.status === 429) return { success: false, message: 'Too many tries. Please wait a minute.' };
	if (!response.ok) throw new Error(`Server responded with status ${response.status}`);
	return response.json();
}
