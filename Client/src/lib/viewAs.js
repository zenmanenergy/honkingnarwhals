import { memberFetch } from './memberFetch.js';

export const VIEWS = [['', 'Admin'], ['mentor', 'Mentor'], ['student', 'Student'], ['parent', 'Parent']];

export const fetchMe = () => memberFetch('/api/member/me');

// A full load, so every page asks the server again as the new role.
export async function switchView(view) {
	const result = await memberFetch(`/api/member/view?${new URLSearchParams({ view })}`);
	if (result.success) window.location.assign('/dashboard');
	return result;
}
