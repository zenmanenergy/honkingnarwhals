import { getToken } from './session.js';

const KEY = 'honkingNarwhalsMember';

// Falls back to the admin login, so an admin can use the calendar without a member account.
export function getMemberToken() {
	try { return localStorage.getItem(KEY) || getToken() || ''; } catch { return getToken() || ''; }
}

export function setMemberToken(token) {
	try { localStorage.setItem(KEY, token); } catch { /* storage blocked: the sign-in will not stick */ }
}

export function clearMemberToken() {
	try { localStorage.removeItem(KEY); } catch { /* nothing to clear */ }
}
