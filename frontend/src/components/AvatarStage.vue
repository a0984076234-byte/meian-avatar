<template>
  <div ref="host" class="avatar-stage-3d" :data-status="status" :data-speaking="speaking" :aria-label="`${character.name} 3D model`">
    <p v-if="status !== 'ready'" role="status">{{ status === "loading" ? "正在加载模型…" : "模型加载失败" }}</p>
    <div v-else class="stage-controls">
      <button type="button" title="重置视角" aria-label="重置视角" @click="resetView"><RotateCcw :size="18" /></button>
    </div>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, ref } from "vue";
import { RotateCcw } from "@lucide/vue";
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

const props = defineProps({ character: { type: Object, required: true }, speaking: Boolean });
const host = ref(null);
const status = ref("loading");
let renderer, controls, observer, model, frame;
let disposed = false;

function resetView() {
  controls?.reset();
}

function disposeModel(root) {
  const resources = new Set();
  root?.traverse((object) => {
    if (object.geometry) resources.add(object.geometry);
    for (const material of [object.material].flat().filter(Boolean)) {
      resources.add(material);
      for (const field of Object.values(material)) if (field?.isTexture) resources.add(field);
    }
  });
  resources.forEach((resource) => resource.dispose());
}

onMounted(async () => {
  try {
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x202b29);
    const camera = new THREE.PerspectiveCamera(35, 1, 0.01, 100);
    renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    host.value.prepend(renderer.domElement);
    controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.enablePan = false;
    controls.minDistance = 0.7;
    controls.maxDistance = 5;
    scene.add(new THREE.HemisphereLight(0xf2fcf6, 0x9a9c92, 2.1));
    const key = new THREE.DirectionalLight(0xffe7c8, 2.3);
    key.position.set(3, 4, 5);
    scene.add(key);
    const rim = new THREE.DirectionalLight(0xa4d9d5, 1.5);
    rim.position.set(-3, 2, -4);
    scene.add(rim);
    observer = new ResizeObserver(() => {
      if (!host.value) return;
      const { clientWidth, clientHeight } = host.value;
      if (!clientWidth || !clientHeight) return;
      camera.aspect = clientWidth / clientHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(clientWidth, clientHeight);
    });
    observer.observe(host.value);

    const { scene: loaded } = await new GLTFLoader().loadAsync(props.character.model_url);
    if (disposed) {
      disposeModel(loaded);
      return;
    }
    model = loaded;
    const box = new THREE.Box3().setFromObject(model);
    const center = box.getCenter(new THREE.Vector3());
    const size = box.getSize(new THREE.Vector3());
    const scale = 1.8 / Math.max(size.x, size.y, size.z);
    if (!Number.isFinite(scale)) throw new Error("Empty model");
    const wrapper = new THREE.Group();
    wrapper.scale.setScalar(scale);
    model.position.sub(center);
    wrapper.add(model);
    scene.add(wrapper);
    camera.position.set(0, 0.13, 3.5);
    controls.target.set(0, 0.05, 0);
    controls.update();
    controls.saveState();

    const targets = [];
    model.traverse((object) => {
      if (!object.morphTargetDictionary || !object.morphTargetInfluences) return;
      targets.push({
        weights: object.morphTargetInfluences,
        mouth: object.morphTargetDictionary[props.character.morphs.mouth],
        blink: object.morphTargetDictionary[props.character.morphs.blink],
      });
    });
    const started = performance.now();
    const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
    let nextBlink = 2.4;
    const animate = (time) => {
      const elapsed = (time - started) / 1000;
      if (elapsed > nextBlink + 0.22) nextBlink = elapsed + 2.7 + Math.random() * 1.7;
      const blink = !reduceMotion && elapsed >= nextBlink ? Math.max(0, Math.sin(Math.PI * (elapsed - nextBlink) / 0.22)) : 0;
      const mouth = props.speaking && !reduceMotion ? 0.14 + 0.53 * Math.abs(Math.sin(elapsed * 16) * Math.cos(elapsed * 6)) : 0;
      for (const target of targets) {
        if (target.mouth !== undefined) target.weights[target.mouth] = mouth;
        if (target.blink !== undefined) target.weights[target.blink] = blink;
      }
      controls.update();
      renderer.render(scene, camera);
      frame = requestAnimationFrame(animate);
    };
    status.value = "ready";
    frame = requestAnimationFrame(animate);
  } catch {
    if (!disposed) status.value = "error";
  }
});

onUnmounted(() => {
  disposed = true;
  cancelAnimationFrame(frame);
  observer?.disconnect();
  controls?.dispose();
  disposeModel(model);
  renderer?.dispose();
});
</script>

<style scoped>
.avatar-stage-3d { position: relative; width: 100%; height: 100%; min-height: 380px; background: #202b29; }
.avatar-stage-3d :deep(canvas) { display: block; position: absolute; inset: 0; }
.avatar-stage-3d > p { position: absolute; inset: 0; display: grid; place-content: center; color: #e1e8df; }
.stage-controls { position: absolute; right: 16px; bottom: 16px; }
.stage-controls button { display: grid; place-items: center; width: 42px; height: 42px; border: 1px solid #63756c; border-radius: 6px; color: white; background: #202b29; cursor: pointer; }
@media (max-width: 760px) { .avatar-stage-3d { min-height: 300px; } }
</style>
