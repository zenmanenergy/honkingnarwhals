export function isActive(pathname, href) {
	if (href === '/join' && pathname.startsWith('/student-info')) return true;
	return href === '/' ? pathname === '/' : pathname.startsWith(href);
}

// Who sees each team page. No list means everyone signed in.
const TEAM_PAGES = [
	{ href: '/dashboard', label: 'Dashboard' },
	{ href: '/chat', label: 'Chat' },
	{ href: '/calendar', label: 'Calendar' },
	{ href: '/tasks', label: 'Tasks' },
	{ href: '/log', label: 'Log' },
	{ href: '/sprint', label: 'Sprint', roles: ['student', 'mentor'] },
	{ href: '/ideas', label: 'Ideas', roles: ['student', 'mentor'] },
	{ href: '/parts', label: 'Parts', roles: ['student', 'mentor'] },
	{ href: '/who', label: 'Who has the app', roles: ['mentor'] },
	{ href: '/review', label: "Claude's suggestions", roles: ['mentor'] },
	{ href: '/admin/users', label: 'Users', roles: ['admin'] },
	{ href: '/approvals', label: 'Sign-ups', roles: ['admin'] },
	{ href: '/profile', label: 'My profile' },
	{ href: '/alerts', label: 'Notifications' }
];

// member is /api/member/me, which already reflects the role an admin has switched to.
export function teamLinks(member) {
	const has = {
		student: !!member?.isStudent,
		mentor: !!(member?.isMentor || member?.isAdmin),
		admin: !!(member?.canSwitch && !member.viewAs)
	};
	return TEAM_PAGES.filter((item) => !item.roles || item.roles.some((role) => has[role]));
}
