const { useState } = React;

/**
 * 고객 피드백 입력 및 분석 결과 표시 컴포넌트
 */
function FeedbackForm() {
  const [formData, setFormData] = useState({
    customer_id: '',
    content: '',
    channel: '자사몰',
    assignee_id: '',
  });
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const payload = {
        customer_id: formData.customer_id || `customer_${Date.now()}`,
        content: formData.content,
        channel: formData.channel,
        ...(formData.assignee_id && { assignee_id: formData.assignee_id }),
      };

      const response = await fetch('/feedback', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || '피드백 등록에 실패했습니다.');
      }

      const data = await response.json();
      setResult(data);
      
      // 폼 초기화 (content만 유지)
      setFormData((prev) => ({
        ...prev,
        content: '',
      }));
    } catch (err) {
      setError(err.message || '알 수 없는 오류가 발생했습니다.');
    } finally {
      setLoading(false);
    }
  };

  const getSeverityColor = (severity) => {
    const colors = {
      critical: 'bg-red-100 text-red-800 border-red-300',
      high: 'bg-orange-100 text-orange-800 border-orange-300',
      medium: 'bg-yellow-100 text-yellow-800 border-yellow-300',
      low: 'bg-green-100 text-green-800 border-green-300',
    };
    return colors[severity] || colors.medium;
  };

  const getSentimentColor = (sentiment) => {
    const colors = {
      positive: 'text-green-600',
      negative: 'text-red-600',
      neutral: 'text-gray-600',
    };
    return colors[sentiment] || colors.neutral;
  };

  const getSentimentText = (sentiment) => {
    const texts = {
      positive: '긍정적',
      negative: '부정적',
      neutral: '중립적',
    };
    return texts[sentiment] || sentiment;
  };

  return (
    <div className="max-w-4xl mx-auto p-6 space-y-6">
      {/* 피드백 입력 폼 */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h2 className="text-2xl font-bold text-gray-800 mb-6">고객 피드백 등록</h2>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label htmlFor="customer_id" className="block text-sm font-medium text-gray-700 mb-1">
                고객 ID <span className="text-gray-400">(선택)</span>
              </label>
              <input
                type="text"
                id="customer_id"
                name="customer_id"
                value={formData.customer_id}
                onChange={handleChange}
                placeholder="고객 ID를 입력하세요"
                className="w-full px-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>

            <div>
              <label htmlFor="channel" className="block text-sm font-medium text-gray-700 mb-1">
                채널 <span className="text-red-500">*</span>
              </label>
              <select
                id="channel"
                name="channel"
                value={formData.channel}
                onChange={handleChange}
                required
                className="w-full px-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="자사몰">자사몰</option>
                <option value="네이버">네이버</option>
                <option value="쿠팡">쿠팡">쿠팡</option>
                <option value="이메일">이메일</option>
                <option value="전화">전화</option>
                <option value="기타">기타</option>
              </select>
            </div>
          </div>

          <div>
            <label htmlFor="content" className="block text-sm font-medium text-gray-700 mb-1">
              피드백 내용 <span className="text-red-500">*</span>
            </label>
            <textarea
              id="content"
              name="content"
              value={formData.content}
              onChange={handleChange}
              required
              rows={5}
              placeholder="고객 피드백을 입력하세요..."
              className="w-full px-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
            />
          </div>

          <div>
            <label htmlFor="assignee_id" className="block text-sm font-medium text-gray-700 mb-1">
              담당자 ID <span className="text-gray-400">(선택)</span>
            </label>
            <input
              type="text"
              id="assignee_id"
              name="assignee_id"
              value={formData.assignee_id}
              onChange={handleChange}
              placeholder="담당자 ID를 입력하세요"
              className="w-full px-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-blue-600 text-white py-3 px-6 rounded-md font-medium hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? (
              <span className="flex items-center justify-center">
                <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                분석 중...
              </span>
            ) : (
              '피드백 등록 및 분석'
            )}
          </button>
        </form>

        {error && (
          <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-md">
            <p className="text-red-800 text-sm">{error}</p>
          </div>
        )}
      </div>

      {/* 분석 결과 카드 */}
      {result && result.analysis && (
        <div className="bg-white rounded-lg shadow-md p-6 animate-fade-in">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-xl font-bold text-gray-800">분석 결과</h3>
            <span className={`px-3 py-1 rounded-full text-sm font-semibold border ${getSeverityColor(result.analysis.severity)}`}>
              {result.analysis.severity.toUpperCase()}
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
            <div className="bg-gray-50 p-4 rounded-md">
              <p className="text-sm text-gray-600 mb-1">피드백 ID</p>
              <p className="text-lg font-semibold text-gray-800">#{result.feedback_id}</p>
            </div>
            <div className="bg-gray-50 p-4 rounded-md">
              <p className="text-sm text-gray-600 mb-1">감정</p>
              <p className={`text-lg font-semibold ${getSentimentColor(result.analysis.sentiment)}`}>
                {getSentimentText(result.analysis.sentiment)}
              </p>
            </div>
            <div className="bg-gray-50 p-4 rounded-md">
              <p className="text-sm text-gray-600 mb-1">카테고리</p>
              <p className="text-lg font-semibold text-gray-800">{result.analysis.category}</p>
            </div>
            <div className="bg-gray-50 p-4 rounded-md">
              <p className="text-sm text-gray-600 mb-1">채널</p>
              <p className="text-lg font-semibold text-gray-800">{result.channel}</p>
            </div>
          </div>

          <div className="space-y-4">
            <div className="border-l-4 border-blue-500 pl-4">
              <p className="text-sm font-medium text-gray-600 mb-1">요약</p>
              <p className="text-gray-800">{result.analysis.summary}</p>
            </div>

            <div className="border-l-4 border-green-500 pl-4">
              <p className="text-sm font-medium text-gray-600 mb-1">주요 키워드</p>
              <div className="flex flex-wrap gap-2">
                {result.analysis.keywords.split(',').map((keyword, idx) => (
                  <span
                    key={idx}
                    className="px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm"
                  >
                    {keyword.trim()}
                  </span>
                ))}
              </div>
            </div>

            <div className="border-l-4 border-purple-500 pl-4">
              <p className="text-sm font-medium text-gray-600 mb-1">개선 제안</p>
              <p className="text-gray-800">{result.analysis.improvement_suggestion}</p>
            </div>

            {result.analysis.response_template && (
              <div className="border-l-4 border-amber-500 pl-4 bg-amber-50 p-4 rounded-md">
                <p className="text-sm font-medium text-gray-600 mb-2">생성된 응대문</p>
                <p className="text-gray-800 italic">{result.analysis.response_template}</p>
              </div>
            )}
          </div>

          <div className="mt-4 pt-4 border-t border-gray-200">
            <p className="text-xs text-gray-500">
              생성 시간: {new Date(result.created_at).toLocaleString('ko-KR')}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}

// 컴포넌트를 전역으로 export
window.FeedbackForm = FeedbackForm;

