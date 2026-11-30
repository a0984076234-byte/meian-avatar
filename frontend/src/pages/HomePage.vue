<template>
  <section class="hero home-hero">
    <div class="hero-copy">
      <p class="eyebrow">{{ t("homeEyebrow") }}</p>
      <h1>{{ t("homeTitle") }}</h1>
      <p class="hero-lede">{{ t("homeLede") }}</p>
      <div class="hero-actions">
        <RouterLink class="button primary" to="/xie-dialogue">{{ t("startChat") }}</RouterLink>
        <RouterLink class="button secondary" to="/xie-yuanding">{{ t("viewModel") }}</RouterLink>
        <RouterLink class="button secondary" to="/archive">{{ t("browseArchive") }}</RouterLink>
      </div>
      <div :class="['keyword-cloud', { english: isEnglish }]" aria-label="项目关键词">
        <span>{{ t("keywordMeian") }}</span>
        <span>{{ t("keywordTuan") }}</span>
        <span>{{ t("keywordXie") }}</span>
      </div>
    </div>
    <div class="hero-visual" aria-label="项目照片轮播">
      <div class="photo-carousel">
        <div class="carousel-track">
          <figure v-for="item in slides" :key="item.caption" class="photo-slide">
            <img :src="item.src" alt="">
            <figcaption>{{ item.caption }}</figcaption>
          </figure>
          <figure v-for="item in slides" :key="`${item.caption}-copy`" class="photo-slide" aria-hidden="true">
            <img :src="item.src" alt="">
            <figcaption>{{ item.caption }}</figcaption>
          </figure>
        </div>
      </div>
    </div>
  </section>

  <section class="section intro-section">
    <div class="intro-grid">
      <article class="intro-block">
        <p class="eyebrow">{{ t("meianEyebrow") }}</p>
        <h2>{{ t("meianTitle") }}</h2>
        <p>{{ t("meianText") }}</p>
      </article>
      <article class="intro-block">
        <p class="eyebrow">{{ t("tuanEyebrow") }}</p>
        <h2>{{ t("tuanTitle") }}</h2>
        <p>{{ t("tuanText") }}</p>
      </article>
    </div>
  </section>

  <section class="section band">
    <div class="section-heading">
      <p class="eyebrow">{{ t("homeFocusEyebrow") }}</p>
      <h2>{{ t("homeFocusTitle") }}</h2>
    </div>
    <div class="feature-grid">
      <RouterLink class="feature-card" to="/xie-yuanding">
        <span class="feature-index">01</span>
        <h3>{{ t("homeCard1Title") }}</h3>
        <p>{{ t("homeCard1Text") }}</p>
      </RouterLink>
      <RouterLink class="feature-card" to="/meian-site">
        <span class="feature-index">02</span>
        <h3>{{ t("homeCard2Title") }}</h3>
        <p>{{ t("homeCard2Text") }}</p>
      </RouterLink>
      <RouterLink class="feature-card" to="/archive">
        <span class="feature-index">03</span>
        <h3>{{ t("homeCard3Title") }}</h3>
        <p>{{ t("homeCard3Text") }}</p>
      </RouterLink>
    </div>
  </section>
</template>

<script setup>
import { computed } from "vue";
import { useI18n } from "../i18n.js";

const { isEnglish, t } = useI18n();
const slides = computed(() => [
  { src: "/assets/images/placeholder-hero.svg", caption: t("slideMeian") },
  { src: "/assets/images/placeholder-media.svg", caption: t("slideXie") },
  { src: "/assets/images/placeholder-hero.svg", caption: t("slidePractice") },
  { src: "/assets/images/placeholder-media.svg", caption: t("slideSite") }
]);
</script>
