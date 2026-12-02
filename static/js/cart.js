(function ($) {
	'use strict';

	var CURRENCY_SUFFIX = '\u00a0\u20ac';
	var SAVE_DELAY = 400;

	function getCookie(name) {
		var prefix = name + '=';
		var cookies = document.cookie ? document.cookie.split(';') : [];
		for (var i = 0; i < cookies.length; i++) {
			var cookie = cookies[i].trim();
			if (cookie.indexOf(prefix) === 0) {
				return decodeURIComponent(cookie.substring(prefix.length));
			}
		}
		return '';
	}

	function formatCents(cents) {
		return (cents / 100).toFixed(2) + CURRENCY_SUFFIX;
	}

	function setText(selector, text) {
		$(selector).text(text);
	}

	function showSummary(data) {
		setText('#cart-subtotal', data.subtotal + CURRENCY_SUFFIX);
		setText('#cart-shipping', data.free_shipping ? 'Free Shipping' : data.shipping + CURRENCY_SUFFIX);
		setText('#cart-total', data.total + CURRENCY_SUFFIX);
		setText('#cart-mini-subtotal', data.subtotal + CURRENCY_SUFFIX);
	}

	function setupRow(row) {
		var input = row.querySelector('.quantity-input');
		var total = row.querySelector('[data-cart-row-total]');
		if (!input || !total) {
			return;
		}
		var unit = Math.round(Number(row.dataset.unitPrice) * 100);
		var min = Number(input.dataset.btsMin);
		var max = Number(input.dataset.btsMax);
		var timer = null;
		var sequence = 0;
		var lastSent = input.dataset.saved;

		var showQuantity = function (quantity) {
			total.textContent = formatCents(unit * quantity);
			setText('[data-cart-mini-quantity="' + input.dataset.miniQuantity + '"]', String(quantity));
		};

		var restore = function () {
			lastSent = input.dataset.saved;
			input.value = input.dataset.saved;
			showQuantity(Number(input.dataset.saved));
		};

		var save = function (quantity) {
			var current = ++sequence;
			lastSent = String(quantity);
			$.ajax({
				url: row.dataset.updateUrl,
				method: 'POST',
				data: {quantity: quantity},
				dataType: 'json',
				headers: {
					'X-CSRFToken': getCookie('csrftoken'),
					'X-Requested-With': 'XMLHttpRequest'
				}
			}).done(function (data) {
				input.dataset.saved = String(data.quantity);
				if (current !== sequence) {
					return;
				}
				total.textContent = data.row_total + CURRENCY_SUFFIX;
				showSummary(data);
			}).fail(function (xhr) {
				if (current !== sequence) {
					return;
				}
				if (xhr.status === 401 || xhr.status === 404) {
					window.location.reload();
					return;
				}
				restore();
			});
		};

		$(input).on('input change', function () {
			var value = input.value.trim();
			var quantity = Number(value);
			window.clearTimeout(timer);
			if (!/^\d+$/.test(value) || quantity < min || quantity > max) {
				return;
			}
			showQuantity(quantity);
			if (String(quantity) === lastSent) {
				return;
			}
			timer = window.setTimeout(function () {
				save(quantity);
			}, SAVE_DELAY);
		});

		$(input).on('blur', function () {
			var value = input.value.trim();
			var quantity = Number(value);
			if (!/^\d+$/.test(value) || quantity < min || quantity > max) {
				window.clearTimeout(timer);
				restore();
			}
		});
	}

	$(function () {
		$('[data-cart-row]').each(function () {
			setupRow(this);
		});
	});
})(jQuery);
