// Svelte action: cards slide up as they scroll into view.
export function fadeIn(node) {
	node.style.opacity = '0';
	node.style.transform = 'translateY(20px)';
	node.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
	const observer = new IntersectionObserver((entries) => {
		if (entries[0].isIntersecting) {
			node.style.opacity = '1';
			node.style.transform = 'translateY(0)';
			observer.disconnect();
		}
	}, { threshold: 0.1 });
	observer.observe(node);
	return { destroy: () => observer.disconnect() };
}
