-- AICC 데이터베이스 조회 SQL문

-- 1. feedback 테이블 전체 조회
SELECT 
    feedback_id,
    customer_id,
    content,
    channel,
    assignee_id,
    created_at,
    updated_at,
    deleted_at
FROM feedback
WHERE deleted_at IS NULL  -- Soft Delete 제외
ORDER BY created_at DESC;

-- 2. feedback_analysis 테이블 전체 조회 (응대문 포함)
SELECT 
    analysis_id,
    feedback_id,
    sentiment,
    summary,
    keywords,
    category,
    improvement_suggestion,
    severity,
    response_template,  -- LLM이 생성한 응대문
    created_at
FROM feedback_analysis
ORDER BY created_at DESC;

-- 3. feedback과 feedback_analysis 조인 조회 (분석 완료된 피드백, 응대문 포함)
SELECT 
    f.feedback_id,
    f.customer_id,
    f.content AS feedback_content,
    f.channel,
    f.assignee_id,
    f.created_at AS feedback_created_at,
    a.analysis_id,
    a.sentiment,
    a.summary,
    a.keywords,
    a.category,
    a.improvement_suggestion,
    a.severity,
    a.response_template,  -- LLM이 생성한 응대문
    a.created_at AS analysis_created_at
FROM feedback f
LEFT JOIN feedback_analysis a ON f.feedback_id = a.feedback_id
WHERE f.deleted_at IS NULL
ORDER BY f.created_at DESC;

-- 4. 분석이 완료되지 않은 피드백만 조회
SELECT 
    f.feedback_id,
    f.customer_id,
    f.content,
    f.channel,
    f.created_at
FROM feedback f
LEFT JOIN feedback_analysis a ON f.feedback_id = a.feedback_id
WHERE a.analysis_id IS NULL
  AND f.deleted_at IS NULL
ORDER BY f.created_at DESC;

-- 5. 심각도별 피드백 조회
SELECT 
    f.feedback_id,
    f.customer_id,
    f.content,
    f.channel,
    a.severity,
    a.sentiment,
    a.category,
    f.created_at
FROM feedback f
INNER JOIN feedback_analysis a ON f.feedback_id = a.feedback_id
WHERE f.deleted_at IS NULL
ORDER BY 
    CASE a.severity
        WHEN 'critical' THEN 1
        WHEN 'high' THEN 2
        WHEN 'medium' THEN 3
        WHEN 'low' THEN 4
    END,
    f.created_at DESC;

-- 6. 감정별 통계 조회
SELECT 
    a.sentiment,
    COUNT(*) AS count,
    COUNT(*) * 100.0 / (SELECT COUNT(*) FROM feedback_analysis) AS percentage
FROM feedback_analysis a
GROUP BY a.sentiment
ORDER BY count DESC;

-- 7. 카테고리별 통계 조회
SELECT 
    a.category,
    COUNT(*) AS count,
    COUNT(*) * 100.0 / (SELECT COUNT(*) FROM feedback_analysis) AS percentage
FROM feedback_analysis a
GROUP BY a.category
ORDER BY count DESC;

-- 8. 특정 피드백의 상세 정보와 분석 결과 조회 (응대문 포함)
SELECT 
    f.feedback_id,
    f.customer_id,
    f.content AS feedback_content,
    f.channel,
    f.assignee_id,
    f.created_at AS feedback_created_at,
    f.updated_at AS feedback_updated_at,
    a.analysis_id,
    a.sentiment,
    a.summary,
    a.keywords,
    a.category,
    a.improvement_suggestion,
    a.severity,
    a.response_template,  -- LLM이 생성한 응대문
    a.created_at AS analysis_created_at
FROM feedback f
LEFT JOIN feedback_analysis a ON f.feedback_id = a.feedback_id
WHERE f.feedback_id = ?  -- 특정 feedback_id로 조회 시
  AND f.deleted_at IS NULL;

-- 9. 응대문만 조회 (간단 확인용)
SELECT 
    feedback_id,
    response_template,
    severity,
    sentiment,
    created_at
FROM feedback_analysis
WHERE response_template IS NOT NULL
ORDER BY created_at DESC;

