const DATA_FILES = {
	cards: "ai/enriched.json",
	bracket1: "ai/enriched.1.json",
	commanders: "ai/enriched.commanders.json",
	commanders_bracket1: "ai/enriched.commanders.1.json",
};

const BATCH_SIZE = 48;
const cache = {};
let state = {
	dataset: "commanders", // Commanders is the default main view
	tier: 5,
	search: "",
	colors: new Set(),
	filtered: [],
	renderedCount: 0,
};

const gridEl = document.getElementById("card-grid");
const statusEl = document.getElementById("status-line");
const sentinelEl = document.getElementById("scroll-sentinel");
const searchEl = document.getElementById("search-input");

async function loadDataset(key) {
	if (cache[key]) return cache[key];
	statusEl.textContent = `Loading ${key} data…`;
	const res = await fetch(DATA_FILES[key]);
	if (!res.ok) throw new Error(`Could not load ${DATA_FILES[key]} (HTTP ${res.status})`);
	const data = await res.json();
	cache[key] = Object.entries(data).map(([name, info]) => ({ name, ...info }));
	return cache[key];
}

function matchesColor(cardCI) {
	if (state.colors.size === 0) return true;
	const ci = cardCI || [];
	if (state.colors.has("C")) return ci.length === 0;
	return [...state.colors].every(c => ci.includes(c));
}

async function render() {
	const targetKey =
	state.tier === 1
		? state.dataset === "commanders"
		? "commanders_bracket1"
		: "bracket1"
		: state.dataset;

	let rows;
	try {
		rows = await loadDataset(targetKey);
	} catch (err) {
		gridEl.innerHTML = "";
		statusEl.textContent = err.message + " — run enrich_json.py to generate this file.";
		return;
	}

	const q = state.search.trim().toLowerCase();
	state.filtered = rows.filter(c =>
		c.tier === state.tier &&
		(!q || c.name.toLowerCase().includes(q)) &&
		matchesColor(c.ci)
	);

	// Sort by expected games ascending (most played first)
	state.filtered.sort((a, b) => (a.expected ?? Infinity) - (b.expected ?? Infinity));

	gridEl.innerHTML = "";
	state.renderedCount = 0;
	statusEl.textContent = `Showing ${state.filtered.length.toLocaleString()} cards in Bracket ${state.tier} (${targetKey}).`;
	appendBatch();
}

function appendBatch() {
	const slice = state.filtered.slice(state.renderedCount, state.renderedCount + BATCH_SIZE);
	if (slice.length === 0) {
		sentinelEl.textContent = state.filtered.length > 0 ? "End of list." : "";
		return;
	}

	const frag = document.createDocumentFragment();
	for (const c of slice) {
		const a = document.createElement("a");
		a.className = "mtg-card";
		a.href = c.url || `https://scryfall.com/search?q=!"${encodeURIComponent(c.name)}"`;
		a.target = "_blank";
		a.rel = "noopener";

		const img = document.createElement("img");
		img.loading = "lazy";
		img.decoding = "async";
		img.alt = c.name;
		img.src = c.img || `https://api.scryfall.com/cards/named?exact=${encodeURIComponent(c.name)}&format=image&version=normal`;

		const info = document.createElement("div");
		info.className = "mtg-card-info";

		const nameEl = document.createElement("div");
		nameEl.className = "mtg-card-name";
		nameEl.textContent = c.name;
		nameEl.title = c.name;

		const statsEl = document.createElement("div");
		statsEl.className = "mtg-card-stats";
		const usageStr = c.usage != null ? `${(c.usage * 100).toFixed(2)}%` : "—";
		const expStr = c.expected != null ? `n=${c.expected}` : "—";
		statsEl.innerHTML = `<span>${usageStr}</span><span>${expStr}</span>`;

		info.append(nameEl, statsEl);
		a.append(img, info);
		frag.appendChild(a);
	}

	gridEl.appendChild(frag);
	state.renderedCount += slice.length;
	sentinelEl.textContent =
	state.renderedCount < state.filtered.length
		? `Loaded ${state.renderedCount} / ${state.filtered.length} — scroll for more…`
		: "End of list.";
}

// Infinite scroll via IntersectionObserver
const observer = new IntersectionObserver(entries => {
	if (entries.some(e => e.isIntersecting) && state.renderedCount < state.filtered.length) {
		appendBatch();
	}
}, { rootMargin: "300px" });
observer.observe(sentinelEl);

// Wire up controls
document.getElementById("btn-commanders").addEventListener("click", (e) => {
	state.dataset = "commanders";
	e.target.classList.add("active");
	document.getElementById("btn-cards").classList.remove("active");
	render();
});

document.getElementById("btn-cards").addEventListener("click", (e) => {
	state.dataset = "cards";
	e.target.classList.add("active");
	document.getElementById("btn-commanders").classList.remove("active");
	render();
});

document.querySelectorAll(".tier-tab").forEach(btn => {
	btn.addEventListener("click", () => {
		document.querySelectorAll(".tier-tab").forEach(b => b.classList.remove("active"));
		btn.classList.add("active");
		state.tier = Number(btn.dataset.tier);
		render();
	});
});

document.querySelectorAll(".ci-btn").forEach(btn => {
	btn.addEventListener("click", () => {
		const ci = btn.dataset.ci;
		if (state.colors.has(ci)) {
			state.colors.delete(ci);
			btn.classList.remove("active");
		} else {
			state.colors.add(ci);
			btn.classList.add("active");
		}
		render();
	});
});

searchEl.addEventListener("input", () => {
	state.search = searchEl.value;
	render();
});

// Initial load
render();
