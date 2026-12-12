import { memberFetch } from '$lib/memberFetch.js';

export const fetchLogs = () => memberFetch('/api/logs');
export const fetchLog = (id) => memberFetch(`/api/logs/${encodeURIComponent(id)}`);
export const sendLog = (id, text, students) =>
	memberFetch('/api/logs/message', { id, text, students: students.join(',') });
export const deleteLog = (id) => memberFetch(`/api/logs/delete?${new URLSearchParams({ id })}`);
export const addTask = (title) =>
	memberFetch(`/api/tasks/save?${new URLSearchParams({ action: 'add', title })}`);
export const fetchMe = () => memberFetch('/api/member/me');
