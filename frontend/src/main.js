import { createApp, h } from "vue";
import { createRouter, createWebHistory, RouterView } from "vue-router";
import Studio from "./pages/Studio.vue";
import "./styles.css";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", alias: "/xie-dialogue", component: Studio },
    {
      path: "/",
      component: () => import("./pages/ProjectLayout.vue"),
      children: [
        { path: "project", component: () => import("./pages/HomePage.vue") },
        { path: "overview", component: () => import("./pages/OverviewPage.vue") },
        { path: "context", component: () => import("./pages/ContextPage.vue") },
        { path: "xie-yuanding", component: () => import("./pages/XiePage.vue") },
        { path: "meian-site", component: () => import("./pages/MeianSitePage.vue") },
        { path: "archive", component: () => import("./pages/ArchivePage.vue") },
      ],
    },
  ],
  scrollBehavior: () => ({ top: 0 }),
});

createApp({ render: () => h(RouterView) }).use(router).mount("#app");
