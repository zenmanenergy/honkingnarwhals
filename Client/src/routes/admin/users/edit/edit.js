import { adminFetch } from '$lib/adminFetch.js';

export function emptyUser() {
	return {
		id: '', firstName: '', lastName: '', email: '', phone: '', address: '', age: '', school: '',
		isStudent: false, isParent: false, isMentor: false, isAdmin: false, canSignIn: false, isScreened: false, usuallyFridays: false, skills: []
	};
}

export async function fetchUser(id) {
	const result = await adminFetch(`/api/users/${encodeURIComponent(id)}`);
	if (!result.success) return result;
	const user = { ...emptyUser(), ...result.user };
	for (const key of ['isStudent', 'isParent', 'isMentor', 'isAdmin', 'canSignIn', 'isScreened', 'usuallyFridays']) user[key] = Boolean(user[key]);
	user.age = user.age ?? '';
	user.skills = [...(user.skills ?? [])];
	return { ...result, user };
}

export function saveUser(user, password) {
	const data = { ...user, password };
	delete data.createdAt;
	for (const key of ['isStudent', 'isParent', 'isMentor', 'isAdmin', 'canSignIn', 'isScreened', 'usuallyFridays']) data[key] = user[key] ? '1' : '';
	data.age = user.age ?? '';
	data.skills = user.skills.join(',');
	return adminFetch('/api/users/save', data);
}

export function deleteUser(id) {
	return adminFetch(`/api/users/delete?${new URLSearchParams({ id })}`);
}

export function findUsers(search, role) {
	return adminFetch(`/api/users?${new URLSearchParams({ search, role, limit: 10 })}`);
}

export function linkUsers(parentId, studentId) {
	return adminFetch(`/api/users/link?${new URLSearchParams({ parentId, studentId })}`);
}

export function unlinkUsers(parentId, studentId) {
	return adminFetch(`/api/users/unlink?${new URLSearchParams({ parentId, studentId })}`);
}

export function resetPassword(id) {
	return adminFetch(`/api/users/reset-password?${new URLSearchParams({ id })}`);
}
