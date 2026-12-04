// EMS site script: renders ```mermaid blocks written in the READMEs as diagrams.
(function () {
  var blocks = document.querySelectorAll("pre > code.language-mermaid");
  if (!blocks.length) return;
  blocks.forEach(function (code) {
    var pre = document.createElement("pre");
    pre.className = "mermaid";
    pre.textContent = code.textContent;
    code.parentElement.replaceWith(pre);
  });
  if (!window.mermaid) return; // diagrams stay readable as text if the diagram script did not load
  var dark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  window.mermaid.initialize({ startOnLoad: false, securityLevel: "strict", theme: dark ? "dark" : "neutral" });
  window.mermaid.run({ querySelector: "pre.mermaid" });
})();
