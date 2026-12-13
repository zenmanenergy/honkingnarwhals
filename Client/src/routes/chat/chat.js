import { memberFetch } from '$lib/memberFetch.js';

export const fetchChannels = () => memberFetch('/api/chat/channels');
export const fetchMessages = (channel, before = '') =>
	memberFetch(`/api/chat/messages?${new URLSearchParams({ channel, before })}`);
export const fetchSeen = (channel) => memberFetch(`/api/chat/seen?${new URLSearchParams({ channel })}`);
export const sendTyping = (channel) => memberFetch(`/api/chat/typing?${new URLSearchParams({ channel })}`);
export const sendChat = (channel, text, photo = null) => memberFetch('/api/chat/send', { channel, text, ...photo });
export const fetchPhoto = (id) => memberFetch(`/api/chat/photo?${new URLSearchParams({ id })}`);
export const moderate = (id, action) => memberFetch(`/api/chat/moderate?${new URLSearchParams({ id, action })}`);
export const setChannelMute = (channel, muted) =>
	memberFetch(`/api/push/mute?${new URLSearchParams({ kind: `c-${channel}`, on: muted ? '1' : '' })}`);

export const fetchPictures = (ids) => memberFetch(`/api/avatars?${new URLSearchParams({ ids: ids.join(',') })}`);

export function typingLine(names) {
	if (!names.length) return '';
	if (names.length > 2) return 'Several people are typing...';
	return `${names.join(' and ')} ${names.length > 1 ? 'are' : 'is'} typing...`;
}

// sentAt is in microseconds.
export const dayOf = (message) => new Date(message.sentAt / 1000).toLocaleDateString(undefined, { weekday: 'long', month: 'short', day: 'numeric' });
export const timeOf = (message) => new Date(message.sentAt / 1000).toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' });

// Newer copies replace older ones, so removals show up.
export function merge(current, incoming) {
	const byId = new Map(current.map((message) => [message.id, message]));
	for (const message of incoming) byId.set(message.id, message);
	return [...byId.values()].sort((a, b) => a.sentAt - b.sentAt);
}

// Shrinks a photo on the phone before it is sent. Redrawing it also leaves behind where and when it was taken.
export async function preparePhoto(file) {
	const address = URL.createObjectURL(file);
	try {
		const photo = new Image();
		photo.src = address;
		await photo.decode();
		const canvas = document.createElement('canvas');
		const context = canvas.getContext('2d');
		let longest = 1280;
		let quality = 0.75;
		let image = '';
		do {
			const scale = Math.min(1, longest / Math.max(photo.naturalWidth, photo.naturalHeight));
			canvas.width = Math.max(1, Math.round(photo.naturalWidth * scale));
			canvas.height = Math.max(1, Math.round(photo.naturalHeight * scale));
			context.fillStyle = 'white';
			context.fillRect(0, 0, canvas.width, canvas.height);
			context.drawImage(photo, 0, 0, canvas.width, canvas.height);
			image = canvas.toDataURL('image/jpeg', quality);
			longest *= 0.8;
			quality = Math.max(0.5, quality - 0.05);
		} while (image.length > 290000 && longest > 200);
		return { image, width: canvas.width, height: canvas.height };
	} finally {
		URL.revokeObjectURL(address);
	}
}
