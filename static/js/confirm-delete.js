(function () {
	'use strict';

	document.addEventListener('submit', function (event) {
		var form = event.target;
		var message = form.getAttribute ? form.getAttribute('data-confirm') : null;
		if (message && !window.confirm(message)) {
			event.preventDefault();
			event.stopPropagation();
		}
	}, true);
})();
