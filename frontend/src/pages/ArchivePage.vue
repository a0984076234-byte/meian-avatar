<template>
  <section class="page-hero">
    <p class="eyebrow">{{ t("archiveEyebrow") }}</p>
    <h1>{{ t("archiveTitle") }}</h1>
    <p>{{ t("archiveLede") }}</p>
  </section>

  <section class="section archive-timeline-section">
    <div class="archive-timeline" aria-label="年份时间轴">
      <button
        v-for="year in years"
        :key="year"
        type="button"
        :class="['archive-year-node', { active: year === selectedYear }]"
        :aria-expanded="year === selectedYear"
        @click="selectedYear = year"
      >
        <span>{{ year }}</span>
      </button>
    </div>

    <div class="archive-year-panel" v-if="activeProject">
      <article class="archive-card archive-card-expanded">
        <div class="archive-photo-strip">
          <img
            v-for="image in visibleImages"
            :key="image.path"
            class="archive-image-expanded"
            :src="image.path"
            :alt="image.title || activeProject.title"
          >
        </div>
        <div class="archive-expanded-body">
          <span class="archive-meta">{{ activeProject.year }} · {{ activeProject.directions?.join(" / ") }}</span>
          <h2>{{ activeProject.title }}</h2>
          <p>{{ activeProject.summary }}</p>
          <div class="tag-row">
            <span v-for="output in activeProject.outputs" :key="output">{{ output }}</span>
          </div>
          <dl class="detail-list archive-detail-list">
            <dt>调研城市</dt>
            <dd>{{ activeProject.cities?.join(" / ") || "待补充" }}</dd>
            <dt>可继承资源</dt>
            <dd>{{ activeProject.reusable_assets }}</dd>
          </dl>
          <div class="archive-link-row">
            <a
              v-for="link in activeProject.links"
              :key="link.url"
              class="button secondary"
              :href="link.url"
              target="_blank"
              rel="noreferrer"
            >
              {{ link.title }}
            </a>
            <span v-if="!activeProject.links?.length" class="archive-link-placeholder">成果链接后续补充</span>
          </div>
        </div>
      </article>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref, watch } from "vue";
import { fetchProjects } from "../api.js";
import { useI18n } from "../i18n.js";

const { t } = useI18n();
const projects = ref([]);
const selectedYear = ref(2022);

const years = computed(() => {
  const projectYears = projects.value.map((project) => project.year);
  return projectYears.length ? projectYears : [2022, 2023, 2024, 2025, 2026];
});

const activeProject = computed(() => projects.value.find((project) => project.year === selectedYear.value));
const visibleImages = computed(() => {
  const images = activeProject.value?.images || [];
  return images.length ? images : [{ title: activeProject.value?.title || "成果图片占位", path: "/assets/images/placeholder-media.svg" }];
});

onMounted(async () => {
  const data = await fetchProjects();
  projects.value = data.results || [];
});

watch(projects, () => {
  if (!activeProject.value && years.value.length) {
    selectedYear.value = years.value[0];
  }
});
</script>
