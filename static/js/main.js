/* Global UI helpers for AI-Powered Smart Mock Interviewer */

document.addEventListener("DOMContentLoaded", () => {
    // Mobile navbar toggle
    const navToggle = document.getElementById("navToggle");
    const navLinks = document.getElementById("navLinks");
    if (navToggle && navLinks) {
        navToggle.addEventListener("click", () => {
            const isOpen = navLinks.classList.toggle("open");
            navToggle.setAttribute("aria-expanded", String(isOpen));
        });
    }

    // Dismissible flash alerts
    document.querySelectorAll(".alert-close").forEach((btn) => {
        btn.addEventListener("click", () => {
            const alertEl = btn.closest(".alert");
            if (alertEl) {
                alertEl.remove();
            }
        });
    });

    // Show/hide password toggles
    document.querySelectorAll(".toggle-password").forEach((btn) => {
        btn.addEventListener("click", () => {
            const targetId = btn.getAttribute("data-target");
            const input = document.getElementById(targetId);
            if (!input) return;
            const show = input.type === "password";
            input.type = show ? "text" : "password";
            btn.textContent = show ? "Hide" : "Show";
            btn.setAttribute("aria-label", show ? "Hide password" : "Show password");
        });
    });

    // Live password match hint on registration page
    const regForm = document.getElementById("registerForm");
    if (regForm) {
        const pwd = document.getElementById("password");
        const confirmPwd = document.getElementById("confirm_password");
        const hint = document.getElementById("passwordMatchHint");

        const checkMatch = () => {
            if (!pwd || !confirmPwd || !hint) return;
            if (!confirmPwd.value) {
                hint.textContent = "";
                hint.className = "field-hint";
                return;
            }
            if (pwd.value === confirmPwd.value) {
                hint.textContent = "Passwords match.";
                hint.className = "field-hint match-ok";
            } else {
                hint.textContent = "Passwords do not match yet.";
                hint.className = "field-hint match-bad";
            }
        };

        if (pwd && confirmPwd) {
            pwd.addEventListener("input", checkMatch);
            confirmPwd.addEventListener("input", checkMatch);
        }

        regForm.addEventListener("submit", (e) => {
            const fullName = document.getElementById("full_name")?.value.trim() || "";
            const email = document.getElementById("email")?.value.trim() || "";
            if (fullName.length < 2 || !email.includes("@") || (pwd && pwd.value.length < 6) || (pwd && confirmPwd && pwd.value !== confirmPwd.value)) {
                if (pwd && confirmPwd && pwd.value !== confirmPwd.value) {
                    e.preventDefault();
                    checkMatch();
                    confirmPwd.focus();
                }
            }
        });
    }

    // Add loading label on interview setup submit and restore on bfcache navigation
    const setupForm = document.getElementById("setupForm");
    if (setupForm) {
        const submitBtn = setupForm.querySelector('button[type="submit"]');
        const originalBtnText = submitBtn ? submitBtn.textContent : "Start Mock Interview";
        const resetSetupButton = () => {
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.textContent = originalBtnText;
            }
        };

        setupForm.addEventListener("submit", () => {
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.textContent = "Preparing Interview...";
            }
        });

        window.addEventListener("pageshow", () => {
            resetSetupButton();
        });
    }

    // History single-interview delete confirmation popup
    const deleteModal = document.getElementById("deleteInterviewModal");
    const deleteForm = document.getElementById("deleteInterviewForm");
    const cancelDeleteBtn = document.getElementById("cancelDeleteBtn");
    const confirmDeleteBtn = document.getElementById("confirmDeleteBtn");
    let pendingRow = null;

    function closeDeleteModal() {
        if (!deleteModal) return;
        deleteModal.hidden = true;
        pendingRow = null;
        if (confirmDeleteBtn) {
            confirmDeleteBtn.disabled = false;
            confirmDeleteBtn.textContent = "Delete";
        }
    }

    if (deleteModal && deleteForm) {
        document.querySelectorAll(".btn-icon-delete").forEach((btn) => {
            btn.addEventListener("click", () => {
                deleteForm.setAttribute("action", btn.dataset.deleteUrl || "");
                pendingRow = btn.closest("tr");
                deleteModal.hidden = false;
                cancelDeleteBtn?.focus();
            });
        });

        cancelDeleteBtn?.addEventListener("click", closeDeleteModal);
        deleteModal.addEventListener("click", (e) => {
            if (e.target === deleteModal) {
                closeDeleteModal();
            }
        });
        document.addEventListener("keydown", (e) => {
            if (e.key === "Escape" && !deleteModal.hidden) {
                closeDeleteModal();
            }
        });

        deleteForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const actionUrl = deleteForm.getAttribute("action");
            if (!actionUrl) return;

            if (confirmDeleteBtn) {
                confirmDeleteBtn.disabled = true;
                confirmDeleteBtn.textContent = "Deleting...";
            }

            try {
                const csrfInput = deleteForm.querySelector('input[name="csrf_token"]');
                const resp = await fetch(actionUrl, {
                    method: "POST",
                    headers: {
                        "Accept": "application/json",
                        "X-CSRF-Token": csrfInput ? csrfInput.value : "",
                        "X-Requested-With": "XMLHttpRequest",
                    },
                });

                if (!resp.ok) {
                    deleteForm.submit();
                    return;
                }

                if (pendingRow) {
                    const section = pendingRow.dataset.section;
                    const tbody = pendingRow.closest("tbody");
                    pendingRow.remove();

                    const totalRows = document.querySelectorAll("tr[data-session-row]").length;
                    const totalEl = document.getElementById("historyTotalCount");
                    if (totalEl) {
                        totalEl.textContent = `Sessions (${totalRows})`;
                    }

                    if (tbody && tbody.querySelectorAll("tr").length === 0) {
                        const tableWrap = tbody.closest(".table-responsive");
                        if (tableWrap) {
                            const emptyNote = document.createElement("p");
                            emptyNote.className = "history-empty-note";
                            emptyNote.textContent = section === "unfinished"
                                ? "No unfinished interviews right now."
                                : "No completed interviews yet. Finish an interview to view results here.";
                            tableWrap.replaceWith(emptyNote);
                        }
                    }

                    const unfinishedCount = document.querySelectorAll('tr[data-section="unfinished"]').length;
                    const completedCount = document.querySelectorAll('tr[data-section="completed"]').length;
                    const unfinishedHeading = document.getElementById("unfinishedHeading");
                    const completedHeading = document.getElementById("completedHeading");
                    if (unfinishedHeading) unfinishedHeading.textContent = `Unfinished Interviews (${unfinishedCount})`;
                    if (completedHeading) completedHeading.textContent = `Completed Interviews & Previous Results (${completedCount})`;

                    if (totalRows === 0) {
                        window.location.reload();
                        return;
                    }
                }

                closeDeleteModal();
            } catch (err) {
                deleteForm.submit();
            }
        });
    }
});
