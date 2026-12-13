import { dev } from '$app/environment';

// The site and its API share one address. In development the API runs on its own port.
export const API_URL = dev ? 'http://localhost:5000' : '';
export const CONTACT_EMAIL = 'steve@roadsteadhighschool.com';
// Optional link to a general Scrum video, shown on /sprint/how. Empty hides it.
export const SCRUM_VIDEO_URL = '';
export const PAYMENT_URL = 'https://www.zeffy.com/en-US/ticketing/team-9214-membership';
