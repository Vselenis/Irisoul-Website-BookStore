(function ($) {
	'use strict';

	var CURRENCY_SUFFIX = '\u00a0\u20ac';

	function getBounds(slider) {
		return [Number(slider.dataset.min), Number(slider.dataset.max)];
	}

	function getStart(inputs, bounds) {
		return inputs.map(function (input, index) {
			return input.value === '' ? bounds[index] : Number(input.value);
		});
	}

	function bindInputs(slider, inputs, toValue) {
		slider.noUiSlider.on('set', function (values, handle, unencoded) {
			inputs.forEach(function (input, index) {
				input.value = toValue(unencoded[index]);
			});
		});
	}

	function setupPriceSlider(form) {
		var slider = document.getElementById('slider-tooltips');
		if (!slider || !slider.noUiSlider) {
			return null;
		}
		var inputs = [form.elements.min_price, form.elements.max_price];
		var bounds = getBounds(slider);
		var format = wNumb({decimals: 0, suffix: CURRENCY_SUFFIX});
		slider.noUiSlider.updateOptions({
			start: getStart(inputs, bounds),
			step: 1,
			range: {min: bounds[0], max: bounds[1]},
			tooltips: [format, format]
		}, false);
		bindInputs(slider, inputs, function (value) {
			return String(Math.round(value));
		});
		return {inputs: inputs, bounds: bounds};
	}

	function setupRatingSlider(form) {
		var slider = document.getElementById('rating-slider');
		if (!slider) {
			return null;
		}
		var inputs = [form.elements.min_rating, form.elements.max_rating];
		var bounds = getBounds(slider);
		var format = wNumb({decimals: 1});
		noUiSlider.create(slider, {
			start: getStart(inputs, bounds),
			connect: true,
			step: 0.5,
			range: {min: bounds[0], max: bounds[1]},
			tooltips: [format, format]
		});
		bindInputs(slider, inputs, function (value) {
			return String(Math.round(value * 2) / 2);
		});
		return {inputs: inputs, bounds: bounds};
	}

	function skipDefaultValues(ranges) {
		ranges.forEach(function (range) {
			range.inputs.forEach(function (input, index) {
				input.disabled = input.value === '' || Number(input.value) === range.bounds[index];
			});
		});
	}

	function applySort(value) {
		var params = new URLSearchParams(window.location.search);
		if (value === 'newest') {
			params.delete('sort');
		} else {
			params.set('sort', value);
		}
		params.delete('page');
		var query = params.toString();
		window.location.href = window.location.pathname + (query ? '?' + query : '');
	}

	function setupFilters() {
		var form = document.getElementById('filter-form');
		if (!form) {
			return;
		}
		var ranges = [setupPriceSlider(form), setupRatingSlider(form)].filter(Boolean);
		form.addEventListener('submit', function () {
			skipDefaultValues(ranges);
		});
		$('#sort-select').on('change', function () {
			applySort(this.value);
		});
	}

	function setupDescription() {
		var text = document.getElementById('product-description');
		var toggle = document.getElementById('description-toggle');
		if (!text || !toggle) {
			return;
		}
		var refresh = function () {
			if (text.classList.contains('is-clamped')) {
				toggle.hidden = text.scrollHeight <= text.clientHeight + 1;
			}
		};
		toggle.addEventListener('click', function () {
			var clamped = text.classList.toggle('is-clamped');
			toggle.textContent = clamped ? 'View more' : 'View less';
			refresh();
		});
		window.addEventListener('resize', refresh);
		window.addEventListener('load', refresh);
		if (document.fonts) {
			document.fonts.ready.then(refresh);
		}
		refresh();
	}

	function showReviewsTab() {
		var link = document.querySelector('a[data-bs-toggle="tab"][href="#developement-1"]');
		if (window.location.hash !== '#reviews' || !link || !window.bootstrap) {
			return;
		}
		window.bootstrap.Tab.getOrCreateInstance(link).show();
	}

	function formatPrice(cents) {
		return (cents / 100).toFixed(2) + CURRENCY_SUFFIX;
	}

	function setupQuantityPrice() {
		var input = document.getElementById('demo_vertical2');
		var prices = input ? Array.prototype.slice.call(document.querySelectorAll('[data-unit-price]')) : [];
		if (!prices.length) {
			return;
		}
		var min = Number(input.dataset.btsMin);
		var max = Number(input.dataset.btsMax);
		var units = prices.map(function (price) {
			return Math.round(Number(price.dataset.unitPrice) * 100);
		});
		var update = function () {
			var value = input.value.trim();
			var quantity = Number(value);
			if (!/^\d+$/.test(value) || quantity < min || quantity > max) {
				return;
			}
			prices.forEach(function (price, index) {
				price.textContent = formatPrice(units[index] * quantity);
			});
		};
		$(input).on('input change', update);
		update();
	}

	$(function () {
		setupFilters();
		setupDescription();
		showReviewsTab();
		setupQuantityPrice();
	});
})(jQuery);
