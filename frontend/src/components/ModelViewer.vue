<template>
  <div class="model-placeholder model-viewer-shell">
    <AvatarStage
      v-if="isReady"
      class="xie-model-viewer"
      :character="{ ...info, morphs: { mouth: 'mouth', blink: 'eye' } }"
    />
    <div v-else class="model-fallback">
      <img :src="info.preview_url || '/assets/images/placeholder-media.svg'" alt="谢远定数字分身模型占位图">
      <span class="model-badge">模型制作中</span>
    </div>
    <p>{{ info.description }}</p>
  </div>
</template>

<script setup>
import { computed } from "vue";
import AvatarStage from "./AvatarStage.vue";

const props = defineProps({
  info: {
    type: Object,
    required: true
  }
});

const isReady = computed(() => props.info.status === "ready" && props.info.model_url);
</script>
