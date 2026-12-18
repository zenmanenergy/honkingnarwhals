import { turnOff } from '$lib/push.js';
import { adminFetch } from '$lib/adminFetch.js';
import { clearToken } from '$lib/session.js';

export const PAGE_SIZE = 50;

export function fetchUsers(search, role, offset) {
	const query = new URLSearchParams({ search, role, limit: PAGE_SIZE, offset });
	return adminFetch(`/api/users?${query}`);
}

export async function logout() {
	await turnOff();
	await adminFetch('/api/admin/logout');
	clearToken();
}

export function roleNames(user) {
	const roles = [['isStudent', 'Student'], ['isParent', 'Parent'], ['isMentor', 'Mentor'], ['isAdmin', 'Admin']];
	return roles.filter(([key]) => user[key]).map(([, name]) => name).join(', ');
}

export function resetPassword(id) {
	return adminFetch(`/api/users/reset-password?${new URLSearchParams({ id })}`);
}
