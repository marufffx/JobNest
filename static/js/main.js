document.addEventListener("DOMContentLoaded", function () {

    const navToggle = document.getElementById("navToggle");
    const mainNav = document.getElementById("mainNav");
    if (navToggle && mainNav) {
        navToggle.addEventListener("click", function () {
            mainNav.classList.toggle("open");
        });
    }


    document.querySelectorAll(".alert-close").forEach(function (button) {
        button.addEventListener("click", function () {
            const alertBox = button.closest(".alert");
            if (alertBox) {
                alertBox.remove();
            }
        });
    });

    const registerForm = document.getElementById("registerForm");
    const companyField = document.getElementById("companyNameField");
    if (registerForm && companyField) {
        const roleInputs = registerForm.querySelectorAll('input[name="role"]');
        function updateCompanyFieldVisibility() {
            const selected = registerForm.querySelector('input[name="role"]:checked');
            if (selected && selected.value === "employer") {
                companyField.style.display = "block";
            } else {
                companyField.style.display = "none";
            }
        }
        roleInputs.forEach(function (input) {
            input.addEventListener("change", updateCompanyFieldVisibility);
        });
        updateCompanyFieldVisibility();
    }

    
    document.querySelectorAll(".save-job-form").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            event.preventDefault();
            const button = form.querySelector("button[type='submit']");
            const formData = new FormData(form);

            fetch(form.action, {
                method: "POST",
                body: formData,
                headers: {
                    "X-Requested-With": "XMLHttpRequest",
                },
            })
                .then(function (response) {
                    if (!response.ok) {
                        throw new Error("Request failed");
                    }
                    return response.json();
                })
                .then(function (data) {
                    if (button) {
                        if (data.saved) {
                            button.classList.add("is-saved");
                            button.textContent = "Saved";
                        } else {
                            button.classList.remove("is-saved");
                            button.textContent = button.dataset.unsavedLabel || "Save";
                        }
                    }
                })
                .catch(function () {
                    form.submit();
                });
        });
    });
});
