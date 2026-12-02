(function () {
	'use strict';

	function setupPaymentMethod() {
		var cardFields = document.getElementById('card-fields');
		var radios = document.querySelectorAll('input[name="payment_method"]');
		if (!cardFields || !radios.length) {
			return;
		}
		var refresh = function () {
			var selected = document.querySelector('input[name="payment_method"]:checked');
			cardFields.classList.toggle('d-none', !selected || selected.value !== 'card');
		};
		Array.prototype.forEach.call(radios, function (radio) {
			radio.addEventListener('change', refresh);
		});
		refresh();
	}

	document.addEventListener('DOMContentLoaded', setupPaymentMethod);
})();
