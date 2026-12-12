import { memberFetch } from '$lib/memberFetch.js';

export const STUCK_REASONS = ['Missing a part', 'Need a mentor', 'Not sure how', 'Something broke'];

export const fetchMe = () => memberFetch('/api/member/me');
export const fetchTasks = () => memberFetch('/api/tasks');
export const taskAction = (action, id = '', value = '') =>
	memberFetch(`/api/tasks/action?${new URLSearchParams({ action, id, value })}`);
export const saveTask = (fields) => memberFetch(`/api/tasks/save?${new URLSearchParams(fields)}`);
export const saveSetting = (name, value) => memberFetch('/api/tasks/setting', { name, value });
export const saveUsual = (userId, on) =>
	memberFetch(`/api/tasks/usual?${new URLSearchParams({ userId, on: on ? '1' : '' })}`);
