// Vanilla JS: lightweight client-side validation feedback.
// This is a UX convenience only — the server always re-validates every
// field before saving a calculation, so this script is never a security
// boundary, just a faster feedback loop for the visitor.
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    var forms = document.querySelectorAll("form[novalidate]");

    forms.forEach(function (form) {
      form.addEventListener("submit", function (event) {
        var isValid = true;

        form.querySelectorAll("input[required]").forEach(function (input) {
          input.classList.remove("is-invalid");

          var value = input.value.trim();
          if (value === "") {
            isValid = false;
            input.classList.add("is-invalid");
            return;
          }

          var numeric = Number(value);
          if (Number.isNaN(numeric)) {
            isValid = false;
            input.classList.add("is-invalid");
            return;
          }

          var min = input.getAttribute("min");
          var max = input.getAttribute("max");
          if (min !== null && numeric < Number(min)) {
            isValid = false;
            input.classList.add("is-invalid");
          }
          if (max !== null && numeric > Number(max)) {
            isValid = false;
            input.classList.add("is-invalid");
          }
        });

        // Rank <= Effectif client-side check for any paired rank/effectif fields
        form.querySelectorAll("input[name^='rank'], input[name^='r']").forEach(function (rankInput) {
          var suffix = rankInput.name.replace(/^rank|^r/, "");
          var effectifInput = form.querySelector("input[name='effectif" + suffix + "']");
          if (effectifInput && rankInput.value && effectifInput.value) {
            if (Number(rankInput.value) > Number(effectifInput.value)) {
              isValid = false;
              rankInput.classList.add("is-invalid");
            }
          }
        });

        if (!isValid) {
          event.preventDefault();
          event.stopPropagation();
        }
      });
    });
  });
})();
