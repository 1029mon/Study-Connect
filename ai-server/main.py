from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import firebase_admin
from firebase_admin import credentials, firestore
import numpy as np
from sentence_transformers import SentenceTransformer, util
from rank_bm25 import BM25Okapi

# 1. Firebase 초기화
try:
    app_firebase = firebase_admin.get_app()
except ValueError:
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred)

db = firestore.client()
app = FastAPI()

# 2. CORS 설정
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. 전역 변수
model = None
cached_data = []
doc_embeddings = None
bm25 = None

@app.on_event("startup")
async def startup_event():
    global model, cached_data, doc_embeddings, bm25
    
    print("🚀 AI 모델 로딩 중...")
    model = SentenceTransformer('snunlp/KR-SBERT-V40K-klueNLI-augSTS')
    
    print("🔥 Firestore 데이터 가져오는 중...")
    docs = db.collection('studies').stream()
    
    # 카테고리 확장 키워드
    category_map = {
        "major": "전공 심화 대학 대학교 학점 공부 시험 중간고사 기말고사 복습 예습 과제 튜터링 멘토링 학술 논문 연구 대학원 석사 박사",
        "liberal-arts": "교양 인문 인문학 독서 책 읽기 토론 글쓰기 창작 역사 철학 심리학 경제 경영 시사 뉴스 상식 예술 미술 음악",
        "certificate": "자격증 시험 합격 기사 산업기사 기능사 한국사 한능검 컴활 컴퓨터활용능력 워드 정보처리 전기 기계 건축 세무 회계 1급 2급",
        "language": "어학 외국어 영어 토익 TOEIC 토플 TOEFL 오픽 OPIc 토스 토익스피킹 텝스 TEPS 아이엘츠 IELTS 회화 스피킹 작문 쉐도잉 미드 일어 일본어 JPT JLPT 중어 중국어 HSK 불어 독어 스페인어",
        "coding": "코딩 프로그래밍 개발 IT 소프트웨어 컴퓨터 알고리즘 자료구조 백준 프로그래머스 리트코드 코테 코딩테스트 웹 앱 프론트엔드 백엔드 풀스택 AI 인공지능 데이터 머신러닝 딥러닝 자바 파이썬 C언어 자바스크립트 리액트 스프링 프로젝트 포트폴리오 캡스톤 졸작 해커톤 공모전 깃 깃허브",
        "job": "취업 취준 취뽀 면접 인터뷰 자소서 자기소개서 이력서 포트폴리오 인적성 NCS GSAT SKCT 공기업 대기업 금융권 은행 직무 멘토링 모의면접 스터디 합격",
        "etc": "기타 취미 생활 습관 루틴 미라클모닝 기상 아침 운동 헬스 런닝 등산 클라이밍 요가 필라테스 다이어트 식단 여행 맛집 친목 소모임 봉사 주식 투자 재테크 부동산"
    }

    raw_data = []
    for doc in docs:
        data = doc.to_dict()
        if 'tags' in data and isinstance(data['tags'], list) and len(data['tags']) > 0:
            raw_cat = data.get('category', '')
            enriched_keywords = category_map.get(raw_cat, raw_cat)
            
            search_text_str = f"{enriched_keywords} {data.get('title', '')} {' '.join(data['tags'])}"

            raw_data.append({
                "id": doc.id,
                "title": data.get('title', '제목 없음'),
                "tags": data['tags'],
                "status": data.get('status', 'recruiting'),
                "category": raw_cat,
                "region": data.get('region', ''),
                "search_text": search_text_str,
                "keywords": enriched_keywords 
            })
            
    cached_data = raw_data
    
    if len(cached_data) > 0:
        print(f"📊 {len(cached_data)}개 스터디 학습 완료")
        vector_corpus = [item["search_text"] for item in cached_data]
        doc_embeddings = model.encode(vector_corpus, convert_to_tensor=True)
        bm25_corpus = [item["tags"] for item in cached_data]
        bm25 = BM25Okapi(bm25_corpus)
        print("✅ 서버 준비 완료!")
    else:
        print("⚠️ 데이터 없음")

class MatchRequest(BaseModel):
    query: str
    top_k: int = 5

@app.post("/recommend")
async def recommend(req: MatchRequest):
    global cached_data, doc_embeddings, bm25
    
    if not cached_data or doc_embeddings is None:
        return {"results": []}
        
    query = req.query
    tokenized_query = query.split()
    
    # 1. 의미(Vector) 점수
    query_embedding = model.encode(query, convert_to_tensor=True)
    vector_scores = util.cos_sim(query_embedding, doc_embeddings)[0].cpu().numpy()
    
    results_list = []

    for i, item in enumerate(cached_data):
        item_tags = item['tags']
        item_keywords = item['keywords'] 
        
        base_vector_score = float(vector_scores[i]) 
        
        final_score = 0.0
        match_type = "Vector (의미)"

        # (A) 태그 완전 일치 (Priority 1)
        is_exact_match = any(q_word in item_tags for q_word in tokenized_query)
        
        # (B) 태그 부분 일치 (Priority 2)
        is_partial_match = any((q_word in t) or (t in q_word) for t in item_tags for q_word in tokenized_query)
        
        # (C) 카테고리 연관 키워드 일치 (Priority 3)
        is_category_match = any(q_word in item_keywords for q_word in tokenized_query)

        if is_exact_match:
            # 🔥 [수정됨] 완전 일치 시 무조건 100% (1.0) 부여
            # 동점자 처리를 위해 아주 미세한 벡터 점수(0.0001)만 더해줌 (정렬용)
            final_score = 1.0 + (base_vector_score * 0.0001) 
            match_type = "Exact (완전일치)"
            
        elif is_partial_match:
            # 부분 일치: 75% ~ 89%
            final_score = 0.75 + (base_vector_score * 0.14)
            match_type = "Keyword (부분일치)"
            
        elif is_category_match:
            # 카테고리/연관어 일치: 60% ~ 74%
            final_score = 0.6 + (base_vector_score * 0.14)
            match_type = "Category (관련분야)"
            
        else:
            # 순수 의미 매칭: 20% ~ 59%
            final_score = 0.2 + (base_vector_score * 0.65)
            match_type = "Vector (의미)"

        if final_score < 0.15: continue

        # 화면에 보여줄 때는 1.0을 초과하지 않도록 max 처리
        display_score = min(final_score, 1.0)

        results_list.append({
            "id": item['id'],
            "title": item['title'],
            "tags": item['tags'],
            "score": round(display_score, 4), # 1.0000 (100%)
            "match_type": match_type,
            "category": item['category'],
            "status": item['status'],
            "region": item['region']
        })

    results_list.sort(key=lambda x: x["score"], reverse=True)
    final_results = results_list[:req.top_k]
        
    return {"results": final_results}

@app.get("/refresh")
async def refresh():
    await startup_event()
    return {"status": "ok"}