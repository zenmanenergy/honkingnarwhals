import { memberFetch } from '$lib/memberFetch.js';

export function signIn(email, password, newPassword) {
	return memberFetch('/api/member/signin', { email, password, newPassword });
}
