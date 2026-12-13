import { memberFetch } from '$lib/memberFetch.js';
import { removePicture } from '../pictures/pictures.js';

export { removePicture };
export const fetchProfile = () => memberFetch('/api/profile');
export const saveDetails = (details) => memberFetch('/api/profile/save', details);
export const addParent = (parent) => memberFetch('/api/profile/parent', parent);
export const removeParent = (parentId) => memberFetch(`/api/profile/parent/remove?${new URLSearchParams({ parentId })}`);
export const cancelRequest = (id) => memberFetch(`/api/profile/parent/cancel?${new URLSearchParams({ id })}`);
export const changePassword = (current, password) => memberFetch('/api/profile/password', { current, password });
export const savePicture = (image) => memberFetch('/api/avatars/save', { image });

const SIDE = 128;

// Cuts the middle square out of a photo and shrinks it on the phone, so the full photo (and where it was taken) is never sent.
export async function shrink(file) {
	const address = URL.createObjectURL(file);
	try {
		const photo = new Image();
		photo.src = address;
		await photo.decode();
		const side = Math.min(photo.naturalWidth, photo.naturalHeight);
		const canvas = document.createElement('canvas');
		canvas.width = canvas.height = SIDE;
		const context = canvas.getContext('2d');
		context.fillStyle = 'white';
		context.fillRect(0, 0, SIDE, SIDE);
		context.drawImage(photo, (photo.naturalWidth - side) / 2, (photo.naturalHeight - side) / 2, side, side, 0, 0, SIDE, SIDE);
		return canvas.toDataURL('image/jpeg', 0.8);
	} finally {
		URL.revokeObjectURL(address);
	}
}
