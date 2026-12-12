import { dev } from '$app/environment';

// The dev site serves its API from its own address; the live site uses data.
const onDevSite = typeof location !== 'undefined' && location.hostname === 'dev.honkingnarwhals.com';
export const API_URL = dev ? 'http://localhost:5000' : onDevSite ? '' : 'https://data.honkingnarwhals.com';
export const CONTACT_EMAIL = 'steve@roadsteadhighschool.com';
// Optional link to a general Scrum video, shown on /sprint/how. Empty hides it.
export const SCRUM_VIDEO_URL = '';
export const PAYMENT_URL = 'https://www.zeffy.com/en-US/ticketing/team-9214-membership';
