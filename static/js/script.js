document.addEventListener('DOMContentLoaded', function() {
    const previewBtn = document.getElementById('preview-btn');
    if (previewBtn) {
        previewBtn.addEventListener('click', handlePreview);
    }

    const searchInput = document.getElementById('search-input');
    if (searchInput) {
        searchInput.addEventListener('input', debounce(handleSearchSuggest, 300));
    }
});

function handlePreview() {
    const contentField = document.querySelector('textarea[name="content"]');
    const previewArea = document.getElementById('preview-area');
    const previewContent = previewArea.querySelector('.preview-content');

    if (!contentField || !previewArea || !previewContent) return;

    const markdown = contentField.value;

    previewContent.innerHTML = '<p>Loading preview...</p>';
    previewArea.classList.remove('hidden');

    fetch('/preview/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({ content: markdown })
    })
    .then(response => response.json())
    .then(data => {
        if (data.html) {
            previewContent.innerHTML = data.html;
        } else {
            previewContent.innerHTML = '<p class="error">Error rendering preview.</p>';
        }
    })
    .catch(error => {
        previewContent.innerHTML = '<p class="error">Failed to load preview.</p>';
        console.error('Preview error:', error);
    });
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function debounce(func, delay) {
    let timeout;
    return function(...args) {
        clearTimeout(timeout);
        timeout = setTimeout(() => func.apply(this, args), delay);
    };
}

function handleSearchSuggest(event) {
    const query = event.target.value.trim();
    const suggestionsBox = document.getElementById('search-suggestions');
    
    if (query.length === 0) {
        if (suggestionsBox) suggestionsBox.innerHTML = '';
        return;
    }

    fetch(`/api/search-suggestions/?q=${encodeURIComponent(query)}`)
        .then(response => response.json())
        .then(data => {
            if (!suggestionsBox) return;
            if (data.length === 0) {
                suggestionsBox.innerHTML = '<div class="suggestion-item">No matches</div>';
                return;
            }
            const html = data.map(title => 
                `<div class="suggestion-item" data-title="${title}">${title}</div>`
            ).join('');
            suggestionsBox.innerHTML = html;

            document.querySelectorAll('.suggestion-item').forEach(item => {
                item.addEventListener('click', () => {
                    window.location.href = `/wiki/${encodeURIComponent(item.dataset.title)}/`;
                });
            });
        })
        .catch(err => console.error('Suggestion error:', err));
}