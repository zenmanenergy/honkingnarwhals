import { Calendar } from '@fullcalendar/core';
import dayGridPlugin from '@fullcalendar/daygrid';
import interactionPlugin from '@fullcalendar/interaction';
import timeGridPlugin from '@fullcalendar/timegrid';
import { memberFetch } from '$lib/memberFetch.js';
import { clearMemberToken } from '$lib/memberSession.js';
import { turnOff } from '$lib/push.js';
import { clearToken } from '$lib/session.js';

const pad = (number) => String(number).padStart(2, '0');
const dayText = (date) => `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
const timeText = (date) => `${pad(date.getHours())}:${pad(date.getMinutes())}`;

export const fetchMe = () => memberFetch('/api/member/me');
export const fetchMeeting = (id) => memberFetch(`/api/meetings/${encodeURIComponent(id)}`);
export const suggestMeeting = ({ title, date, start, end }) =>
	memberFetch(`/api/meetings/suggest?${new URLSearchParams({ title, start: `${date}T${start}`, end: `${date}T${end}` })}`);
export const saveRsvp = (meetingId, userId, answer) =>
	memberFetch(`/api/meetings/rsvp?${new URLSearchParams({ meetingId, userId, answer })}`);
export const setStatus = (meetingId, status) =>
	memberFetch(`/api/meetings/status?${new URLSearchParams({ meetingId, status })}`);

// Sessions in the next four weeks, for the list above the calendar.
export async function fetchUpcoming() {
	const now = new Date();
	const later = new Date(now.getTime() + 28 * 86400000);
	const result = await memberFetch(`/api/meetings?${new URLSearchParams({ start: dayText(now), end: dayText(later) })}`);
	if (!result.success) return [];
	return result.meetings.filter((meeting) => meeting.status !== 'cancelled' && new Date(meeting.endsAt) > now)
		.sort((a, b) => a.startsAt.localeCompare(b.startsAt));
}

export function formatShort(meeting) {
	return new Date(meeting.startsAt).toLocaleString(undefined, { weekday: 'short', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });
}

export async function signOut() {
	await turnOff();
	await memberFetch('/api/member/logout');
	clearMemberToken();
	clearToken();
}

export function formatWhen(meeting) {
	const day = new Date(meeting.startsAt).toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric' });
	const time = (value) => new Date(value).toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' });
	return `${day}, ${time(meeting.startsAt)} - ${time(meeting.endsAt)}`;
}

// A click on a day or time slot, or a drag across several, becomes the form's date and times.
function toDraft(selection) {
	const date = dayText(selection.start);
	if (selection.allDay) return { title: '', date, start: '17:00', end: '19:00' };
	let end = selection.end;
	// A single click selects 30 minutes; suggest a 2 hour session instead.
	if (end - selection.start <= 30 * 60000) end = new Date(selection.start.getTime() + 120 * 60000);
	return { title: '', date, start: timeText(selection.start), end: dayText(end) === date ? timeText(end) : '23:59' };
}

// Svelte action: Google Calendar style month and week views.
export function calendar(node, handlers) {
	const narrow = window.matchMedia('(max-width: 768px)').matches;
	const view = new Calendar(node, {
		plugins: [dayGridPlugin, timeGridPlugin, interactionPlugin],
		initialView: narrow ? 'dayGridMonth' : 'timeGridWeek',
		headerToolbar: narrow
			? { left: 'prev,next', center: 'title', right: 'dayGridMonth,timeGridDay' }
			: { left: 'today prev,next', center: 'title', right: 'dayGridMonth,timeGridWeek,timeGridDay' },
		height: narrow ? 480 : 720,
		allDaySlot: false,
		nowIndicator: true,
		scrollTime: '09:00:00',
		selectable: true,
		selectMirror: true,
		longPressDelay: 350,
		select: (selection) => {
			handlers.onSelect(toDraft(selection));
			view.unselect();
		},
		eventClick: (info) => handlers.onOpen(info.event.id),
		events: async (range, success, failure) => {
			const query = new URLSearchParams({ start: dayText(range.start), end: dayText(range.end) });
			const result = await memberFetch(`/api/meetings?${query}`);
			if (!result.success) return failure(new Error(result.message));
			success(result.meetings.map((meeting) => ({
				id: meeting.id,
				title: meeting.title,
				start: meeting.startsAt,
				end: meeting.endsAt,
				classNames: [`meeting-${meeting.status}`]
			})));
		}
	});
	view.render();
	handlers.onReady(() => view.refetchEvents());
	return { destroy: () => view.destroy() };
}
