"use strict";

// Rendering changes presentation only. The caller retains the exact evidence
// snapshot separately for line lookup and copying.
window.renderSourceDocument = function renderSourceDocument(container, source) {
  const math = [];
  const expression = /\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\]|\\\(([\s\S]+?)\\\)|(?<!\\)\$(?!\$)((?:\\.|[^\\$\n])+?)\$(?!\$)/g;
  const makeMath = (value, display) => {
    const template = document.createElement("template");
    template.innerHTML = katex.renderToString(value, {
      displayMode: display, throwOnError: false, trust: false,
      strict: "ignore", maxExpand: 1000, errorColor: "#9a5e42"
    });
    return template.content;
  };
  const slot = (token) => {
    const index = math.push(token) - 1;
    return '<span data-source-math="' + index + '"></span>';
  };
  const parser = new marked.Marked({gfm: true, breaks: false,
    // Scientific ranges such as 300~400 mm are not deleted text. Require the
    // explicit double-tilde Markdown syntax for strikethrough.
    tokenizer: {del(text) {
      const match = /^~~(?=\S)([\s\S]*?\S)~~/.exec(text);
      if (match) return {type: "del", raw: match[0], text: match[1], tokens: this.lexer.inlineTokens(match[1])};
    }},
    extensions: [
    {
      name: "sourceBlockMath", level: "block",
      start: (text) => text.search(/\$\$|\\\[/),
      tokenizer(text) {
        const match = /^(?:\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\])(?:[ \t]*\n)?/.exec(text);
        if (match) return {type: "sourceBlockMath", raw: match[0], text: match[1] ?? match[2], display: true};
      },
      renderer: (token) => slot(token) + "\n"
    },
    {
      name: "sourceInlineMath", level: "inline",
      start: (text) => text.search(/\$|\\\(|\\\[/),
      tokenizer(text) {
        const match = /^(?:\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\]|\\\(([\s\S]+?)\\\)|\$(?!\$)((?:\\.|[^\\$\n])+?)\$(?!\$))/.exec(text);
        if (match) return {type: "sourceInlineMath", raw: match[0], text: match[1] ?? match[2] ?? match[3] ?? match[4], display: match[1] !== undefined || match[2] !== undefined};
      },
      renderer: slot
    }
  ]});
  const fragment = DOMPurify.sanitize(parser.parse(source), {
    RETURN_DOM_FRAGMENT: true,
    USE_PROFILES: {html: true},
    FORBID_TAGS: ["style", "form", "input", "button", "iframe", "object", "embed"],
    FORBID_ATTR: ["style", "src", "srcset", "id", "name"],
    ALLOW_DATA_ATTR: false,
    ADD_ATTR: ["data-source-math"]
  });
  // The collection contains no accompanying image files. Do not request URLs
  // supplied by documents or show broken-image icons as if they were figures.
  for (const image of fragment.querySelectorAll("img")) {
    const note = document.createElement("span");
    note.className = "source-image-missing";
    note.textContent = "图片未随原文保存" + (image.alt && image.alt !== "Image" ? "：" + image.alt : "");
    image.replaceWith(note);
  }
  for (const link of fragment.querySelectorAll("a")) {
    link.target = "_blank";
    link.rel = "noopener noreferrer";
  }
  // HTML tables bypass Markdown inline tokenization. Typeset their text nodes
  // too, without interpreting formulas inside code blocks or tag attributes.
  const walker = document.createTreeWalker(fragment, NodeFilter.SHOW_TEXT);
  const textNodes = [];
  while (walker.nextNode()) textNodes.push(walker.currentNode);
  for (const node of textNodes) {
    if (node.parentElement?.closest("pre, code")) continue;
    const matches = [...node.textContent.matchAll(expression)];
    if (!matches.length) continue;
    const replacement = document.createDocumentFragment();
    let offset = 0;
    for (const match of matches) {
      replacement.append(document.createTextNode(node.textContent.slice(offset, match.index)));
      replacement.append(makeMath(match[1] ?? match[2] ?? match[3] ?? match[4], match[1] !== undefined || match[2] !== undefined));
      offset = match.index + match[0].length;
    }
    replacement.append(document.createTextNode(node.textContent.slice(offset)));
    node.replaceWith(replacement);
  }
  // Only KaTeX's own generated markup is inserted after sanitization; document
  // HTML cannot supply scripts, handlers, CSS or image URLs through this step.
  for (const placeholder of fragment.querySelectorAll("[data-source-math]")) {
    const token = math[Number(placeholder.dataset.sourceMath)];
    if (token) placeholder.replaceWith(makeMath(token.text, token.display));
    else placeholder.remove();
  }
  const paper = document.createElement("article");
  paper.className = "source-paper";
  paper.append(fragment);
  container.replaceChildren(paper);
};
