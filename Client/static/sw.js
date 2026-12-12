// Shows notifications and opens the right page when one is tapped. Nothing is cached.
// Newer iPhones do both themselves from the same message; this covers everything else.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (event) => event.waitUntil(self.clients.claim()));

self.addEventListener('push', (event) => {
	let notice = {};
	try { notice = event.data.json().notification; } catch { /* still show something */ }
	event.waitUntil(Promise.all([
		self.registration.showNotification(notice.title || 'Narwhals', {
			body: notice.body || 'Something new for you.',
			icon: '/icons/icon-192.png',
			data: { url: notice.navigate || '/dashboard' }
		}),
		navigator.setAppBadge?.(Number(notice.app_badge) || 1).catch(() => {})
	]));
});

self.addEventListener('notificationclick', (event) => {
	event.notification.close();
	const url = new URL(event.notification.data?.url || '/dashboard', self.location.origin);
	// Only ever open our own pages.
	const target = url.origin === self.location.origin ? url.href : self.location.origin + '/dashboard';
	event.waitUntil((async () => {
		const [open] = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
		if (!open) return self.clients.openWindow(target);
		await open.focus();
		return open.navigate(target).catch(() => self.clients.openWindow(target));
	})());
});
