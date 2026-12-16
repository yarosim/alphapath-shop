(function () {
  var form = document.getElementById("checklist-form");
  if (!form) return;
  form.addEventListener("submit", function (event) {
    event.preventDefault();
    var note = document.getElementById("signup-note");
    if (note) {
      note.textContent = "This form is not connected yet, so nothing was sent and no account was created. Open the checklist PDF on this page instead.";
    }
  });
})();
