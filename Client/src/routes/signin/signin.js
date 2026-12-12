import { memberFetch } from '$lib/memberFetch.js';

export function requestLink(email) {
	return memberFetch('/api/member/link', { email });
}

export function signIn(email, code) {
	return memberFetch('/api/member/signin', { email, code });
}
