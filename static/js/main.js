/* Hospital Management System - Minimal Frontend JavaScript */

document.addEventListener("DOMContentLoaded", function () {
    // 1. Shared Delete Confirmation Modal wiring
    const deleteModalEl = document.getElementById("confirmDeleteModal");
    if (deleteModalEl) {
        const deleteForm = document.getElementById("confirmDeleteForm");
        const deleteMsg = document.getElementById("confirmDeleteMessage");

        deleteModalEl.addEventListener("show.bs.modal", function (event) {
            const button = event.relatedTarget;
            if (!button) return;
            const actionUrl = button.getAttribute("data-delete-url");
            const itemName = button.getAttribute("data-item-name") || "this record";
            if (deleteForm && actionUrl) {
                deleteForm.setAttribute("action", actionUrl);
            }
            if (deleteMsg) {
                deleteMsg.textContent = `Are you sure you want to delete ${itemName}? This action cannot be undone.`;
            }
        });
    }

    // 2. Billing Form: Live total calculation & Auto-prefill from Appointment/Admission
    const billForm = document.getElementById("billForm");
    if (billForm) {
        const feeInputs = ["consultation_fee", "room_charges", "medicine_charges", "lab_charges", "discount"];
        const totalDisplay = document.getElementById("billTotalPreview");

        function recalcTotal() {
            const val = (id) => parseFloat(document.getElementById(id)?.value || "0") || 0;
            const gross = val("consultation_fee") + val("room_charges") + val("medicine_charges") + val("lab_charges");
            const total = Math.max(gross - val("discount"), 0);
            if (totalDisplay) {
                totalDisplay.textContent = "₹" + total.toFixed(2);
            }
        }

        feeInputs.forEach((id) => {
            const el = document.getElementById(id);
            if (el) el.addEventListener("input", recalcTotal);
        });
        recalcTotal();

        const prefillBtn = document.getElementById("prefillBillBtn");
        if (prefillBtn) {
            prefillBtn.addEventListener("click", async function () {
                const admId = document.getElementById("admission_id")?.value || "";
                const apptId = document.getElementById("appointment_id")?.value || "";
                if (!admId && !apptId) {
                    alert("Select an Appointment or Admission first to auto-calculate charges.");
                    return;
                }
                const params = new URLSearchParams();
                if (admId) params.set("admission_id", admId);
                else if (apptId) params.set("appointment_id", apptId);

                try {
                    const resp = await fetch("/billing/prefill?" + params.toString());
                    const data = await resp.json();
                    if (data.patient_id) {
                        const patientSel = document.getElementById("patient_id");
                        if (patientSel) patientSel.value = String(data.patient_id);
                        document.getElementById("consultation_fee").value = Number(data.consultation_fee || 0).toFixed(2);
                        document.getElementById("room_charges").value = Number(data.room_charges || 0).toFixed(2);
                        document.getElementById("medicine_charges").value = Number(data.medicine_charges || 0).toFixed(2);
                        document.getElementById("lab_charges").value = Number(data.lab_charges || 0).toFixed(2);
                        recalcTotal();
                    }
                } catch (err) {
                    console.error("Failed to prefill charges:", err);
                }
            });
        }
    }
});
