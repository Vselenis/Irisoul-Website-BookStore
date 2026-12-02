(function ($) {
	'use strict';

	var CURRENCY_SUFFIX = '\u00a0\u20ac';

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

	function redirectToLogin(loginUrl) {
		var next = window.location.pathname + window.location.search;
		window.location.href = loginUrl + '?next=' + encodeURIComponent(next);
	}

	function getQuantity(input) {
		var selector = input.dataset.wishlistQuantity;
		var field = selector ? document.querySelector(selector) : null;
		return field ? field.value.trim() : '1';
	}

	function updateCount(count) {
		$('#wishlist-count').text(count);
	}

	function toggleHeart(input) {
		if (input.dataset.wishlistLogin) {
			input.checked = false;
			redirectToLogin(input.dataset.wishlistLogin);
			return;
		}
		var adding = input.checked;
		input.disabled = true;
		$.ajax({
			url: adding ? input.dataset.wishlistAdd : input.dataset.wishlistRemove,
			method: 'POST',
			data: adding ? {quantity: getQuantity(input)} : {},
			dataType: 'json',
			headers: {
				'X-CSRFToken': getCookie('csrftoken'),
				'X-Requested-With': 'XMLHttpRequest'
			}
		}).done(function (data) {
			input.checked = data.in_wishlist;
			updateCount(data.count);
		}).fail(function (xhr) {
			input.checked = !adding;
			if (xhr.status === 401 && xhr.responseJSON && xhr.responseJSON.login_url) {
				redirectToLogin(xhr.responseJSON.login_url);
			}
		}).always(function () {
			input.disabled = false;
		});
	}

	function setupHearts() {
		$(document).on('change', 'input[data-wishlist-add], input[data-wishlist-login]', function () {
			toggleHeart(this);
		});
	}

	function formatPrice(cents) {
		return (cents / 100).toFixed(2) + CURRENCY_SUFFIX;
	}

	function setupTotals() {
		$('[data-wishlist-row]').each(function () {
			var input = this.querySelector('.quantity-input');
			var total = this.querySelector('[data-wishlist-total]');
			var cartButton = this.querySelector('[form^="wishlist-cart-"]');
			var cartQuantity = cartButton && cartButton.form ? cartButton.form.elements.quantity : null;
			if (!input || !total) {
				return;
			}
			var unit = Math.round(Number(this.dataset.unitPrice) * 100);
			var min = Number(input.dataset.btsMin);
			var max = Number(input.dataset.btsMax);
			$(input).on('input change', function () {
				var value = input.value.trim();
				var quantity = Number(value);
				if (!/^\d+$/.test(value) || quantity < min || quantity > max) {
					return;
				}
				total.textContent = formatPrice(unit * quantity);
				if (cartQuantity) {
					cartQuantity.value = String(quantity);
				}
			});
		});
	}

	$(function () {
		setupHearts();
		setupTotals();
	});
})(jQuery);
