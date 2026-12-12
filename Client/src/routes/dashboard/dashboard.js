import { memberFetch } from '$lib/memberFetch.js';

export const fetchDashboard = () => memberFetch('/api/dashboard');
export const answer = (meetingId, userId, value) =>
	memberFetch(`/api/meetings/rsvp?${new URLSearchParams({ meetingId, userId, answer: value })}`);
export const taskDone = (id) => memberFetch(`/api/tasks/action?${new URLSearchParams({ action: 'done', id })}`);

export const ANSWERS = [['coming', 'Coming'], ['maybe', 'Maybe'], ['cant', "Can't"]];

export function formatWhen(value) {
	return new Date(value).toLocaleString(undefined, { weekday: 'short', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });
}

export const answerOf = (meeting, userId) => meeting.answers.find((row) => row.userId === userId)?.answer ?? '';
export const comingNames = (meeting) => meeting.answers.filter((row) => row.answer === 'coming').map((row) => row.firstName).join(', ');
