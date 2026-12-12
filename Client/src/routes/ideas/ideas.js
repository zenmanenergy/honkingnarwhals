import { memberFetch } from '$lib/memberFetch.js';

export const fetchIdeas = () => memberFetch('/api/ideas');
export const fetchIdea = (id) => memberFetch(`/api/ideas/${encodeURIComponent(id)}`);
export const sendMessage = (id, text) => memberFetch('/api/ideas/message', { id, text });
export const reviewIdea = (id, decision, skip = []) =>
	memberFetch(`/api/ideas/review?${new URLSearchParams({ id, decision, skip: skip.join(',') })}`);
export const fetchMe = () => memberFetch('/api/member/me');

export const STATUS = {
	thinking: 'Claude is working',
	asking: 'Claude has a question',
	ready: 'Waiting for mentor approval',
	approved: 'Approved',
	rejected: 'Not approved',
	error: 'Something went wrong'
};
