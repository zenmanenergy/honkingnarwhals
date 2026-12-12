import { memberFetch } from '$lib/memberFetch.js';

export const fetchParts = () => memberFetch('/api/parts');
export const fetchMe = () => memberFetch('/api/member/me');
export const savePart = (fields) => memberFetch(`/api/parts/save?${new URLSearchParams(fields)}`);
