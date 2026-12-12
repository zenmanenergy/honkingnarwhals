import { goto } from '$app/navigation';
import { SuperFetch } from './SuperFetch.js';
import { clearMemberToken, getMemberToken } from './memberSession.js';

// SuperFetch for calendar pages: always returns a result, and goes to sign-in if the session ended.
export async function memberFetch(path, formData = null) {
	try {
		const result = await SuperFetch(path, formData, getMemberToken());
		if (result.loggedOut) {
			clearMemberToken();
			goto('/signin');
		}
		return result;
	} catch (error) {
		console.error(error);
		return { success: false, message: 'Could not reach the server.' };
	}
}
