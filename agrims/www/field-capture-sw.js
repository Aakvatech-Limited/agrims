// Keeps the field capture page and its assets available offline.
const CACHE = "agrims-field-capture-v1";
const PAGE = "/field-capture";

self.addEventListener("install", (event) => {
	event.waitUntil(caches.open(CACHE).then((cache) => cache.add(PAGE)));
	self.skipWaiting();
});

self.addEventListener("activate", (event) => {
	event.waitUntil(
		caches
			.keys()
			.then((keys) =>
				Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key)))
			)
	);
	self.clients.claim();
});

self.addEventListener("fetch", (event) => {
	const url = new URL(event.request.url);
	if (event.request.method !== "GET" || url.origin !== location.origin) return;
	if (url.pathname.startsWith(PAGE) && event.request.mode === "navigate") {
		event.respondWith(networkFirst(event.request, PAGE));
	} else if (url.pathname.startsWith("/assets/")) {
		event.respondWith(cacheFirst(event.request));
	}
});

async function networkFirst(request, cacheKey) {
	const cache = await caches.open(CACHE);
	try {
		const response = await fetch(request);
		if (response.ok) cache.put(cacheKey, response.clone());
		return response;
	} catch {
		return (await cache.match(cacheKey)) || Response.error();
	}
}

async function cacheFirst(request) {
	const cache = await caches.open(CACHE);
	const cached = await cache.match(request);
	if (cached) return cached;
	const response = await fetch(request);
	if (response.ok) cache.put(request, response.clone());
	return response;
}
