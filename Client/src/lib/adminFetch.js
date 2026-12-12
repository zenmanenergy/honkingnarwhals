import { goto } from '$app/navigation';
import { SuperFetch } from './SuperFetch.js';
import { clearToken } from './session.js';

// SuperFetch for admin pages: always returns a result, and goes to the login page if the session ended.
export async function adminFetch(path, formData = null) {
	try {
		const result = await SuperFetch(path, formData);
		if (result.loggedOut) {
			clearToken();
			goto('/admin');
		}
		return result;
	} catch (error) {
		console.error(error);
		return { success: false, message: 'Could not reach the server.' };
	}
}
