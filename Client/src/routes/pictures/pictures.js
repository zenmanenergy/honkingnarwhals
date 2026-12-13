import { memberFetch } from '$lib/memberFetch.js';

export const fetchPictures = () => memberFetch('/api/avatars/all');
export const removePicture = (userId = '') => memberFetch(`/api/avatars/delete?${new URLSearchParams({ userId })}`);
