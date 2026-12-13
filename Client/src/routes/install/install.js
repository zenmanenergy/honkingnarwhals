// Which steps to show. iPads report themselves as Macs, so touch is checked too.
export function detectPhone() {
	const agent = navigator.userAgent;
	if (window.matchMedia('(display-mode: standalone)').matches || navigator.standalone === true) return { system: 'installed', browser: '' };
	const ios = /iPhone|iPad|iPod/.test(agent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
	if (ios) {
		const browser = /CriOS/.test(agent) ? 'Chrome' : /FxiOS/.test(agent) ? 'Firefox' : /EdgiOS/.test(agent) ? 'Edge' : 'Safari';
		return { system: 'ios', browser };
	}
	return { system: /Android/.test(agent) ? 'android' : 'computer', browser: '' };
}

// Phones and tablets use the team pages only from the Home Screen app. Computers are left alone.
export const mustInstall = () => ['ios', 'android'].includes(detectPhone().system);
