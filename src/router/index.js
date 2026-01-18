import { createRouter, createWebHistory } from 'vue-router';
// [수정] onAuthStateChanged, getAuth는 이제 여기서 필요 없습니다.
// import { getAuth, onAuthStateChanged } from 'firebase/auth'; 

// [추가] 6단계 계획의 5단계: Pinia의 auth 스토어를 가져옵니다.
import { useAuthStore } from '@/store/auth';

// 1. 페이지 컴포넌트들을 임포트합니다. (기존과 동일)

import Home from '@/views/Home.vue';
import Login from '@/views/Login.vue';
import SignUp from '@/views/SignUp.vue';
import StudyList from '@/views/StudyList.vue';
import StudyCreate from '@/views/StudyCreate.vue';
import StudyDetail from '@/views/StudyDetail.vue'; // (스터디 상세)
import MyStudies from '@/views/MyStudies.vue';
import StudyManage from '@/views/StudyManage.vue';
import StudyGroup from '@/views/StudyGroup.vue'; // 컴포넌트 import
import Schedule from '@/views/Schedule.vue';
import ChatList from '@/views/ChatList.vue';     // (App.vue의 '채팅' 링크용)
import ChatRoom from '@/views/ChatRoom.vue';     
import MyPage from '@/views/MyPage.vue';         // (App.vue의 '마이페이지' 링크용)
import Alarm from '@/views/Alarm.vue';           // (App.vue의 '알림' 링크용)
import ProfileDetail from '@/views/ProfileDetail.vue';
import BookmarkedStudies from '@/views/BookmarkedStudies.vue'; 
import StudyMatch from '@/views/StudyMatch.vue';
import { compile } from 'vue';

// 2. [수정] 네비게이션 가드가 Pinia 스토어를 사용하도록 변경
const requireAuth = (to, from, next) => {
  // authStore를 가져옵니다.
  const authStore = useAuthStore();

  // main.js에서 listenToAuthChanges()가 완료된 후에 라우터가 등록되므로,
  // 이 시점의 authStore.isLoggedIn 값은 항상 정확합니다.
  
  if (authStore.isLoggedIn) {
    // 로그인이 되어있으면 요청한 페이지로 이동
    next();
  } else {
    // 로그인이 안 되어있으면 'Home' 페이지로 리디렉션
    next({ name: 'StudyList' }); 
  }
};

// 3. 라우트(경로) 목록을 정의합니다. (기존과 동일)
const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/login', // (Login.vue 페이지)
    name: 'Login',
    component: Login
  },
  {
    path: '/signup',
    name: 'SignUp',
    component: SignUp
  },
  {
    path: '/studies', // (그룹 찾기)
    name: 'StudyList',
    component: StudyList
  },
  {
    path: '/studies/create', // (그룹 만들기)
    name: 'StudyCreate',
    component: StudyCreate,
    beforeEnter: requireAuth // [적용] 로그인한 사용자만 접근 가능
  },
  {
    path: '/studies/:id', // (스터디 상세 페이지 - StudyList에서 사용)
    name: 'StudyDetail',
    component: StudyDetail,
    props: true, // :id 값을 props로 컴포넌트에 전달
    beforeEnter: requireAuth // [적용]
  },
  {
    path: '/match',
    name: 'StudyMatch',
    component: StudyMatch,
    beforeEnter: requireAuth 
  },
  {
    path: '/my-studies',
    name: 'MyStudies',
    component: MyStudies,
    meta: { requiresAuth: true } // 로그인 필요
  },
  {
    // 스터디 그룹 홈 (멤버용 대시보드)
    path: '/studies/:id/group',
    name: 'StudyGroup',
    component: StudyGroup,
    meta: { requiresAuth: true }
  },
  {
    path: '/schedule', // (일정관리)
    name: 'Schedule',
    component: Schedule,
    beforeEnter: requireAuth // [적용]
  },
  {
    path: '/chat', // (채팅)
    name: 'Chat',
    component: ChatList,
    beforeEnter: requireAuth // [적용]
  },
  {
    path: '/chat/:id', // URL: /chat/채팅방ID
    name: 'ChatRoom', // StudyDetail.vue에서 사용하는 이름
    component: ChatRoom,
    props: true,
    beforeEnter: requireAuth
  },
  {
    path: '/my-bookmarks',
    name: 'BookmarkedStudies',
    component: BookmarkedStudies,
    beforeEnter: requireAuth
  },
  {
    path: '/mypage', // (마이페이지)
    name: 'MyPage',
    component: MyPage,
    beforeEnter: requireAuth // [적용]
  },
  {
    path: '/profile',
    name: 'ProfileDetail',
    component: ProfileDetail,
    beforeEnter: requireAuth
  },
  {
    path : '/alarm', // (알림)
    name : 'Alarm',
    component : Alarm,
    beforeEnter: requireAuth // [적용]
  },
  {
    path: '/studies/:id/manage',
    name: 'StudyManage',
    component: StudyManage,
    meta: { requiresAuth: true }
  },
];

// 4. 라우터 인스턴스를 생성합니다. (기존과 동일)
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
});

export default router;