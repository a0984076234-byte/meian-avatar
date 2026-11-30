<template>
  <div class="studio">
    <header class="studio-bar">
      <RouterLink to="/" class="brand"><Box :size="21" /> Meian Avatar</RouterLink>
      <RouterLink to="/project" class="project-link">寻迹梅庵 <ArrowUpRight :size="16" /></RouterLink>
    </header>
    <main class="workspace" v-if="character">
      <section class="viewport">
        <AvatarStage :key="character.id" :character="character" :speaking="speaking" />
        <div class="character-control">
          <label for="character">角色 / Character</label>
          <select id="character" :value="character.id" @change="selectCharacter($event.target.value)">
            <option v-for="profile in profiles" :key="profile.id" :value="profile.id">{{ profile.name }}</option>
          </select>
        </div>
      </section>
      <section class="dialogue" aria-label="角色对话">
        <div class="dialogue-heading">
          <div>
            <h1>{{ character.name }}</h1>
            <p v-if="character.id === 'echo'">虚构角色</p>
          </div>
          <button class="icon-control" type="button" title="清空对话" aria-label="清空对话" @click="resetConversation">
            <RotateCcw :size="18" />
          </button>
        </div>
        <div ref="thread" class="thread" aria-live="polite">
          <div v-if="!messages.length" class="examples">
            <button v-for="example in character.examples" :key="example" type="button" @click="send(example)">
              {{ example }} <ArrowUpRight :size="15" />
            </button>
          </div>
          <div v-for="(message, index) in messages" :key="index" :class="['message', message.role]">
            <p>{{ message.content }}</p>
            <div v-if="message.role === 'assistant' && !message.error" class="answer-actions">
              <button
                class="icon-control"
                type="button"
                :title="activeAudio === index ? '停止语音' : '播放语音'"
                :aria-label="activeAudio === index ? '停止语音' : '播放语音'"
                @click="play(message.content, index)"
              >
                <Square v-if="activeAudio === index" :size="16" /><Volume2 v-else :size="17" />
              </button>
              <span v-if="message.demo" class="mode">离线示例</span>
            </div>
            <details v-if="message.sources?.length">
              <summary>参考资料（{{ message.sources.length }}）</summary>
              <article v-for="source in message.sources" :key="source.id">
                <strong>{{ source.title }}</strong>
                <p>{{ source.quote }}</p>
                <a v-if="safeSourceUrl(source.source_url)" :href="source.source_url">{{ source.source_name }}</a>
                <small v-else>{{ source.source_name }}</small>
              </article>
            </details>
          </div>
          <p v-if="pending" class="mode">正在生成…</p>
        </div>
        <p v-if="speechError" class="speech-error" role="status">{{ speechError }}</p>
        <form class="composer" @submit.prevent="send(question)">
          <input v-model="question" aria-label="输入问题" placeholder="输入你的问题…" maxlength="1000" />
          <button type="submit" aria-label="发送问题" title="发送问题" :disabled="pending || !question.trim()">
            <ArrowUp :size="21" />
          </button>
        </form>
      </section>
    </main>
    <div v-else class="startup" role="status">
      {{ startupError || "正在读取角色…" }}
      <button v-if="startupError" type="button" @click="loadProfiles">重试</button>
    </div>
  </div>
</template>

<script setup>
import { computed, defineAsyncComponent, nextTick, onMounted, onUnmounted, ref } from "vue";
import { ArrowUp, ArrowUpRight, Box, RotateCcw, Square, Volume2 } from "@lucide/vue";
import { askQuestion, fetchCharacters, requestSpeech } from "../api.js";

const AvatarStage = defineAsyncComponent(() => import("../components/AvatarStage.vue"));
const profiles = ref([]);
const id = ref("");
const character = computed(() => profiles.value.find((profile) => profile.id === id.value));
const messages = ref([]);
const question = ref("");
const pending = ref(false);
const startupError = ref("");
const speechError = ref("");
const speaking = ref(false);
const activeAudio = ref(-1);
const thread = ref(null);
let turn = 0;
let playback = 0;
let audio, audioUrl;

async function loadProfiles() {
  startupError.value = "";
  try {
    const data = await fetchCharacters();
    profiles.value = data.results;
    id.value = data.default;
  } catch {
    startupError.value = "无法连接角色服务";
  }
}

function safeSourceUrl(url) {
  return /^\/(?![/\\])|^https?:\/\//i.test(url || "");
}

async function scrollThread() {
  await nextTick();
  if (thread.value) thread.value.scrollTop = thread.value.scrollHeight;
}

async function send(text) {
  text = text.trim();
  if (!text || pending.value) return;
  const current = ++turn;
  const history = messages.value.filter((message) => !message.error)
    .slice(-8).map(({ role, content }) => ({ role, content }));
  question.value = "";
  pending.value = true;
  messages.value.push({ role: "user", content: text });
  void scrollThread();
  try {
    const result = await askQuestion(id.value, text, history);
    if (turn !== current) return;
    messages.value.push({ role: "assistant", content: result.answer, sources: result.sources, demo: result.route.question_type === "demo" });
  } catch {
    if (turn === current) messages.value.push({ role: "assistant", content: "请求失败，请重试。", error: true });
  } finally {
    if (turn === current) pending.value = false;
    void scrollThread();
  }
}

function stop() {
  playback++;
  speaking.value = false;
  activeAudio.value = -1;
  if (audio) {
    audio.onended = audio.onpause = audio.onerror = null;
    audio.pause();
    audio = null;
  }
  if (audioUrl) {
    URL.revokeObjectURL(audioUrl);
    audioUrl = null;
  }
  window.speechSynthesis?.cancel();
}

async function play(text, index) {
  const alreadyPlaying = activeAudio.value === index;
  stop();
  speechError.value = "";
  if (alreadyPlaying) return;
  const current = playback;
  activeAudio.value = index;
  const finish = (failed = false) => {
    if (current !== playback) return;
    stop();
    if (failed) speechError.value = "语音播放失败，仍可查看文字回答。";
  };
  try {
    const blob = await requestSpeech(id.value, text);
    if (current !== playback) return;
    if (blob) {
      audioUrl = URL.createObjectURL(blob);
      audio = new Audio(audioUrl);
      audio.onplaying = () => { if (current === playback) speaking.value = true; };
      audio.onended = audio.onpause = () => finish();
      audio.onerror = () => finish(true);
      await audio.play();
    } else if (window.speechSynthesis) {
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = character.value.lang;
      utterance.onstart = () => { if (current === playback) speaking.value = true; };
      utterance.onend = () => finish();
      utterance.onerror = () => finish(true);
      speechSynthesis.speak(utterance);
    } else {
      finish(true);
    }
  } catch {
    finish(true);
  }
}

function resetConversation() {
  stop();
  turn++;
  messages.value = [];
  question.value = "";
  pending.value = false;
  speechError.value = "";
}

function selectCharacter(value) {
  if (value === id.value) return;
  resetConversation();
  id.value = value;
}

onMounted(loadProfiles);
onUnmounted(resetConversation);
</script>

<style scoped>
.studio { min-height: 100dvh; background: #f5f6f2; color: #18241f; font-family: Inter, "Microsoft YaHei", sans-serif; }
.studio-bar { display: flex; align-items: center; justify-content: space-between; gap: 14px; min-height: 64px; padding: 0 28px; border-bottom: 1px solid #d9e0d8; }
.studio-bar a { display: inline-flex; align-items: center; gap: 9px; text-decoration: none; color: inherit; }
.brand { font-weight: 750; font-size: 18px; }
.project-link { font-size: 14px; color: #386251 !important; }
.workspace { width: 100%; margin: 0; display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(340px, 1fr); min-height: 590px; height: calc(100dvh - 64px); }
.viewport { position: relative; min-width: 0; min-height: 0; background: #202b29; }
.character-control { position: absolute; inset: 20px auto auto 20px; display: grid; gap: 4px; color: #dce8df; font-size: 12px; }
.character-control select { color: #fff; background: #2b3a34; border: 1px solid #6b8074; border-radius: 6px; padding: 8px 30px 8px 10px; font: inherit; font-size: 15px; }
.dialogue { min-width: 0; min-height: 0; display: flex; flex-direction: column; }
.dialogue-heading { margin: 0; padding: 20px 24px 16px; border-bottom: 1px solid #d9e0d8; display: flex; gap: 10px; align-items: center; justify-content: space-between; }
.dialogue-heading h1 { margin: 0; color: inherit; font: 700 24px/1.2 Inter, "Microsoft YaHei", sans-serif; letter-spacing: 0; }
.dialogue-heading p, .mode { margin: 4px 0 0; color: #4e6559; font-size: 12px; }
.thread { flex: 1; min-height: 0; overflow: auto; padding: 22px 24px 14px; display: flex; flex-direction: column; gap: 16px; }
.examples { margin: auto 0; display: grid; gap: 8px; }
.examples button { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 12px; text-align: left; background: #fff; border: 1px solid #d4ded6; border-radius: 6px; color: inherit; cursor: pointer; }
.message { line-height: 1.6; overflow-wrap: anywhere; }
.message p { margin: 0; color: inherit; white-space: pre-wrap; }
.message.user { align-self: flex-end; background: #e2ede5; border-radius: 7px; padding: 8px 12px; max-width: 88%; }
.answer-actions { display: flex; align-items: center; gap: 7px; margin-top: 5px; }
.icon-control { background: transparent; color: #325c49; border: 0; border-radius: 6px; width: 36px; height: 36px; display: grid; place-items: center; cursor: pointer; }
.icon-control:hover, .examples button:hover { background: #e2ede5; }
details { margin-top: 7px; padding-top: 8px; border-top: 1px solid #d9e0d8; font-size: 13px; }
summary { cursor: pointer; color: #3a6551; }
details article { padding: 8px 0; }
details a { color: #325c49; }
.composer { display: flex; gap: 8px; margin: 12px 24px 24px; padding: 5px; background: #fff; border: 1px solid #c3d0c6; border-radius: 8px; }
.composer input { flex: 1; min-width: 0; border: 0; color: inherit; font: inherit; padding: 7px; background: transparent; }
.composer button { width: 42px; height: 42px; flex: 0 0 42px; display: grid; place-items: center; color: #fff; background: #2e6550; border: 0; border-radius: 6px; cursor: pointer; }
.composer button:disabled { background: #647e70; cursor: default; }
.speech-error { margin: 0 24px; color: #76462f; font-size: 13px; }
.startup { padding: 28px; }
@media (max-width: 760px) {
  .studio-bar { padding-inline: 16px; }
  .workspace { grid-template-columns: minmax(0, 1fr); min-height: auto; height: auto; }
  .dialogue { min-height: 420px; height: max(420px, 55dvh); }
  .thread, .dialogue-heading { padding-inline: 16px; }
  .composer { margin: 8px 16px 16px; }
}
</style>
