const LOGO_PATH = "logo-u.svg";
const UBRACKET_ID = "ubracket";
const UBRACKET_ONLY_ID = "ubracket_only"

// build <div.form-row> for a new "Bracket" advanced option
const row = document.createElement("div");
row.classList.add("form-row");
{	const label = document.createElement("label");
	label.classList.add("form-row-label", "short");
	label.setAttribute("for", UBRACKET_ID);
	row.append(label);
	{
		const placeholder = document.createElementNS("http://www.w3.org/2000/svg", "svg");
		placeholder.setAttribute("focusable", "false");
		placeholder.setAttribute("aria-hidden", "true");
		placeholder.setAttribute("viewbox", "0 0 1080 1080");
		placeholder.setAttribute("width", "1080");
		placeholder.setAttribute("height", "1080");
		label.append(placeholder);
		(async () => {
			let res = await fetch(chrome.runtime.getURL(LOGO_PATH));
			return await res.text();
		})().then(text => {
			const svg = new DOMParser().parseFromString(text, "image/svg+xml").documentElement;
			svg.setAttribute("focusable", "false");
			svg.setAttribute("aria-hidden", "true");
			// svg.querySelectorAll("[fill]").forEach(ele => ele.removeAttribute("fill"));
			placeholder.replaceWith(svg);
		}).catch(ex => {
			console.error(ex);
		});
	}
	label.append("Bracket");
}
{	const content = document.createElement("div");
	content.classList.add("form-row-content");
	row.append(content);
	{	const band = document.createElement("div");
		band.classList.add("form-row-content-band");
		content.append(band);
		{	const select = document.createElement("select");
			select.classList.add("form-input");
			select.name = UBRACKET_ID;
			select.id = UBRACKET_ID;
			band.append(select);
			{	const option = document.createElement("option");
				option.value = "";
				option.innerText = "Anything Goes";
				select.append(option);
			}
			{	const option = document.createElement("option");
				option.value = 6;
				option.innerText = "cEDH: Vintage-esque";
				select.append(option);
			}
			{	const option = document.createElement("option");
				option.value = 5;
				option.innerText = "Bracket 5: Competitive";
				select.append(option);
			}
			{	const option = document.createElement("option");
				option.value = 4;
				option.innerText = "Bracket 4: Competitive";
				select.append(option);
			}
			{	const option = document.createElement("option");
				option.value = 3;
				option.innerText = "Bracket 3: Balanced";
				select.append(option);
			}
			{	const option = document.createElement("option");
				option.value = 2;
				option.innerText = "Bracket 2: Casual";
				select.append(option);
			}
			{	const option = document.createElement("option");
				option.value = 1;
				option.innerText = "Bracket 1: Experimental";
				select.append(option);
			}
			{	const option = document.createElement("option");
				option.value = 0;
				option.innerText = "Bracket 0";
				select.append(option);
			}
		}
	}
	{	const band = document.createElement("div");
		band.classList.add("form-row-content-band");
		content.append(band);
		{	const label = document.createElement("label");
			label.classList.add("advanced-search-checkbox");
			band.append(label);
			{	const checkbox = document.createElement("input");
				checkbox.type = "checkbox";
				checkbox.name = UBRACKET_ONLY_ID;
				checkbox.id = UBRACKET_ONLY_ID;
				label.append(checkbox);
			}
			label.append("Only");
		}
	}
	{	const tip = document.createElement("p");
		tip.classList.add("form-row-tip");
		tip.innerText = "Unofficial Commander Bracket Tier List";
		content.append(tip);
	}
}

// insert "Bracket" .form-row just below the "Commander" option
[...document.querySelectorAll(".advanced-search .form-row")]
	.find(target => target.querySelector("label")?.textContent.match(/\bCommander\b/i))
	?.after(row);

// add event listeners to store user selection into session storage.
// GET variables are striped by an HTTP 3xx redirect.
const ubracket = document.getElementById(UBRACKET_ID);
const ubracketOnly = document.getElementById(UBRACKET_ONLY_ID);

sessionStorage.clear();

ubracket?.addEventListener("change", event => {
	if (ubracket.value)
		sessionStorage.setItem(UBRACKET_ID, ubracket.value);
	else
		sessionStorage.removeItem(UBRACKET_ID);
	// ubracketOnly.disabled = (ubracket.value == "0");  // bracket 0 has no need for the "Only" option.
	// TODO: Need to add some csutom style because scryfall desn't have a good default UI/UX for disabled checkboxes.
});

ubracketOnly?.addEventListener("change", event => {
	if (event.currentTarget.checked)
		sessionStorage.setItem(UBRACKET_ONLY_ID, ubracketOnly.checked);
	else
		sessionStorage.removeItem(UBRACKET_ONLY_ID);
});
