const UBRACKET_FILTER_CLASS = "ubracket-filter";
const main = document.querySelector("#main");

function forEachCard(action) {
	let cardGrid, checklist, textGrid, cardProfiles;
	if (cardGrid = main.querySelector(".card-grid")) {
		// "Images" view
		for (let item of cardGrid.querySelectorAll(".card-grid-item")) {
			const img = item.querySelector("img.card");
			action(item, img.alt.substring(0, img.alt.lastIndexOf("(")).trim());
		}

	} else if (checklist = main.querySelector(".checklist")) {
		// "Checklist" view
		for (let tr of checklist.querySelectorAll("tbody tr"))
			action(tr, [...tr.querySelectorAll("td")][2].textContent.trim());

	} else if(textGrid = main.querySelector(".text-grid")) {
		// "Text Only" view
		for (let card of textGrid.querySelectorAll(".card-text")) {
			const h6 = card.querySelector(".card-text-title").cloneNode(true);
			[...h6.querySelectorAll("*")].forEach(ele => ele.remove());
			action(card, h6.textContent.trim());
		}

	} else if ((cardProfiles = main.querySelectorAll(".card-profile")).length > 0) {
		// "Full" view
		for (let profile of cardProfiles) {
			const card = profile.querySelector(".card-image");
			const img = card.querySelector("img.card");
			action(card, img.alt.substring(0, img.alt.lastIndexOf("(")).trim());
		}
	}
}

// parse session variables from advance search form
const ubracket = sessionStorage.getItem("ubracket");
if (ubracket !== null) {
	const target = Number(ubracket || Infinity);
	const only = !!sessionStorage.getItem("ubracket_only");
	let defaultBracket = 1;

	(async () => {
		// load tierlist file
		let filename = "tierlist.json";
		if (target === 0 || only && target === 1) {
			filename = "tierlist.1.json";  // only load very long explicit bracket 1 version when needed
			defaultBracket = 0;
		}
		const res = await fetch(chrome.runtime.getURL(filename));
		return await res.json();

	})().then(tierlist => {
		window.tierlist = tierlist;  // DEBUG

		// add style rules for UBRACKET_FILTER_CLASS
		const style = document.createElement("style");
		let textContent = `
			.${UBRACKET_FILTER_CLASS}:not(tr),
			tr.${UBRACKET_FILTER_CLASS} td {
				position: relative;
			}

			.${UBRACKET_FILTER_CLASS}:not(tr)::before,
			tr.${UBRACKET_FILTER_CLASS} td::before {
				content: "";
				pointer-events: none;
				position: absolute;
				inset: 0;  /* top, right, bottom, left: 0 */
				z-index: 1;
				border-radius: inherit;
				background-color: rgba(15, 15, 20, 0.72);
				backdrop-filter: grayscale(100%) blur(0.25em);
				transition: opacity 0.15s;
			}
			
			.${UBRACKET_FILTER_CLASS}:not(tr).card-grid-item::before,
			.${UBRACKET_FILTER_CLASS}:not(tr).card-image::before {
				/* "Images" or "Full" view */
				border-radius: 4.75% 3.5%;
			}

			.${UBRACKET_FILTER_CLASS}:not(tr):hover::before,
			tr.${UBRACKET_FILTER_CLASS}:hover td::before {
				opacity: 0.15;
			}

			.${UBRACKET_FILTER_CLASS}:not(tr)::after,
			tr.${UBRACKET_FILTER_CLASS} td::after {
				content: "";  /* unknown initially */
				pointer-events: none;
				position: absolute;
				top: 50%;
				left: 0;
				right: 0;
				z-index: 2;
				transform: translateY(-50%) rotate(6deg);
				text-align: center;
				color: red;
				font-size: 2.5em;
				font-weight: bolder;
				letter-spacing: 2px;
				text-shadow: 0 2px 6px rgba(0, 0, 0, 0.5);
				transition: opacity 0.15s;
			}

			.${UBRACKET_FILTER_CLASS}:not(tr).card-grid-item::after,
			.${UBRACKET_FILTER_CLASS}:not(tr).card-image::after {
				/* "Images" or "Full" view */
				top: 39%;
				margin: 5%;
			}
			
			tr.${UBRACKET_FILTER_CLASS} td:nth-of-type(3)::after {
				/* "Checklist" view */
				right: 30%;
				font-size: 1em;
			}
			
			.${UBRACKET_FILTER_CLASS}:not(tr):hover::after,
			tr.${UBRACKET_FILTER_CLASS}:hover td::after {
				opacity: 0.25;
			}
			
			.${UBRACKET_FILTER_CLASS}:not(tr).ubracket-6::after,
			tr.${UBRACKET_FILTER_CLASS}.ubracket-6 td:nth-of-type(3)::after {
				content: "Game Changer";
			}`;
		for (let index = 5; index >= 0; index--)
			textContent += `
				.${UBRACKET_FILTER_CLASS}:not(tr).ubracket-${index}::after,
				tr.${UBRACKET_FILTER_CLASS}.ubracket-${index} td:nth-of-type(3)::after {
					content: "Bracket ${index}";
				}`;
		style.textContent = textContent;
		document.head.append(style);
		
		forEachCard((ele, name) => {
			console.log(name, ele);  // DEBUG
			const index = Number(tierlist[name] || defaultBracket);  // undefined becomes n=0

			// display only the valid cards for the selected bracket in session storage
			if (only ? index == target : index <= target)
				ele.classList.remove(UBRACKET_FILTER_CLASS);  // show
			else
				ele.classList.add(UBRACKET_FILTER_CLASS);  // hide

			ele.classList.add(`ubracket-${index}`);
			ele.title = `Bracket ${index}`;
		});

	}).catch(ex => {
		console.error(ex);
	});
}
