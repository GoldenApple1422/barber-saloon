document.addEventListener('DOMContentLoaded', function() {
    // Start the form validations for all forms
    setupFormValidation();
    
    // Start admin dashboard if on admin page
    if (document.querySelector('.admin-dashboard')) {
        setupAdminDashboard();
    }
});

// Setup for form validation
function setupFormValidation() {
    const forms = document.querySelectorAll('form'); // here i'm getting all the forms into this variable

    forms.forEach(form => {

        // 1.
        form.addEventListener('submit', function(e) {

            // for every submit, I validate the entire form
            if (!validateForm(this)) {
                e.preventDefault(); // preventing the submit if validation is wrong
            }
        });

        // 2.
        const inputs = form.querySelectorAll('input, select, textarea');

        // live validation for any interaction
        inputs.forEach(input => {
            input.addEventListener('blur', function(){
                
                /* 
                    blur fires when a part of the form loses focus
                    this works as a real time validation for an immediate feedback
                */
                validateInput(this);
            });
        });
    });
}