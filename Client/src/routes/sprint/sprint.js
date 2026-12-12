import { memberFetch } from '$lib/memberFetch.js';

export const fetchSprint = () => memberFetch('/api/sprint');
export const proposeSprint = () => memberFetch('/api/sprint/propose');
export const startSprint = (goal, tasks, days) => memberFetch('/api/sprint/start', { goal, tasks: tasks.join(','), days: String(days) });
export const setSprintTask = (task, on) => memberFetch(`/api/sprint/task?${new URLSearchParams({ task, on: on ? '1' : '' })}`);
export const finishSprint = () => memberFetch('/api/sprint/finish');
export const saveRetro = (helped, inWay) => memberFetch('/api/sprint/retro', { helped, inWay });

export const daysText = (days) => (days > 1 ? `${days} days left` : days === 1 ? '1 day left' : days === 0 ? 'Last day' : 'Over');
