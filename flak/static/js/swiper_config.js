// swiper-config.js
const swiper = new Swiper('.swiper', {
    initialSlide: 2, // 默认中间的 slide
    autoplay: { delay: 3000 },
    slidesPerView: "auto",
    centeredSlides: true,
    effect: "creative",
    loop: true,
    grabCursor: true,
    creativeEffect: {
        prev: { translate: [-140, 0, 0], scale: 0.85, shadow: true },
        next: { translate: [140, 0, 0], scale: 0.85, shadow: true },
    },
    navigation: {
        nextEl: '.swiper-button-next',
        prevEl: '.swiper-button-prev',
    },
});
