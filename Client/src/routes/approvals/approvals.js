import { adminFetch } from '$lib/adminFetch.js';
import { memberFetch } from '$lib/memberFetch.js';
import { getMemberToken } from '$lib/memberSession.js';

// An admin may be signed in as a member (on their phone) or on the admin page.
const send = (path) => (getMemberToken() ? memberFetch(path) : adminFetch(path));

export const fetchSignups = () => send('/api/signups');
export const approve = (id) => send(`/api/signups/approve?${new URLSearchParams({ id })}`);
export const reject = (id) => send(`/api/signups/reject?${new URLSearchParams({ id })}`);
export const approveChange = (id) => send(`/api/signups/family/approve?${new URLSearchParams({ id })}`);
export const rejectChange = (id) => send(`/api/signups/family/reject?${new URLSearchParams({ id })}`);
export const makeLink = (userId) => send(`/api/signups/link?${new URLSearchParams({ userId })}`);

export function textHref(phone, link) {
	const digits = phone.replace(/\D/g, '');
	const number = digits.length === 10 ? `+1${digits}` : digits;
	return `sms:${number}?&body=${encodeURIComponent(`Honking Narwhals: set your password here ${link}`)}`;
}

export const mailHref = (email, link) =>
	`mailto:${email}?subject=${encodeURIComponent('Your Honking Narwhals account')}&body=${encodeURIComponent(`Set your password here:\n\n${link}`)}`;
