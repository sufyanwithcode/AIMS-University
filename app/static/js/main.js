// Minimal client-side helpers for the AIMS University portal.
window.AIMS = {
  fakeSubmit(e) {
    e.preventDefault();
    const note = document.getElementById('form-note');
    if (note) note.hidden = false;
    e.target.reset();
    return false;
  }
};
