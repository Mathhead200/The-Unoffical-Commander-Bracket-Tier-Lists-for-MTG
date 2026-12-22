
UBRACKET = "ubracket";
UBRACKET_ONLY = "ubracket_only"

// build <div.form-row> for a new "Bracket" advanced option
const row = document.createElement("div");
row.classList.add("form-row");
{	const label = document.createElement("label");
	label.classList.add("form-row-label");
	label.setAttribute("for", UBRACKET);
	row.append(label);
	{	const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
		svg.setAttribute("focusable", "false");
		svg.setAttribute("aria-hidden", "true");
		// TODO: width?, height?, viewBox
		label.append(svg);
		{	// TODO: ...
		}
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
			select.name = UBRACKET;
			select.id = UBRACKET;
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
				checkbox.name = UBRACKET_ONLY;
				checkbox.id = UBRACKET_ONLY;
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
sessionStorage.clear();
document.getElementById(UBRACKET).addEventListener("change", event => {
	if (event.currentTarget.value)
		sessionStorage.setItem(UBRACKET, event.currentTarget.value);
	else
		sessionStorage.removeItem(UBRACKET);
});
document.getElementById(UBRACKET_ONLY).addEventListener("change", event => {
	if (event.currentTarget.checked)
		sessionStorage.setItem(UBRACKET_ONLY, event.currentTarget.checked);
	else
		sessionStorage.removeItem(UBRACKET_ONLY);
});
