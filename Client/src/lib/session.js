const KEY = 'honkingNarwhalsAdmin';

export function getToken() {
	try { return localStorage.getItem(KEY); } catch { return null; }
}

export function setToken(token) {
	try { localStorage.setItem(KEY, token); } catch { /* storage blocked: the login will not stick */ }
}

export function clearToken() {
	try { localStorage.removeItem(KEY); } catch { /* nothing to clear */ }
}
