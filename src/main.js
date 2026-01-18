import { createApp } from 'vue';
import { createPinia } from 'pinia'; // 1. Pinia 임포트

import App from './App.vue';
import router from './router';

// 2. [중요] 방금 수정한 auth 스토어를 임포트합니다.
import { useAuthStore } from './store/auth'; 

// (Firebase 초기화 코드가 있다면 그대로 둡니다)

const app = createApp(App);
const pinia = createPinia(); // 3. Pinia 인스턴스 생성

app.use(pinia); // 4. Pinia를 앱에 등록

// 5. [핵심]
// Vue 앱을 마운트하기 *전에* Firebase 인증 상태를 먼저 확인합니다.
const authStore = useAuthStore();

// 6. [핵심] checkAuthStatus()가 아니라 listenToAuthChanges()를 호출합니다.
// .then()을 사용하는 이유는, 인증 상태가 확인된 *후에* // 라우터와 앱을 실행해야 하기 때문입니다. (특히 5단계 라우터 가드를 위해)
authStore.listenToAuthChanges().then(() => {
  // 7. 인증 상태 확인이 완료된 후 Vue 앱을 마운트합니다.
  app.use(router); // 라우터 등록
  app.mount('#app');
});