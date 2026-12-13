const COLOURS = ['#1f6f8b', '#8b3a62', '#2e7d32', '#a0522d', '#5b4b8a', '#9a6b00', '#b03a2e', '#35586c'];

export const initials = (name) => name.split(/\s+/).filter(Boolean).slice(0, 2).map((part) => part[0].toUpperCase()).join('');
// The same person always gets the same colour.
export const colourOf = (id) => COLOURS[[...(id || '')].reduce((sum, character) => sum + character.charCodeAt(0), 0) % COLOURS.length];
