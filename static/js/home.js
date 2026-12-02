(function () {
	'use strict';

	var BANNER_DELAY = 6000;
	var BUNDLE_DELAY = 3000;

	function destroy(element) {
		if (element && element.swiper) {
			element.swiper.destroy(true, true);
		}
	}

	function setupBanner() {
		var main = document.querySelector('.main-slider .main-swiper');
		var thumbs = document.querySelector('.main-slider .main-swiper-thumb');
		destroy(thumbs);
		destroy(main);
		if (main) {
			new Swiper(main, {
				effect: 'fade',
				fadeEffect: {crossFade: true},
				speed: 1000,
				parallax: true,
				rewind: true,
				autoplay: {delay: BANNER_DELAY, disableOnInteraction: false},
				pagination: {el: main.querySelector('.swiper-pagination-five'), clickable: true}
			});
		}
		if (thumbs && thumbs.querySelectorAll('.swiper-slide').length) {
			new Swiper(thumbs, {
				slidesPerView: 'auto',
				spaceBetween: 10,
				rewind: true,
				autoplay: {delay: BUNDLE_DELAY, disableOnInteraction: false}
			});
		}
	}

	function setupProductSliders() {
		document.querySelectorAll('.home-products').forEach(function (section) {
			var container = section.querySelector('.home-products-swiper');
			if (!container) {
				return;
			}
			new Swiper(container, {
				slidesPerView: 5,
				spaceBetween: 30,
				rewind: true,
				autoplay: {delay: 3000, disableOnInteraction: false},
				pagination: {el: section.querySelector('.swiper-pagination-two'), clickable: true},
				navigation: {
					nextEl: section.querySelector('.swiper-button-next'),
					prevEl: section.querySelector('.swiper-button-prev')
				},
				breakpoints: {
					320: {slidesPerView: 2, spaceBetween: 15},
					767: {slidesPerView: 3},
					991: {slidesPerView: 4},
					1200: {slidesPerView: 5}
				}
			});
		});
	}

	function setupDeals() {
		var section = document.querySelector('.home-deals');
		var container = section ? section.querySelector('.home-deals-swiper') : null;
		if (!container) {
			return;
		}
		new Swiper(container, {
			slidesPerView: 1,
			centeredSlides: true,
			spaceBetween: 90,
			rewind: true,
			autoplay: {delay: 4500, disableOnInteraction: false},
			pagination: {el: section.querySelector('.swiper-pagination-three'), clickable: true},
			navigation: {
				nextEl: section.querySelector('.swiper-button-next'),
				prevEl: section.querySelector('.swiper-button-prev')
			}
		});
	}

	window.addEventListener('load', function () {
		if (typeof Swiper === 'undefined') {
			return;
		}
		setupBanner();
		setupProductSliders();
		setupDeals();
	});
})();
