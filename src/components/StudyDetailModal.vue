<template>
  <div v-if="isVisible" class="modal-overlay" @click="closeModal">
    <div class="modal-content" @click.stop>
      
      <button class="close-btn" @click="closeModal">×</button>

      <div v-if="loading" class="loading-box">
        <p>불러오는 중...</p>
      </div>

      <div v-else-if="study" class="detail-body">
        <div class="modal-header">
          <span class="category-badge">{{ categoryMap[study.category] || '기타' }}</span>
          <h2>{{ study.title }}</h2>
          <div class="meta">
             작성자: {{ study.authorName || '익명' }} | {{ formatDate(study.createdAt) }}
          </div>
        </div>

        <hr />

        <div class="modal-info">
          <p class="description">{{ study.description }}</p>
          
          <div class="info-row">
            <strong>📅 일정:</strong>
            <ul v-if="Array.isArray(study.schedule)" class="sch-list">
              <li v-for="(sch, i) in study.schedule" :key="i">
                {{ sch.day }} {{ sch.time }}
              </li>
            </ul>
            <span v-else>{{ study.schedule || '미정' }}</span>
          </div>

          <div class="info-row">
            <strong>📍 장소:</strong> {{ study.location || '온라인/미정' }}
          </div>
          
          <div class="info-row">
            <strong>👥 인원:</strong> {{ study.currentMembers || 1 }} / {{ study.maxMembers }}명
          </div>

          <div class="tags">
            <span v-for="tag in study.tags" :key="tag" class="tag">#{{ tag }}</span>
          </div>
        </div>

        <div class="modal-footer">
          <button v-if="isAuthor" class="btn-action manage" @click="goToManage">관리하기</button>
          <button v-else class="btn-action join" @click="requestJoin">참여 신청</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, computed } from 'vue';
import { useRouter } from 'vue-router';
import { db, auth } from '@/firebase/config';
import { doc, getDoc, collection, addDoc, serverTimestamp } from 'firebase/firestore';

const props = defineProps({
  isVisible: Boolean, // 팝업 열림 여부
  studyId: String     // 클릭한 스터디 ID
});

const emit = defineEmits(['close']);
const router = useRouter();

const study = ref(null);
const loading = ref(false);

// 카테고리 한글 변환용
const categoryMap = {
  major: '전공', 'liberal-arts': '교양', certificate: '자격증',
  language: '어학', coding: '코딩', job: '취업', etc: '기타'
};

// 작성자 본인 확인
const isAuthor = computed(() => {
  return auth.currentUser && study.value && auth.currentUser.uid === study.value.authorId;
});

// studyId가 바뀔 때마다 데이터 다시 불러오기
watch(() => props.studyId, async (newId) => {
  if (newId && props.isVisible) {
    await fetchStudyData(newId);
  }
});

const fetchStudyData = async (id) => {
  loading.value = true;
  try {
    const docRef = doc(db, 'studies', id);
    const snap = await getDoc(docRef);
    if (snap.exists()) {
      study.value = { id: snap.id, ...snap.data() };
    }
  } catch (e) {
    console.error(e);
  } finally {
    loading.value = false;
  }
};

const closeModal = () => {
  emit('close');
  study.value = null; // 닫을 때 데이터 초기화
};

const formatDate = (ts) => {
  if(!ts) return '';
  const date = ts.toDate ? ts.toDate() : new Date(ts);
  return `${date.getMonth()+1}/${date.getDate()}`;
};

const requestJoin = async () => {
  if(!auth.currentUser) return alert('로그인이 필요합니다.');
  
  if(!confirm('이 스터디에 참여 신청하시겠습니까?')) return;

  try {
    // 신청 정보를 applications 컬렉션에 저장 (구조는 프로젝트마다 다를 수 있음)
    // 여기서는 studies/{studyId}/applications 서브 컬렉션 사용 예시
    await addDoc(collection(db, 'studies', study.value.id, 'applications'), {
      applicantId: auth.currentUser.uid,
      applicantName: auth.currentUser.displayName || '익명',
      status: 'pending',
      createdAt: serverTimestamp()
    });
    alert('참여 신청이 완료되었습니다.');
    closeModal();
  } catch (e) {
    console.error(e);
    alert('신청 중 오류가 발생했습니다.');
  }
};

const goToManage = () => {
  // 관리 페이지로 이동
  router.push(`/study/${study.value.id}/manage`);
};
</script>

<style scoped>
.modal-overlay {
  position: fixed; top: 0; left: 0; width: 100%; height: 100%;
  background: rgba(0,0,0,0.5); z-index: 9999;
  display: flex; justify-content: center; align-items: center;
}
.modal-content {
  background: white; width: 90%; max-width: 500px;
  max-height: 80vh; overflow-y: auto;
  border-radius: 12px; padding: 25px; position: relative;
  box-shadow: 0 4px 15px rgba(0,0,0,0.2);
}
.close-btn {
  position: absolute; top: 15px; right: 20px;
  background: none; border: none; font-size: 2rem; cursor: pointer;
}
.category-badge { background: #e3f2fd; color: #007bff; padding: 4px 8px; border-radius: 4px; font-size: 0.8rem; }
.modal-header h2 { margin: 10px 0 5px; }
.meta { font-size: 0.85rem; color: #666; }
.description { white-space: pre-wrap; margin: 20px 0; line-height: 1.5; }
.info-row { margin-bottom: 8px; }
.tags { margin-top: 15px; }
.tag { background: #f1f3f5; margin-right: 5px; padding: 4px 8px; border-radius: 15px; font-size: 0.8rem; }
.modal-footer { margin-top: 20px; display: flex; gap: 10px; }
.btn-action { flex: 1; padding: 12px; border: none; border-radius: 8px; font-weight: bold; cursor: pointer; }
.btn-action.join { background: #007bff; color: white; }
.btn-action.join:hover { background: #0069d9; }
.btn-action.manage { background: #495057; color: white; }
</style>