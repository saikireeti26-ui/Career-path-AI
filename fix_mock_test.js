// Fix for mock test integration - inject this script to override signup behavior
(function() {
    'use strict';
    
    // Override the fetch function to intercept jobseeker signup
    const originalFetch = window.fetch;
    window.fetch = function(...args) {
        const [url, options] = args;
        
        // Check if this is a jobseeker signup request
        if (url === '/api/jobseekers' && options?.method === 'POST') {
            return originalFetch.apply(this, args)
                .then(response => {
                    // If signup is successful, redirect to mock test instead
                    if (response.ok) {
                        return response.json().then(userData => {
                            // Store user data
                            const userData = JSON.parse(sessionStorage.getItem('careerpath_user') || '{}');
                            sessionStorage.setItem('careerpath_user', JSON.stringify({ 
                                ...userData, 
                                timestamp: Date.now() 
                            }));
                            
                            // Get skills from the request payload
                            const payload = JSON.parse(options.body);
                            const skills = payload.skills || ['JavaScript', 'Python'];
                            
                            // Redirect to mock test
                            console.log('Redirecting to mock test for jobseeker signup...');
                            window.location.href = `mock_test.html?skills=${encodeURIComponent(skills.join(','))}`;
                            
                            // Return a promise that never resolves to prevent original redirect
                            return new Promise(() => {});
                        });
                    }
                    return response;
                })
                .catch(error => {
                    console.error('Fetch error:', error);
                    throw error;
                });
        }
        
        // For all other requests, use original fetch
        return originalFetch.apply(this, args);
    };
    
    console.log('Mock test integration loaded successfully!');
})();
