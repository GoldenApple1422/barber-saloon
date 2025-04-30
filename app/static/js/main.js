document.addEventListener('DOMContentLoaded', function() {
    // start the form validations for all forms
    setupFormValidation();
    
    // start admin dashboard if on admin page
    if (document.querySelector('.admin-dashboard')) {
        setupAdminDashboard();
    }
});

/* 
    Setup for form validation
*/
function setupFormValidation() {
    const forms = document.querySelectorAll('form'); // here i'm getting all the forms into this variable

    forms.forEach(form => {

        // 1.
        form.addEventListener('submit', function(e) {

            // for every submit, I validate the entire form
            if (!validateInput(this)) {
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

function validateInput(input) {
    let isInputValid = true;
    
    // find an element that combines the input field's ID + '-error'
    let errorElement = document.getElementById(`${input.id}-error`); 

    // if element is null (doesn't exist), i create it and append it
    if (!errorElement) {
        errorElement = document.createElement('span');
        errorElement.id = `${input.id}-error`;
        errorElement.className = 'error-message';
        input.parentNode.appendChild(errorElement);
    }

    // remove previous errors
    errorElement.textContent = '';
    input.classList.remove('is-invalid');

    /*
        START OF CHECKS
    */

    // checking required fields
    if (input.required && input.value.trim() === '') {
        errorElement.textContent = 'This field is required to be filled!';
        input.classList.add('is-invalid');

        isInputValid = false;
    }

    // checking email format
    if (input.type === 'email' && input.value.trim() !== '') {

        if (!input.value.includes('@') || !input.value.includes('.')) {
            errorElement.textContent = 'This is not a valid email address!';
            input.classList.add('is-invalid');

            isInputValid = false;
        }

    }

    // checking password confirmation
    if (input.id === 'confirm_password') {

        const passwordInput = document.getElementById('password');

        if (passwordInput && input.value !== passwordInput.value) {
            errorElement.textContent = 'Passwords do not match!';
            input.classList.add('is-invalid');

            isInputValid = false;
        }
    }

    /*
        // checking password length
        if (input.id === 'password' && input.value.trim() !== '') {
            if (input.value.length < 6) {
                errorElement.textContent = 'Password must have at least 6 characters';
                input.classList.add('is-invalid');
                isInputValid = false;
            }
        }
    */

    /*
        END OF CHECKS
     */
    return isInputValid;
}

/* 
    Setup for admin dashboard
*/

/*
function setupAdminDashboard() {
    setupUserActions();
    setupAdminConfirmations();
}
*/

/*

IM GONNA CHANGE THAT

// quick user actions in admin panel
function setupUserActions() {
    const actionButtons = document.querySelectorAll('.admin-action-btn');
    
    actionButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            if (this.hasAttribute('data-confirm')) {
                e.preventDefault();
                
                if (confirm(this.getAttribute('data-confirm'))) {
                    // if it's a form button, submit the form
                    if (this.form) {
                        this.form.submit();
                    } 
                    else {
                        // Otherwise, follow the link
                        window.location.href = this.getAttribute('href');
                    }
                }
            }
        });
    });
}
*/

/*
// function to setup confirmations for the admin actions
function setupAdminConfirmations() {
    const deleteButtons = document.querySelectorAll('.delete-btn');
    
    deleteButtons.forEach(button => {
        if (!button.hasAttribute('data-confirm')) {
            button.setAttribute('data-confirm', 'Are you sure you want to delete this item? This action cannot be undone.');
        }
        
        button.addEventListener('click', function(e) {
            e.preventDefault();
            
            if (confirm(this.getAttribute('data-confirm'))) {
                if (this.form) {
                    this.form.submit();
                } 
                else {
                    window.location.href = this.getAttribute('href');
                }
            }
        });
    });
}
*/