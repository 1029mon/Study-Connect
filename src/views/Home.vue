<template>
  <div class="home-container">
    
    <section class="hero-section">
      
      <div class="hero-content">
        <AlarmModal /> 
        <span class="badge">🚀 함께 성장하는 즐거움</span>
        <h1 class="hero-title">
          혼자 하는 공부가 지칠 땐,<br>
          <span class="highlight">Study Connect</span>
        </h1>
        <p class="hero-desc">
          나와 같은 목표를 가진 사람들을 만나보세요.<br>
          스터디 모집부터 일정 관리, 후기 작성까지 한 번에!
        </p>
        <div class="cta-buttons">
          <button class="btn-primary" @click="$router.push('/studies')">스터디 찾기 🔍</button>
          <button class="btn-secondary" @click="$router.push('/studies/create')">스터디 만들기 ✏️</button>
        </div>
      </div>

      <div class="hero-image">
        <div class="floating-icons">
          <span class="icon i1">📚</span>
          <span class="icon i2">💻</span>
          <span class="icon i3">🔥</span>
          <span class="icon i4">🎓</span>
        </div>
      </div>
    </section>

    <!-- <section class="category-section">
      <h3>어떤 스터디를 찾으시나요?</h3>
      <div class="category-grid">
        <div class="cat-item" @click="goToFilter('coding')">
          <span class="cat-icon">💻</span>
          <span class="cat-name">코딩/IT</span>
        </div>
        <div class="cat-item" @click="goToFilter('language')">
          <span class="cat-icon">🗣️</span>
          <span class="cat-name">어학</span>
        </div>
        <div class="cat-item" @click="goToFilter('certificate')">
          <span class="cat-icon">🪪</span>
          <span class="cat-name">자격증</span>
        </div>
        <div class="cat-item" @click="goToFilter('major')">
          <span class="cat-icon">📚</span>
          <span class="cat-name">전공심화</span>
        </div>
        <div class="cat-item" @click="goToFilter('job')">
          <span class="cat-icon">💼</span>
          <span class="cat-name">취업/면접</span>
        </div>
      </div>
    </section>

    <section class="recent-studies">
      <div class="section-header">
        <h3>🔥 방금 올라온 스터디</h3>
        <button class="btn-more" @click="$router.push('/studies')">더보기 ›</button>
      </div>

      <div v-if="loading" class="loading-area">
        불러오는 중...
      </div>
      <div v-else-if="recentList.length === 0" class="empty-area">
        현재 모집 중인 스터디가 없습니다.
      </div>
      
      <div v-else class="card-list">
        <div 
          v-for="study in recentList" 
          :key="study.id" 
          class="study-card"
          @click="$router.push(`/studies/${study.id}`)"
        >
          <div class="card-top">
            <span class="cat-badge">{{ categoryMap[study.category] || '기타' }}</span>
            <span class="status-dot">모집중</span>
          </div>
          <h4 class="card-title">{{ study.title }}</h4>
          <p class="card-desc">{{ study.description }}</p>
          <div class="card-footer">
            <span class="region">{{ formatRegion(study.region) }}</span>
            <span class="members">👥 {{ study.currentMember }}/{{ study.maxMember }}명</span>
          </div>
        </div>
      </div>
    </section> -->

    <section class="features-section">
      <div class="feature">
        <div class="f-icon">📅</div>
        <h4>일정 관리</h4>
        <p>스터디 일정을 한눈에<br>확인하고 관리하세요.</p>
      </div>
      <div class="feature">
        <div class="f-icon">📝</div>
        <h4>활동 후기</h4>
        <p>종료 후 서로에게<br>후기를 남겨보세요.</p>
      </div>
      <div class="feature">
        <div class="f-icon">📍</div>
        <h4>지역 기반</h4>
        <p>내 주변 가까운<br>스터디를 찾아보세요.</p>
      </div>
    </section>
    
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { db } from '@/firebase/config';
import { collection, query, where, orderBy, limit, getDocs } from 'firebase/firestore';

import AlarmModal from '@/components/AlarmModal.vue';

const router = useRouter();
const loading = ref(true);
const recentList = ref([]);

const categoryMap = {
  major: '전공', 'liberal-arts': '교양', certificate: '자격증',
  language: '어학', coding: '코딩', job: '취업', etc: '기타'
};

const goHome = () => {
  if (router.currentRoute.value.path === '/') {
    window.location.reload();
  } else {
    router.push('/');
  }
};

const fetchRecentStudies = async () => {
  try {
    const q = query(
      collection(db, 'studies'),
      where('status', '==', 'recruiting'),
      orderBy('createdAt', 'desc'),
      limit(3)
    );
    
    const snapshot = await getDocs(q);
    recentList.value = snapshot.docs.map(doc => ({
      id: doc.id,
      ...doc.data()
    }));
  } catch (error) {
    console.error('메인페이지 로딩 오류:', error);
  } finally {
    loading.value = false;
  }
};

const goToFilter = (cat) => {
  router.push({ name: 'StudyList', query: { category: cat } });
};

const formatRegion = (region) => {
  if (!region) return '온라인';
  const parts = region.split(' ');
  return parts.slice(0, 2).join(' ');
};

onMounted(() => {
  fetchRecentStudies();
});
</script>

<style scoped>
.home-container {
  font-family: 'Pretendard', sans-serif;
  color: #333;
  padding-bottom: 4rem;
}

/* 좌측 상단 텍스트 홈 버튼 */
.top-left-home {
  position: fixed;
  top: 35px;
  left: 30px;
  font-size: 1.2rem;
  font-weight: 800;
  color: #007bff;
  cursor: pointer;
  z-index: 9999;
  font-family: 'Pretendard', sans-serif;
  background: rgba(255, 255, 255, 0.9);
  padding: 5px 10px;
  border-radius: 8px;
}
.top-left-home:hover { opacity: 0.8; }

/* 1. 히어로 섹션 */
.hero-section {
  background: linear-gradient(135deg, #e3f2fd 0%, #ffffff 100%);
  padding: 4rem 1.5rem;
  text-align: center;
  border-bottom-left-radius: 40px;
  border-bottom-right-radius: 40px;
  margin-bottom: 3rem;
  position: relative;
  overflow: visible; /* 알림창 잘림 방지 */
}

.hero-content { 
  position: relative; /* 중요: 알림창의 기준점이 됨 */
  z-index: 2; 
  margin-top: 1rem; 
}

.badge {
  display: inline-block;
  background: white;
  color: #007bff;
  padding: 6px 12px;
  border-radius: 20px;
  font-weight: 700;
  font-size: 0.9rem;
  margin-bottom: 1rem;
  box-shadow: 0 2px 10px rgba(0,123,255,0.1);
}

.hero-title {
  font-size: 2.2rem;
  font-weight: 800;
  line-height: 1.3;
  margin-bottom: 1rem;
  color: #2c3e50;
}

.highlight { color: #007bff; position: relative; z-index: 1; }
.highlight::after {
  content: '';
  position: absolute; bottom: 2px; left: 0; width: 100%; height: 8px;
  background: rgba(0, 123, 255, 0.2);
  z-index: -1;
}

.hero-desc { color: #666; margin-bottom: 2rem; font-size: 1.05rem; line-height: 1.6; }

.cta-buttons { display: flex; gap: 1rem; justify-content: center; }

.btn-primary {
  background: #007bff; color: white; border: none;
  padding: 0.9rem 1.8rem; border-radius: 30px; font-weight: 700; font-size: 1rem;
  cursor: pointer; box-shadow: 0 4px 15px rgba(0,123,255,0.3);
  transition: transform 0.2s;
}
.btn-secondary {
  background: white; color: #333; border: 1px solid #ddd;
  padding: 0.9rem 1.8rem; border-radius: 30px; font-weight: 700; font-size: 1rem;
  cursor: pointer; transition: background 0.2s;
}
.btn-primary:hover { transform: translateY(-2px); }
.btn-secondary:hover { background: #f8f9fa; }

.floating-icons .icon {
  position: absolute; font-size: 3rem; opacity: 0.2; animation: float 6s ease-in-out infinite;
}
.i1 { top: 10%; left: 5%; animation-delay: 0s; }
.i2 { top: 20%; right: 10%; animation-delay: 2s; }
.i3 { bottom: 10%; left: 15%; animation-delay: 4s; }
.i4 { bottom: 20%; right: 5%; animation-delay: 1s; }

@keyframes float {
  0% { transform: translateY(0) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(10deg); }
  100% { transform: translateY(0) rotate(0deg); }
}

/* 2. 카테고리 섹션 */
.category-section {
  max-width: 800px; margin: 0 auto 4rem; padding: 0 1.5rem; text-align: center;
}
.category-section h3 { margin-bottom: 1.5rem; font-size: 1.4rem; font-weight: 700; }

.category-grid {
  display: flex; gap: 15px; justify-content: center; flex-wrap: wrap;
}
.cat-item {
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  width: 90px; height: 90px; background: white;
  border-radius: 16px; box-shadow: 0 4px 12px rgba(0,0,0,0.05);
  cursor: pointer; transition: transform 0.2s; border: 1px solid #f1f3f5;
}
.cat-item:hover { transform: translateY(-5px); border-color: #007bff; }
.cat-icon { font-size: 2rem; margin-bottom: 5px; }
.cat-name { font-size: 0.85rem; font-weight: 600; color: #555; }

/* 3. 최신 스터디 섹션 */
.recent-studies {
  max-width: 800px; margin: 0 auto 4rem; padding: 0 1.5rem;
}
.section-header { display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 1rem; }
.section-header h3 { margin: 0; font-size: 1.4rem; font-weight: 700; }
.btn-more { background: none; border: none; color: #007bff; font-weight: 600; cursor: pointer; }

.card-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 1rem; }

.study-card {
  background: white; border-radius: 12px; padding: 1.2rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05); border: 1px solid #eee;
  cursor: pointer; transition: all 0.2s; display: flex; flex-direction: column;
}
.study-card:hover { transform: translateY(-3px); box-shadow: 0 6px 15px rgba(0,0,0,0.08); }

.card-top { display: flex; justify-content: space-between; margin-bottom: 0.8rem; }
.cat-badge { font-size: 0.75rem; background: #e3f2fd; color: #007bff; padding: 3px 8px; border-radius: 4px; font-weight: bold; }
.status-dot { font-size: 0.75rem; color: #2ecc71; font-weight: bold; display: flex; align-items: center; gap: 4px; }
.status-dot::before { content: ''; width: 6px; height: 6px; background: #2ecc71; border-radius: 50%; }

.card-title { margin: 0 0 0.5rem 0; font-size: 1.1rem; font-weight: 700; }
.card-desc {
  font-size: 0.9rem; color: #666; margin: 0 0 1rem 0; flex: 1;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}

.card-footer { display: flex; justify-content: space-between; font-size: 0.8rem; color: #888; border-top: 1px solid #f8f9fa; padding-top: 0.8rem; }

/* 4. 특징 섹션 */
.features-section {
  display: flex; justify-content: center; gap: 2rem; flex-wrap: wrap;
  max-width: 800px; margin: 0 auto; padding: 2rem 1.5rem;
  background: #f8f9fa; border-radius: 20px;
}
.feature { text-align: center; width: 140px; }
.f-icon { font-size: 2.5rem; margin-bottom: 0.5rem; background: white; width: 70px; height: 70px; line-height: 70px; border-radius: 50%; margin: 0 auto 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.05); }
.feature h4 { margin: 0 0 5px 0; font-weight: 700; color: #333; }
.feature p { font-size: 0.85rem; color: #666; line-height: 1.4; margin: 0; }

.loading-area, .empty-area { text-align: center; padding: 2rem; color: #999; }

@media (max-width: 480px) {
  .hero-title { font-size: 1.8rem; }
  .category-grid { gap: 10px; }
  .cat-item { width: 75px; height: 75px; }
  .card-list { grid-template-columns: 1fr; }
}
</style>