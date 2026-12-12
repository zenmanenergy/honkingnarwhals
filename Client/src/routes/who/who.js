import { memberFetch } from '$lib/memberFetch.js';

export const fetchWho = () => memberFetch('/api/setup/status');
export const sendCheck = (id) => memberFetch(`/api/setup/check?${new URLSearchParams({ id })}`);
export const sendReminder = () => memberFetch('/api/setup/remind');

export const STATES = {
	app: 'Home Screen app, notifications on',
	browser: 'Notifications on, in a browser',
	quiet: 'Signed in, notifications off',
	none: 'Not set up',
	blocked: 'Not approved to sign in'
};
export const isReady = (person) => person.state === 'app' || person.state === 'browser';

// The server keeps times in UTC.
export const when = (text) => new Date(`${text.replace(' ', 'T')}Z`).toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
