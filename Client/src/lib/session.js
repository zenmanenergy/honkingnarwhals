const KEY = 'honkingNarwhalsAdmin';

export function getToken() {
	try { return sessionStorage.getItem(KEY); } catch { return null; }
}

export function setToken(token) {
	try { sessionStorage.setItem(KEY, token); } catch { /* storage blocked: the login will not stick */ }
}

export function clearToken() {
	try { sessionStorage.removeItem(KEY); } catch { /* nothing to clear */ }
}
