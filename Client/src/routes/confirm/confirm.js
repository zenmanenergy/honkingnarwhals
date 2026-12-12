import { memberFetch } from '$lib/memberFetch.js';

export const confirmCheck = () => memberFetch('/api/setup/confirm');
