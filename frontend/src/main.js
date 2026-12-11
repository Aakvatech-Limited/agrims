import { createApp } from "vue";

import App from "./App.vue";
import router from "./router";
import { startAutoSync } from "./data/sync";
import "./index.css";

if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/field-capture-sw.js");
}
startAutoSync();
createApp(App).use(router).mount("#app");
