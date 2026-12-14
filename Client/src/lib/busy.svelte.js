// Drives the spinner. A request shows it when it follows a tap, so the chat's regular checks do not.
let count = $state(0);
let tappedAt = 0;
let finishedAt = 0;

export const isBusy = () => count > 0;

// Background work that should never show the spinner, even right after a tap.
const QUIET = ['/api/chat/typing', '/api/chat/seen', '/api/chat/photo', '/api/push/seen', '/api/member/me'];

const TAPPABLE = 'button, a, select, summary, input[type="checkbox"], input[type="radio"], input[type="submit"], input[type="file"]';

export function noteTap(event) {
	if (event.type === 'submit' || event.target.closest?.(TAPPABLE)) tappedAt = Date.now();
}

// For waits that are not a request to the server, such as preparing a photo.
export async function working(task) {
	count += 1;
	try {
		return await task();
	} finally {
		count -= 1;
		finishedAt = Date.now();
	}
}

export function watched(path, request) {
	const now = Date.now();
	// The last two cover a second request that follows the first, such as reloading after a save.
	const wanted = now - tappedAt < 700 || count > 0 || now - finishedAt < 100;
	return wanted && !QUIET.includes(path.split('?')[0]) ? working(request) : request();
}
