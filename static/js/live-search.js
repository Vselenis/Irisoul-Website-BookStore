(function ($) {
	'use strict';

	var MIN_LENGTH = 2;
	var MAX_LENGTH = 100;
	var DELAY = 300;
	var MAX_RESULTS = 6;
	var CURRENCY_SUFFIX = '\u00a0\u20ac';

	function formatPrice(value) {
		var amount = Number(value);
		return isFinite(amount) ? amount.toFixed(2) + CURRENCY_SUFFIX : '';
	}

	function isSafeUrl(url) {
		return typeof url === 'string' && /^(https?:\/\/|\/(?!\/))/i.test(url);
	}

	function createElement(tag, className, text) {
		var node = document.createElement(tag);
		if (className) {
			node.className = className;
		}
		if (text) {
			node.textContent = text;
		}
		return node;
	}

	function getSubtitle(product) {
		if (product.authors && product.authors.length) {
			return product.authors.join(', ');
		}
		return product.type_display || '';
	}

	function setupLiveSearch(form) {
		var input = form.elements.q;
		var select = form.elements.type;
		var box = form.querySelector('.live-search-results');
		var apiUrl = form.getAttribute('data-api-url');
		if (!input || !box || !apiUrl || !window.fetch || !window.URLSearchParams) {
			return;
		}

		var timer = null;
		var controller = null;
		var requestId = 0;
		var activeIndex = -1;

		function getLinks() {
			return box.querySelectorAll('a');
		}

		function close() {
			box.hidden = true;
			box.textContent = '';
			activeIndex = -1;
			input.setAttribute('aria-expanded', 'false');
		}

		function cancel() {
			clearTimeout(timer);
			requestId += 1;
			if (controller) {
				controller.abort();
				controller = null;
			}
		}

		function getQuery() {
			return input.value.trim().slice(0, MAX_LENGTH);
		}

		function getApiType() {
			var option = select ? select.options[select.selectedIndex] : null;
			return option ? option.getAttribute('data-api-type') || '' : '';
		}

		function getAllResultsUrl(query) {
			var params = new URLSearchParams();
			if (select) {
				params.set('type', select.value);
			}
			params.set('q', query);
			return form.getAttribute('action') + '?' + params.toString();
		}

		function createItem(product) {
			var link = createElement('a', 'live-search-item');
			link.href = product.url;
			link.setAttribute('role', 'option');
			if (isSafeUrl(product.image)) {
				var image = createElement('img', 'live-search-image');
				image.src = product.image;
				image.alt = '';
				link.appendChild(image);
			}
			var info = createElement('span', 'live-search-info');
			info.appendChild(createElement('span', 'live-search-title', product.title));
			info.appendChild(createElement('span', 'live-search-meta', getSubtitle(product)));
			link.appendChild(info);
			link.appendChild(createElement('span', 'live-search-price', product.is_free_pdf ? 'Free' : formatPrice(product.current_price)));
			return link;
		}

		function render(products, query) {
			box.textContent = '';
			activeIndex = -1;
			var shown = products.filter(function (product) {
				return product && isSafeUrl(product.url);
			}).slice(0, MAX_RESULTS);
			if (shown.length) {
				shown.forEach(function (product) {
					box.appendChild(createItem(product));
				});
				var all = createElement('a', 'live-search-all', 'See all results for \u201c' + query + '\u201d');
				all.href = getAllResultsUrl(query);
				box.appendChild(all);
			} else {
				box.appendChild(createElement('p', 'live-search-empty', 'No products found'));
			}
			box.hidden = false;
			input.setAttribute('aria-expanded', 'true');
		}

		function search() {
			var query = getQuery();
			cancel();
			if (query.length < MIN_LENGTH) {
				close();
				return;
			}
			var currentId = requestId;
			var params = new URLSearchParams();
			params.set('search', query);
			var apiType = getApiType();
			if (apiType) {
				params.set('type', apiType);
			}
			controller = window.AbortController ? new AbortController() : null;
			fetch(apiUrl + '?' + params.toString(), {
				headers: {Accept: 'application/json'},
				credentials: 'same-origin',
				signal: controller ? controller.signal : undefined
			}).then(function (response) {
				if (!response.ok) {
					throw new Error('Search failed');
				}
				return response.json();
			}).then(function (data) {
				if (currentId === requestId) {
					render(Array.isArray(data.results) ? data.results : [], query);
				}
			}).catch(function () {
				if (currentId === requestId) {
					close();
				}
			});
		}

		function schedule() {
			clearTimeout(timer);
			timer = setTimeout(search, DELAY);
		}

		function highlight(index) {
			var links = getLinks();
			if (!links.length) {
				return;
			}
			if (index < 0) {
				index = links.length - 1;
			} else if (index >= links.length) {
				index = 0;
			}
			activeIndex = index;
			Array.prototype.forEach.call(links, function (link, position) {
				var active = position === activeIndex;
				link.classList.toggle('is-active', active);
				link.setAttribute('aria-selected', active ? 'true' : 'false');
			});
			links[activeIndex].scrollIntoView({block: 'nearest'});
		}

		function onTypeChange() {
			if (getQuery().length >= MIN_LENGTH) {
				search();
			} else {
				cancel();
				close();
			}
		}

		input.addEventListener('input', schedule);

		input.addEventListener('keydown', function (event) {
			if (event.key === 'Escape') {
				cancel();
				close();
				return;
			}
			if (box.hidden) {
				return;
			}
			if (event.key === 'ArrowDown') {
				event.preventDefault();
				highlight(activeIndex + 1);
			} else if (event.key === 'ArrowUp') {
				event.preventDefault();
				highlight(activeIndex - 1);
			} else if (event.key === 'Enter' && activeIndex >= 0) {
				event.preventDefault();
				window.location.href = getLinks()[activeIndex].href;
			}
		});

		if (select) {
			if ($) {
				$(select).on('change', onTypeChange);
			} else {
				select.addEventListener('change', onTypeChange);
			}
		}

		form.addEventListener('submit', function () {
			cancel();
			close();
		});

		document.addEventListener('click', function (event) {
			if (!form.contains(event.target)) {
				cancel();
				close();
			}
		});
	}

	Array.prototype.forEach.call(document.querySelectorAll('form[data-live-search]'), setupLiveSearch);
})(window.jQuery);
