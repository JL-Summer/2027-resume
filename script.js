const counterElement = document.getElementById('visitor-count');
const apiEndpoint =
	'https://6i626r6gu7lazb2zrrocdegd340upzpf.lambda-url.ap-northeast-1.on.aws/';

async function updateVisitorCount() {
	try {
		const response = await fetch(apiEndpoint, {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json',
			},
		});

		if (!response.ok) {
			throw new Error(`HTTP error! Status: ${response.status}`);
		}

		const data = await response.json();
		counterElement.textContent = data.views.toLocaleString();
	} catch (error) {
		console.error('Failed to fetch visitor count:', error);
		counterElement.textContent = '—';
	}
}

updateVisitorCount();
