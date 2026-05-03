const API_BASE = '';

document.addEventListener('DOMContentLoaded', function() {
    const equationInput = document.getElementById('equation-input');
    const balanceBtn = document.getElementById('balance-btn');
    const resetBtn = document.getElementById('reset-btn');
    const resultSection = document.getElementById('result-section');
    const errorSection = document.getElementById('error-section');
    const originalEq = document.getElementById('original-eq');
    const balancedEq = document.getElementById('balanced-eq');
    const errorMessage = document.getElementById('error-message');
    const loadingOverlay = document.getElementById('loading-overlay');
    const historyToggle = document.getElementById('history-toggle');
    const historyContent = document.getElementById('history-content');
    const historyList = document.getElementById('history-list');
    const emptyHistory = document.getElementById('empty-history');
    const recordCount = document.getElementById('record-count');
    const dateFilter = document.getElementById('date-filter');
    const clearAllBtn = document.getElementById('clear-all-btn');
    const exampleBtns = document.querySelectorAll('.example-btn');
    const toggleText = document.getElementById('toggle-text');
    const toggleArrow = document.getElementById('toggle-arrow');
    const confirmModal = document.getElementById('confirm-modal');
    const confirmMessage = document.getElementById('confirm-message');
    const confirmYes = document.getElementById('confirm-yes');
    const confirmNo = document.getElementById('confirm-no');

    let pendingAction = null;
    let historyExpanded = false;

    init();

    function init() {
        loadHistory();
        setupEventListeners();
        equationInput.focus();
    }

    function setupEventListeners() {
        balanceBtn.addEventListener('click', handleBalance);
        resetBtn.addEventListener('click', handleReset);
        equationInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                handleBalance();
            }
        });

        historyToggle.addEventListener('click', toggleHistory);
        dateFilter.addEventListener('change', handleDateFilter);
        clearAllBtn.addEventListener('click', function() {
            showConfirm('确定要清空所有实验记录吗？此操作无法撤销。', function() {
                clearAllHistory();
            });
        });

        exampleBtns.forEach(function(btn) {
            btn.addEventListener('click', function() {
                const equation = this.getAttribute('data-equation');
                equationInput.value = equation;
                equationInput.focus();
                hideResult();
            });
        });

        confirmYes.addEventListener('click', function() {
            if (pendingAction) {
                pendingAction();
                pendingAction = null;
            }
            hideModal();
        });

        confirmNo.addEventListener('click', function() {
            pendingAction = null;
            hideModal();
        });

        confirmModal.addEventListener('click', function(e) {
            if (e.target === confirmModal) {
                pendingAction = null;
                hideModal();
            }
        });

        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape') {
                if (!confirmModal.classList.contains('hidden')) {
                    pendingAction = null;
                    hideModal();
                }
            }
        });
    }

    async function handleBalance() {
        const equation = equationInput.value.trim();
        
        if (!equation) {
            showError('请输入化学方程式');
            return;
        }

        showLoading();
        hideResult();
        hideError();

        try {
            const response = await fetch(`${API_BASE}/api/balance`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ equation: equation })
            });

            const result = await response.json();
            hideLoading();

            if (result.success) {
                showResult(result);
                loadHistory();
            } else {
                showError(result.error || '配平失败，请检查方程式格式');
            }
        } catch (error) {
            hideLoading();
            showError('网络错误，请稍后重试');
            console.error('Balance error:', error);
        }
    }

    function handleReset() {
        equationInput.value = '';
        hideResult();
        hideError();
        equationInput.focus();
    }

    function showResult(result) {
        resultSection.classList.remove('hidden');
        originalEq.textContent = result.original;
        balancedEq.innerHTML = result.colored_html;
        
        resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    function hideResult() {
        resultSection.classList.add('hidden');
    }

    function showError(message) {
        errorSection.classList.remove('hidden');
        errorMessage.textContent = message;
        
        errorSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    function hideError() {
        errorSection.classList.add('hidden');
    }

    function showLoading() {
        loadingOverlay.classList.remove('hidden');
    }

    function hideLoading() {
        loadingOverlay.classList.add('hidden');
    }

    function toggleHistory() {
        historyExpanded = !historyExpanded;
        
        if (historyExpanded) {
            historyContent.classList.remove('hidden');
            historyToggle.classList.add('expanded');
            toggleText.textContent = '收起';
            toggleArrow.textContent = '▲';
        } else {
            historyContent.classList.add('hidden');
            historyToggle.classList.remove('expanded');
            toggleText.textContent = '展开查看';
            toggleArrow.textContent = '▼';
        }
    }

    async function loadHistory(filterDate = '') {
        try {
            let url = `${API_BASE}/api/experiments`;
            if (filterDate) {
                url += `?date=${encodeURIComponent(filterDate)}`;
            }

            const response = await fetch(url);
            const result = await response.json();

            if (result.success) {
                updateHistoryUI(result);
            } else {
                console.error('Load history error:', result.error);
            }
        } catch (error) {
            console.error('Load history error:', error);
        }
    }

    function updateHistoryUI(result) {
        const experiments = result.experiments;
        const availableDates = result.available_dates;
        const totalCount = result.total_count;

        recordCount.textContent = totalCount;

        updateDateFilter(availableDates);

        if (experiments.length === 0) {
            historyList.classList.add('hidden');
            emptyHistory.classList.remove('hidden');
        } else {
            emptyHistory.classList.add('hidden');
            historyList.classList.remove('hidden');
            renderHistoryList(experiments);
        }
    }

    function updateDateFilter(dates) {
        const currentValue = dateFilter.value;
        
        dateFilter.innerHTML = '<option value="">全部日期</option>';
        
        dates.forEach(function(date) {
            const option = document.createElement('option');
            option.value = date;
            option.textContent = formatDate(date);
            dateFilter.appendChild(option);
        });

        if (dates.indexOf(currentValue) !== -1) {
            dateFilter.value = currentValue;
        }
    }

    function formatDate(dateStr) {
        const date = new Date(dateStr + 'T00:00:00');
        const year = date.getFullYear();
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const day = String(date.getDate()).padStart(2, '0');
        const weekDays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
        const weekDay = weekDays[date.getDay()];
        
        return `${year}年${month}月${day}日 ${weekDay}`;
    }

    function formatDateTime(dateTimeStr) {
        try {
            const date = new Date(dateTimeStr);
            const now = new Date();
            const diffMs = now - date;
            const diffMins = Math.floor(diffMs / 60000);
            const diffHours = Math.floor(diffMs / 3600000);
            const diffDays = Math.floor(diffMs / 86400000);

            if (diffMins < 1) {
                return '刚刚';
            } else if (diffMins < 60) {
                return `${diffMins}分钟前`;
            } else if (diffHours < 24) {
                return `${diffHours}小时前`;
            } else if (diffDays < 7) {
                return `${diffDays}天前`;
            } else {
                const year = date.getFullYear();
                const month = String(date.getMonth() + 1).padStart(2, '0');
                const day = String(date.getDate()).padStart(2, '0');
                const hours = String(date.getHours()).padStart(2, '0');
                const mins = String(date.getMinutes()).padStart(2, '0');
                return `${year}-${month}-${day} ${hours}:${mins}`;
            }
        } catch (e) {
            return dateTimeStr;
        }
    }

    function renderHistoryList(experiments) {
        historyList.innerHTML = '';

        experiments.forEach(function(exp) {
            const item = document.createElement('div');
            item.className = 'history-item';
            
            item.innerHTML = `
                <div class="history-time">
                    <span>🕐</span>
                    <span>${formatDateTime(exp.created_at)}</span>
                </div>
                <div class="history-original">
                    <span>原始：</span>${escapeHtml(exp.original_equation)}
                </div>
                <div class="history-result">
                    ${exp.colored_html}
                </div>
            `;

            historyList.appendChild(item);
        });
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    function handleDateFilter() {
        const selectedDate = dateFilter.value;
        loadHistory(selectedDate);
    }

    async function clearAllHistory() {
        try {
            const response = await fetch(`${API_BASE}/api/experiments/clear`, {
                method: 'DELETE'
            });

            const result = await response.json();

            if (result.success) {
                dateFilter.value = '';
                loadHistory();
            } else {
                console.error('Clear history error:', result.error);
            }
        } catch (error) {
            console.error('Clear history error:', error);
        }
    }

    function showConfirm(message, onConfirm) {
        confirmMessage.textContent = message;
        pendingAction = onConfirm;
        confirmModal.classList.remove('hidden');
    }

    function hideModal() {
        confirmModal.classList.add('hidden');
    }
});
