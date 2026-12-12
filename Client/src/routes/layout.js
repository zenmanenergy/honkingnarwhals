export function isActive(pathname, href) {
	if (href === '/join' && pathname.startsWith('/student-info')) return true;
	return href === '/' ? pathname === '/' : pathname.startsWith(href);
}
