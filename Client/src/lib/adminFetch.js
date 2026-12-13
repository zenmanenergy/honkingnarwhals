import { goto } from '$app/navigation';
import { SuperFetch } from './SuperFetch.js';
import { getMemberToken } from './memberSession.js';
import { clearToken, getToken } from './session.js';

// SuperFetch for admin pages: always returns a result. Works with the admin login, or with the
// ordinary sign-in of someone who is an admin, and goes to the login page if neither will do.
export async function adminFetch(path, formData = null) {
	try {
		const adminToken = getToken();
		let result = await SuperFetch(path, formData, adminToken || getMemberToken());
		if (result.loggedOut && adminToken) {
			clearToken();
			const mine = getMemberToken();
			if (mine) result = await SuperFetch(path, formData, mine);
		}
		if (result.loggedOut) goto('/admin');
		return result;
	} catch (error) {
		console.error(error);
		return { success: false, message: 'Could not reach the server.' };
	}
}
