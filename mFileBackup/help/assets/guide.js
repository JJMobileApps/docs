"use strict";
document.documentElement.classList.add("has-js");
document.getElementById("language")?.addEventListener("change", event => {
    const target = new URL(event.target.value, window.location.href);
    target.hash = window.location.hash;
    window.location.assign(target.href);
});
