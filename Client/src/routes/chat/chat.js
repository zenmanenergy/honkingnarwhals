import { memberFetch } from '$lib/memberFetch.js';

export const fetchChannels = () => memberFetch('/api/chat/channels');
export const fetchMessages = (channel, before = '') =>
	memberFetch(`/api/chat/messages?${new URLSearchParams({ channel, before })}`);
export const fetchSeen = (channel) => memberFetch(`/api/chat/seen?${new URLSearchParams({ channel })}`);
export const sendTyping = (channel) => memberFetch(`/api/chat/typing?${new URLSearchParams({ channel })}`);
export const sendChat = (channel, text) => memberFetch('/api/chat/send', { channel, text });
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
