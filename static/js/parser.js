document.addEventListener('DOMContentLoaded', function() {
    const parseForms = document.querySelectorAll('.parse-form');
    const predictBtn = document.getElementById('predict-btn');
    
    // Check if we are on the test center page
    if (parseForms.length > 0) {
        parseForms.forEach(form => {
            form.addEventListener('submit', function(e) {
                e.preventDefault();
                
                const category = this.dataset.category;
                const textarea = this.querySelector('textarea');
                const text = textarea.value.trim();
                const statusBadge = document.getElementById(`badge-${category}`);
                const feedbackDiv = document.getElementById(`feedback-${category}`);
                
                if (!text) {
                    showFeedback(feedbackDiv, "Please paste your score report text.", false);
                    return;
                }
                
                showFeedback(feedbackDiv, "Parsing score card...", true, 'info');
                
                // Construct Form Data
                const formData = new FormData();
                formData.append('category', category);
                formData.append('text', text);
                
                // POST request to Django parser API
                fetch('/api/parse-score/', {
                    method: 'POST',
                    body: formData,
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest'
                    }
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        showFeedback(feedbackDiv, data.message, true, 'success');
                        
                        // Update status badge
                        statusBadge.textContent = `${data.score}%`;
                        statusBadge.className = 'test-badge badge-completed';
                        
                        // Reset input field
                        textarea.value = '';
                        
                        // Check if we can unlock the prediction button
                        checkReadyState();
                    } else {
                        showFeedback(feedbackDiv, data.error || "Failed to parse text. Please check the pasted text structure.", true, 'error');
                    }
                })
                .catch(err => {
                    showFeedback(feedbackDiv, "Network error. Please try again.", true, 'error');
                    console.error("Score parsing error:", err);
                });
            });
        });
    }
    
    // Check coding sync button
    const fetchCodingBtn = document.getElementById('fetch-coding-btn');
    if (fetchCodingBtn) {
        fetchCodingBtn.addEventListener('click', function() {
            const feedbackDiv = document.getElementById('feedback-coding');
            const statusBadge = document.getElementById('badge-coding');
            
            showFeedback(feedbackDiv, "Fetching coding statistics...", true, 'info');
            
            fetch('/api/fetch-coding/', {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    showFeedback(feedbackDiv, `Synced coding score: ${data.score}%`, true, 'success');
                    statusBadge.textContent = `${data.score}%`;
                    statusBadge.className = 'test-badge badge-completed';
                    checkReadyState();
                } else {
                    showFeedback(feedbackDiv, data.details || "Could not find active profiles. Please add LeetCode/HackerRank usernames on the Dashboard first.", true, 'error');
                }
            })
            .catch(err => {
                showFeedback(feedbackDiv, "Network error. Failed to sync profiles.", true, 'error');
                console.error(err);
            });
        });
    }
    
    function showFeedback(element, message, show, type = 'info') {
        if (!element) return;
        
        if (!show) {
            element.style.display = 'none';
            return;
        }
        
        element.style.display = 'block';
        element.textContent = message;
        
        // Apply styling classes based on type
        if (type === 'success') {
            element.style.color = '#00ffcc';
            element.style.backgroundColor = 'rgba(0, 255, 204, 0.05)';
            element.style.border = '1px solid rgba(0, 255, 204, 0.1)';
        } else if (type === 'error') {
            element.style.color = '#ef4444';
            element.style.backgroundColor = 'rgba(239, 68, 68, 0.05)';
            element.style.border = '1px solid rgba(239, 68, 68, 0.1)';
        } else {
            element.style.color = '#94a3b8';
            element.style.backgroundColor = 'rgba(255, 255, 255, 0.02)';
            element.style.border = '1px solid rgba(255, 255, 255, 0.05)';
        }
        
        element.style.padding = '0.5rem';
        element.style.borderRadius = '8px';
        element.style.fontSize = '0.8rem';
        element.style.marginTop = '0.5rem';
    }
    
    function checkReadyState() {
        if (!predictBtn) return;
        
        const badges = document.querySelectorAll('.test-badge');
        let completedCount = 0;
        
        badges.forEach(badge => {
            if (badge.classList.contains('badge-completed')) {
                completedCount++;
            }
        });
        
        // If at least one test is completed, allow prediction (or all 4, but let's allow prediction if any test is taken!)
        if (completedCount > 0) {
            predictBtn.classList.remove('btn-secondary');
            predictBtn.classList.add('btn-primary');
            predictBtn.style.pointerEvents = 'auto';
            predictBtn.style.opacity = '1';
        }
    }
    
    // Initial check
    checkReadyState();
});
