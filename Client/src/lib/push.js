import { memberFetch } from './memberFetch.js';

export const fetchPushStatus = () => memberFetch('/api/push/status');
export const setMute = (kind, on) => memberFetch(`/api/push/mute?${new URLSearchParams({ kind, on: on ? '1' : '' })}`);
export const sendTest = () => memberFetch('/api/push/test');
export const sendMessage = (text, students, path) =>
	memberFetch(`/api/push/send?${new URLSearchParams({ text, students, path })}`);

export const isIphone = () => /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
export const isInstalled = () => window.matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
export const isSupported = () => 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;

async function registration() {
	await navigator.serviceWorker.register('/sw.js');
	return navigator.serviceWorker.ready;
}

function toBytes(text) {
	const plain = atob(text.replace(/-/g, '+').replace(/_/g, '/'));
	return Uint8Array.from(plain, (character) => character.charCodeAt(0));
}

async function save(subscription) {
	const { endpoint, keys } = subscription.toJSON();
	return memberFetch('/api/push/subscribe', { endpoint, p256dh: keys.p256dh, auth: keys.auth });
}

// Is this device turned on? Also tells the server again, in case someone else signed in here since.
export async function refreshDevice() {
	if (!isSupported() || Notification.permission !== 'granted') return false;
	const subscription = await (await registration()).pushManager.getSubscription();
	if (!subscription) return false;
	return (await save(subscription)).success;
}

// True in the Home Screen app when notifications could be on but are not. A browser tab is never held up,
// and neither is anyone if the server has no keys or the check itself fails.
export async function mustTurnOn() {
	try {
		if (!isInstalled() || !isSupported()) return false;
		if (Notification.permission === 'granted') {
			const registered = await navigator.serviceWorker.getRegistration();
			if (await registered?.pushManager.getSubscription()) return false;
		}
		const status = await fetchPushStatus();
		return !!(status.success && status.publicKey);
	} catch (error) {
		console.error(error);
		return false;
	}
}

const LATER = 'honkingNarwhalsNotifyShown';

// In a browser tab the screen is shown first, once per visit and after each sign-in, but it can be skipped.
export async function shouldOffer() {
	try {
		if (isInstalled() || !isSupported() || sessionStorage.getItem(LATER)) return false;
		if (await refreshDevice()) return false;
		const status = await fetchPushStatus();
		return !!(status.success && status.publicKey);
	} catch (error) {
		console.error(error);
		return false;
	}
}

export function markOffered() {
	try { sessionStorage.setItem(LATER, '1'); } catch { /* storage blocked: it may be shown again */ }
}

export function offerAgain() {
	try { sessionStorage.removeItem(LATER); } catch { /* nothing to clear */ }
}

// Call straight from a button tap: iPhones only ask for permission in answer to one.
export async function turnOn(publicKey) {
	try {
		if (await Notification.requestPermission() !== 'granted') {
			return { success: false, message: 'Notifications are blocked.' };
		}
		const manager = (await registration()).pushManager;
		const subscription = await manager.getSubscription()
			?? await manager.subscribe({ userVisibleOnly: true, applicationServerKey: toBytes(publicKey) });
		return save(subscription);
	} catch (error) {
		console.error(error);
		return { success: false, message: 'Could not turn notifications on.' };
	}
}

// Used by the Turn off button and when signing out.
export async function turnOff() {
	try {
		if (!isSupported()) return;
		const subscription = await (await navigator.serviceWorker.getRegistration())?.pushManager.getSubscription();
		if (!subscription) return;
		await memberFetch('/api/push/unsubscribe', { endpoint: subscription.endpoint });
		await subscription.unsubscribe();
	} catch (error) {
		console.error(error);
	}
}

export function clearBadge() {
	navigator.clearAppBadge?.().catch(() => {});
	memberFetch(`/api/push/seen?installed=${isInstalled() ? '1' : ''}`);
}
