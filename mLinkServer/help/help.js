"use strict";
// Keep the current help topic when changing language. Works without a root index.
document.getElementById("help-language").addEventListener("change", function () {
  const page = location.pathname.split("/").pop() || "index.html";
  location.href = "../" + encodeURIComponent(this.value) + "/" + page;
});
