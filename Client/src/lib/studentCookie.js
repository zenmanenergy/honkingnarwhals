const NAME = 'studentInfoCompleted';

export function isStudentInfoCompleted() {
	return document.cookie.split('; ').includes(`${NAME}=true`);
}

export function markStudentInfoCompleted() {
	document.cookie = `${NAME}=true; max-age=${30 * 24 * 60 * 60}; path=/; samesite=lax`;
}
