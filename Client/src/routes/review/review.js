import { memberFetch } from '$lib/memberFetch.js';

export const fetchReview = () => memberFetch('/api/review');
export const startReview = () => memberFetch('/api/review/start');
export const applySuggestion = (id, decision) =>
	memberFetch(`/api/review/apply?${new URLSearchParams({ id, decision })}`);

export const APPLY_LABEL = {
	top: 'Move to top',
	due: 'Set due date',
	add_task: 'Add task',
	meeting: 'Put on calendar'
};
