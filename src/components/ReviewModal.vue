<template>
  <div v-if="isVisible" class="modal-overlay" @click.self="closeModal">
    <div class="modal-content">
      <h3>✍️ 스터디 후기 작성</h3>
      <p class="study-title">{{ studyTitle }}</p>

      <div class="star-rating">
        <span 
          v-for="star in 5" 
          :key="star" 
          @click="rating = star"
          :class="{ active: star <= rating }"
        >
          ★
        </span>
      </div>
      <p class="rating-text">{{ rating }}점 / 5점</p>

      <textarea 
        v-model="content" 
        placeholder="스터디는 어떠셨나요? 솔직한 후기를 남겨주세요."
        rows="5"
      ></textarea>

      <div class="btn-group">
        <button class="btn-cancel" @click="closeModal">취소</button>
        <button class="btn-submit" @click="submitReview">등록하기</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { db, auth } from '@/firebase/config';
import { collection, addDoc, serverTimestamp } from 'firebase/firestore';

const props = defineProps({
  isVisible: Boolean,
  studyId: String,
  studyTitle: String
});

const emit = defineEmits(['close', 'complete']);

const rating = ref(5);
const content = ref('');

const closeModal = () => {
  emit('close');
  // 초기화 (선택 사항: 닫을 때 내용을 지우고 싶다면 아래 주석 해제)
  // rating.value = 5;
  // content.value = '';
};

const submitReview = async () => {
  if (!content.value.trim()) {
    alert('후기 내용을 입력해주세요.');
    return;
  }

  try {
    const user = auth.currentUser;
    if (!user) return;

    // reviews 컬렉션에 저장
    await addDoc(collection(db, 'reviews'), {
      studyId: props.studyId,
      studyTitle: props.studyTitle,
      writerId: user.uid,
      writerName: user.displayName || '익명',
      rating: rating.value,
      content: content.value,
      createdAt: serverTimestamp()
    });

    alert('후기가 등록되었습니다!');
    emit('complete'); // 부모 컴포넌트에 완료 알림
    
    // 입력창 초기화 후 닫기
    rating.value = 5;
    content.value = '';
    closeModal();
    
  } catch (error) {
    console.error('후기 저장 실패:', error);
    alert('오류가 발생했습니다.');
  }
};
</script>

<style scoped>
.modal-overlay {
  position: fixed; top: 0; left: 0; width: 100%; height: 100%;
  background: rgba(0,0,0,0.5); display: flex;
  justify-content: center; align-items: center; z-index: 1000;
}
.modal-content {
  background: white; padding: 2rem; border-radius: 12px;
  width: 90%; max-width: 400px; text-align: center;
  box-shadow: 0 4px 15px rgba(0,0,0,0.2);
}
.study-title { color: #555; font-weight: bold; margin-bottom: 1rem; }
.star-rating { font-size: 2rem; color: #ddd; cursor: pointer; margin-bottom: 0.5rem; }
.star-rating .active { color: #f1c40f; }
.rating-text { font-size: 0.9rem; color: #888; margin-bottom: 1rem; }
textarea {
  width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 8px;
  resize: none; margin-bottom: 1rem; font-family: inherit;
}
textarea:focus { outline: 2px solid #007bff; border-color: transparent; }

.btn-group { display: flex; gap: 10px; justify-content: center; }
.btn-cancel { background: #f1f3f5; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; font-weight: bold; color: #495057; }
.btn-submit { background: #007bff; color: white; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; font-weight: bold; }
.btn-submit:hover { background: #0056b3; }
</style>