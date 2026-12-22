
const main = document.querySelector("#main");

function filterCards(show) {
	const display = name => show(name) ? "initial" : "none";
	let cardGrid, checklist, textGrid, cardProfiles;
	if (cardGrid = main.querySelector(".card-grid")) {
		// "Images" view
		for (let card of cardGrid.querySelectorAll("img.card"))
			card.style.display = display(card.alt.trim());

	} else if (checklist = main.querySelector(".checklist")) {
		// "Checklist" view
		for (let tr of checklist.querySelectorAll("tbody tr"))
			tr.style.display = display([...tr.querySelectorAll("td")][2].textContent.trim());

	} else if(textGrid = main.querySelector(".text-grid")) {
		// "Text Only" view
		for (let card of textGrid.querySelectorAll(".card-text"))
			card.style.display = display(card.querySelector(".card-text-title").innerText.trim());

	} else if ((cardProfiles = main.querySelectorAll(".card-profile")).length) {
		// "Full" view
		for (let card of cardProfiles)
			card.style.display = display(card.querySelector("img.card").alt.trim());
	}
}

// parse session variables from advance search form
const ubracket = sessionStorage.getItem("ubracket");
if (ubracket !== null) {
	const tier = ubracket ? Number(ubracket) : Infinity;
	const only = !!sessionStorage.getItem("ubracket_only");

	(async () => {
		// initially hide all cards while tierlist loads
		filterCards(name => false);

		// load tierlist file
		let filename = "tierlist.json";
		if (tier === 0 || tier === 1 && only)
			filename = "tierlist.1.json";
		const res = await fetch(chrome.runtime.getURL(filename));
		return await res.json();
	})().then(tierlist => {
		window.tierlist = tierlist;  // DEBUG

		// display only the valid cards for the selected bracket in session storage
		const tier = Number(ubracket);
		filterCards(name => {
			const n = Number(tierlist[name]);  // null becomes n=0
			if (only)
				return n === tier;
			return n <= tier;
		});
	}).catch(ex => {
		filterCards(name => true);  // in case of error, default to showing all cards
		console.error(ex);
	});
}
