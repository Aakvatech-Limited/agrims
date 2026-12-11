// IndexedDB store: cached masters and the outbox of changes waiting for the server.
const DB_NAME = "agrims-field-capture";
const STORES = ["masters", "outbox"];

function open() {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(DB_NAME, 1);
    request.onupgradeneeded = () => {
      STORES.forEach((name) => request.result.createObjectStore(name));
    };
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

async function run(store, mode, action) {
  const db = await open();
  return new Promise((resolve, reject) => {
    const request = action(db.transaction(store, mode).objectStore(store));
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

export const getItem = (store, key) => run(store, "readonly", (s) => s.get(key));
export const setItem = (store, key, value) =>
  run(store, "readwrite", (s) => s.put(JSON.parse(JSON.stringify(value)), key));
export const getAll = (store) => run(store, "readonly", (s) => s.getAll());
