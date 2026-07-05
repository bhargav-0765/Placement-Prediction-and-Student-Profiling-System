function getCSRFToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]').value;
}

function startTest(type) {
    currentTestType = type;
    document.getElementById('test-selection').style.display = 'none';
    document.getElementById('test-container').style.display = 'block';
    document.getElementById('test-title').innerText = type === 'aptitude' ? 'Generating Aptitude Test...' : 'Generating Technical Test...';
    document.getElementById('test-progress').innerText = 'Please wait while Gemini generates your questions...';
    
    fetch(`/api/generate-test/?type=${type}`)
        .then(response => response.json())
        .then(data => {
            renderQuestions(data.questions, type);
        })
        .catch(error => {
            console.error('Error fetching questions:', error);
            document.getElementById('test-progress').innerText = 'Failed to load test. Please refresh and try again.';
        });
}

function renderQuestions(questions, type) {
    const wrapper = document.getElementById('questions-wrapper');
    wrapper.innerHTML = '';
    
    document.getElementById('test-title').innerText = type === 'aptitude' ? 'Aptitude Assessment' : 'Technical Assessment';
    document.getElementById('test-progress').innerText = `${questions.length} Questions Total`;
    
    questions.forEach((q, index) => {
        const qDiv = document.createElement('div');
        qDiv.className = 'question-card';
        qDiv.style.marginBottom = '2rem';
        qDiv.style.padding = '1.5rem';
        qDiv.style.background = '#ffffff';
        qDiv.style.border = '1px solid #dee2e6';
        qDiv.style.borderRadius = '8px';
        
        let html = `
            <div style="display: flex; justify-content: space-between;">
                <h4 style="margin-top: 0; color: var(--accent);">Q${index + 1}. ${q.question}</h4>
                <span style="font-size: 0.8rem; color: var(--text-secondary); background: #f8f9fa; border: 1px solid #dee2e6; padding: 2px 8px; border-radius: 10px;">${q.category}</span>
            </div>
            <div class="options-container" style="display: flex; flex-direction: column; gap: 10px; margin-top: 1rem;">
        `;
        
        q.options.forEach(opt => {
            html += `
                <label style="display: flex; align-items: center; gap: 10px; padding: 10px; background: #f8f9fa; border: 1px solid #dee2e6; border-radius: 4px; cursor: pointer;">
                    <input type="radio" name="q_${q.id}" value="${opt.replace(/"/g, '&quot;')}">
                    ${opt}
                </label>
            `;
        });
        
        html += `</div>`;
        qDiv.innerHTML = html;
        wrapper.appendChild(qDiv);
    });
    
    document.getElementById('submit-btn').style.display = 'block';
}

function submitTest() {
    const answers = {};
    const inputs = document.querySelectorAll('input[type="radio"]:checked');
    
    inputs.forEach(input => {
        const qId = input.name.split('_')[1];
        answers[qId] = input.value;
    });
    
    document.getElementById('submit-btn').innerText = 'Submitting...';
    document.getElementById('submit-btn').disabled = true;
    
    fetch('/api/evaluate-test/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        },
        body: JSON.stringify({
            answers: answers,
            type: currentTestType,
            session_id: sessionId
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            if (data.is_completed) {
                alert('Assessment fully completed! Your Readiness Score has been calculated.');
                window.location.href = '/dashboard/';
            } else {
                alert('Section completed! Please proceed to the next section.');
                window.location.reload();
            }
        } else {
            alert('Error submitting test: ' + data.message);
            document.getElementById('submit-btn').innerText = 'Submit Assessment';
            document.getElementById('submit-btn').disabled = false;
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Failed to submit test. Check console.');
        document.getElementById('submit-btn').innerText = 'Submit Assessment';
        document.getElementById('submit-btn').disabled = false;
    });
}
