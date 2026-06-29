document.getElementById('questionForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const question = document.getElementById('questionInput').value.trim();
    if (!question) return;

    // Show loading, hide results
    document.getElementById('loadingSpinner').style.display = 'block';
    document.getElementById('resultsContainer').style.display = 'none';
    document.getElementById('examplesSection').style.display = 'none';

    try {
        const response = await fetch('/api/query', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ question })
        });

        const data = await response.json();

        if (response.ok) {
            displayResults(data);
        } else {
            displayError(data.error || 'An error occurred');
        }
    } catch (error) {
        displayError(`Network error: ${error.message}`);
    } finally {
        document.getElementById('loadingSpinner').style.display = 'none';
    }
});

function displayResults(data) {
    const container = document.getElementById('resultsContainer');

    // Display question
    document.getElementById('displayedQuestion').textContent = data.question;
    document.getElementById('questionDisplay').style.display = 'block';

    // Display retrieved context
    const contextList = document.getElementById('contextList');
    contextList.innerHTML = '';

    data.retrieved_context.forEach((doc, index) => {
        const similarity = 1 - data.distances[index];
        const topic = data.topics[index] || 'general';

        const contextItem = document.createElement('div');
        contextItem.className = 'context-item';
        contextItem.innerHTML = `
            <div class="context-text">${escapeHtml(doc)}</div>
            <div class="context-meta">
                <span class="meta-badge">Topic: ${escapeHtml(topic)}</span>
                <span class="meta-badge">Similarity: ${(similarity * 100).toFixed(1)}%</span>
            </div>
        `;
        contextList.appendChild(contextItem);
    });
    document.getElementById('contextSection').style.display = 'block';

    // Display response
    document.getElementById('assistantResponse').textContent = data.assistant_response;
    document.getElementById('responseSection').style.display = 'block';

    // Hide error section
    document.getElementById('errorSection').style.display = 'none';

    container.style.display = 'block';
}

function displayError(error) {
    document.getElementById('errorMessage').textContent = error;
    document.getElementById('errorSection').style.display = 'block';

    // Hide other sections
    document.getElementById('questionDisplay').style.display = 'none';
    document.getElementById('contextSection').style.display = 'none';
    document.getElementById('responseSection').style.display = 'none';

    document.getElementById('resultsContainer').style.display = 'block';
}

function setQuestion(question) {
    document.getElementById('questionInput').value = question;
    document.getElementById('questionInput').focus();
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}
