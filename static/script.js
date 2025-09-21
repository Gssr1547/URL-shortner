document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('shorten-form');
    
    if (form) {
        form.addEventListener('submit', function(e) {
            // Basic client-side validation
            const urlInput = form.querySelector('input[name="url"]');
            if (!urlInput.value) {
                e.preventDefault();
                alert('Please enter a URL');
                urlInput.focus();
                return false;
            }
            
            // Add http:// if missing
            if (!urlInput.value.startsWith('http://') && !urlInput.value.startsWith('https://')) {
                urlInput.value = 'http://' + urlInput.value;
            }
        });
    }
    
    // Handle redirect page
    const redirectLink = document.getElementById('redirect-link');
    if (redirectLink) {
        // Get the full URL and set it as the href
        const fullUrl = window.location.href;
        redirectLink.href = fullUrl;
    }
});