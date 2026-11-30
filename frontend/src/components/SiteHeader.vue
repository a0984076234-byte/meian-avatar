<template>
  <header class="site-header">
    <RouterLink class="brand" to="/project" :aria-label="t('brandTitle')">
      <Box :size="24" aria-hidden="true" />
      <span>
        <span class="brand-title">{{ t("brandTitle") }}</span>
        <span class="brand-subtitle">{{ t("brandSubtitle") }}</span>
      </span>
    </RouterLink>
    <nav class="site-nav" aria-label="主导航">
      <RouterLink to="/project" exact-active-class="current-page">{{ t("navHome") }}</RouterLink>
      <RouterLink to="/overview" active-class="current-page">{{ t("navOverview") }}</RouterLink>
      <RouterLink to="/context" active-class="current-page">{{ t("navContext") }}</RouterLink>
      <RouterLink to="/xie-yuanding" :class="{ 'current-page': isXieSection }">{{ t("navXie") }}</RouterLink>
      <RouterLink to="/meian-site" active-class="current-page">{{ t("navSite") }}</RouterLink>
      <RouterLink to="/archive" active-class="current-page">{{ t("navArchive") }}</RouterLink>
    </nav>
    <button class="lang-toggle" type="button" :aria-label="t('langLabel')" @click="toggleLang">{{ t("langButton") }}</button>
  </header>
</template>

<script setup>
import { computed } from "vue";
import { Box } from "@lucide/vue";
import { useRoute } from "vue-router";
import { useI18n } from "../i18n.js";

const { t, toggleLang } = useI18n();
const route = useRoute();

const isXieSection = computed(() => route.path === "/xie-yuanding");
</script>
